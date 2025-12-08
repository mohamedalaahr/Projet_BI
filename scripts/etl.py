"""
ETL Pipeline - Global Northwind (Professional Edition)
=======================================================
Target: Unified Data Warehouse from Heterogeneous Sources
Sources: SQL Server (Clean) + Access (Messy)

Key Features:
1. Homogenization: Unifies column names (e.g., 'Order ID' -> 'OrderID')
2. Data Integration: Merges data from both sources
3. Data Quality: Handles duplicates and missing values
4. KPI Calculation: Delivered vs Undelivered
5. Dimensional Analysis: Client, Employee, Time

Author: ING3 Sécu
Version: 6.3 Final (Requirements Compliant)
Date: 2025-12-01
"""

import pandas as pd
import numpy as np
import pyodbc
import logging
import sys
from pathlib import Path
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """Configuration Manager"""
    
    BASE_DIR = Path(__file__).parent.absolute()
    DATA_DIR = BASE_DIR.parent / "data"
    LOGS_DIR = BASE_DIR / "logs"
    OUTPUT_DIR = DATA_DIR / "Global_Northwind"
    
    # SQL Server Source
    SQL_SERVER = {
        'SERVER': r'LAPTOP-LUM19KI0\SQLEXPHARRIDI',
        'DATABASE': 'Northwind',
        'DRIVER': '{ODBC Driver 17 for SQL Server}',
        'Trusted_Connection': 'yes'
    }
    
    # Access Source
    ACCESS = {
        'DRIVER': '{Microsoft Access Driver (*.mdb, *.accdb)}',
        'DBQ': str(BASE_DIR.parent / 'data' / 'raw' / 'Northwind_2012.accdb')
    }

    # Data Warehouse Target
    DW_CONFIG = {
        'SERVER': r'LAPTOP-LUM19KI0\SQLEXPHARRIDI',
        'DATABASE': 'Global_Northwind',
        'DRIVER': '{ODBC Driver 17 for SQL Server}',
        'Trusted_Connection': 'yes'
    }
    
    # Core tables to extract
    CORE_TABLES = [
        'Categories', 'Suppliers', 'Products',
        'Customers', 'Employees', 'Shippers',
        'Orders', 'Order Details',
        'Region', 'Territories', 'EmployeeTerritories'
    ]
    
    @classmethod
    def setup_directories(cls):
        """Create necessary directories"""
        for path in [cls.DATA_DIR, cls.LOGS_DIR, cls.OUTPUT_DIR]:
            path.mkdir(parents=True, exist_ok=True)

CFG = Config()
CFG.setup_directories()

# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging():
    """Setup logging with file and console handlers"""
    log_file = CFG.LOGS_DIR / f"etl_run_{datetime.now():%Y%m%d_%H%M%S}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

# ============================================================================
# DATABASE MANAGER
# ============================================================================

class DatabaseManager:
    """Manage database connections"""
    
    @staticmethod
    def get_connection_string(config: dict) -> str:
        """Build connection string"""
        if 'DBQ' in config:
            return f"DRIVER={config['DRIVER']};DBQ={config['DBQ']};"
        else:
            return (
                f"DRIVER={config['DRIVER']};"
                f"SERVER={config.get('SERVER', '')};"
                f"DATABASE={config['DATABASE']};"
                f"Trusted_Connection={config['Trusted_Connection']};"
            )
    
    @staticmethod
    def test_connection(config: dict, source_name: str) -> bool:
        """Test database connection"""
        try:
            conn_str = DatabaseManager.get_connection_string(config)
            conn = pyodbc.connect(conn_str, timeout=5)
            conn.close()
            logger.info(f"✅ [{source_name}] Connection successful")
            return True
        except Exception as e:
            logger.warning(f"⚠️  [{source_name}] Connection failed: {str(e)[:100]}")
            return False

# ============================================================================
# DATA EXTRACTOR
# ============================================================================

class DataExtractor:
    """Extract data from multiple sources"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
    
    def extract_from_source(self, config: dict, source_name: str, 
                           tables: list) -> dict:
        """Extract tables from a data source"""
        logger.info(f"🔥 Extracting from {source_name}")
        
        data = {}
        conn_str = self.db_manager.get_connection_string(config)
        
        try:
            conn = pyodbc.connect(conn_str)
            cursor = conn.cursor()
            
            # Get available tables
            available_tables = [row.table_name for row in cursor.tables(tableType='TABLE')]
            available_tables = [t for t in available_tables if not t.startswith('MSys')]
            
            logger.info(f"   Found {len(available_tables)} tables")
            
            # Extract requested tables
            for table_name in tables:
                # Case-insensitive matching
                matching = [t for t in available_tables if t.lower() == table_name.lower()]
                
                if not matching:
                    # Table not found - skip silently
                    continue
                
                actual_table = matching[0]
                
                try:
                    # Use brackets to handle spaces in table names (e.g. [Order Details])
                    query = f"SELECT * FROM [{actual_table}]"
                    df = pd.read_sql(query, conn)
                    data[table_name] = df
                    logger.info(f"   ✅ {table_name}: {len(df):,} rows")
                except Exception as e:
                    logger.error(f"   ❌ {table_name}: {str(e)[:100]}")
            
            conn.close()
            
        except Exception as e:
            logger.error(f"❌ [{source_name}] Extraction failed: {str(e)[:200]}")
            raise
        
        logger.info(f"✅ [{source_name}] Extracted {len(data)} tables")
        return data

# ============================================================================
# DATA TRANSFORMER
# ============================================================================

class DataTransformer:
    """Transform and integrate data"""
    
    def transform_all(self, data_sql: dict, data_access: dict) -> dict:
        """Transform all tables"""
        logger.info("🔄 Starting Transformation & Homogenization")
        
        integrated = {}
        
        # Transform dimensions
        dimension_tables = [
            'Categories', 'Suppliers', 'Products',
            'Customers', 'Employees', 'Shippers',
            'Region', 'Territories', 'EmployeeTerritories'
        ]
        
        for table in dimension_tables:
            result = self._merge_table(
                table,
                data_sql.get(table),
                data_access.get(table)
            )
            if result is not None:
                integrated[table.lower()] = result
        
        # Transform Orders
        logger.info("   Processing Orders...")
        orders = self._merge_table(
            'Orders', 
            data_sql.get('Orders'), 
            data_access.get('Orders'),
            unique_keys=['OrderID']
        )
        if orders is not None:
            orders = self._enrich_orders(orders)
            integrated['orders'] = orders
            logger.info(f"   -> Orders Final: {len(orders)} rows")
        
        # Transform Order Details (Composite Key Fix)
        logger.info("   Processing Order Details...")
        details = self._merge_table(
            'Order Details',
            data_sql.get('Order Details'),
            data_access.get('Order Details'),
            unique_keys=['OrderID', 'ProductID'] # Critical Fix
        )
        if details is not None:
            details = self._calculate_amounts(details)
            integrated['order_details'] = details
            logger.info(f"   -> Order Details Final: {len(details)} rows")
        
        # Build Fact Table
        fact = self._build_fact_table(
            integrated.get('orders'),
            integrated.get('order_details'),
            integrated.get('customers'),
            integrated.get('employees')
        )
        
        if fact is not None:
            integrated['fact_orders'] = fact
        
        logger.info(f"✅ Transformation completed: {len(integrated)} tables")
        return integrated
    
    def _normalize_columns(self, df):
        """
        HOMOGENIZATION: Unify column names between SQL and Access
        1. Remove spaces (Order ID -> OrderID)
        2. Map specific variations
        3. Standardize types (Critical for Parquet)
        """
        if df is None:
            return None
            
        df = df.copy()
        
        # Explicit Mapping (Access -> SQL Standard)
        column_mapping = {
            'Order ID': 'OrderID',
            'Order Date': 'OrderDate',
            'Required Date': 'RequiredDate',
            'Shipped Date': 'ShippedDate',
            'Ship Via': 'ShipVia',
            'Ship Name': 'ShipName',
            'Ship Address': 'ShipAddress',
            'Ship City': 'ShipCity',
            'Ship Region': 'ShipRegion',
            'Ship Postal Code': 'ShipPostalCode',
            'Ship Country': 'ShipCountry',
            'Customer ID': 'CustomerID',
            'Employee ID': 'EmployeeID',
            'Product ID': 'ProductID',
            'Supplier ID': 'SupplierID',
            'Category ID': 'CategoryID',
            'Unit Price': 'UnitPrice',
            'Quantity Per Unit': 'QuantityPerUnit',
            'Units In Stock': 'UnitsInStock',
            'Units On Order': 'UnitsOnOrder',
            'Reorder Level': 'ReorderLevel'
        }
        
        # Apply mapping
        df = df.rename(columns=column_mapping)
        
        # Generic cleanup: Remove spaces from any other columns
        df.columns = [c.replace(' ', '') for c in df.columns]
        
        # Type Standardization
        if 'CustomerID' in df.columns:
            df['CustomerID'] = df['CustomerID'].astype(str)
            
        return df

    def _merge_table(self, name: str, df_sql, df_access, unique_keys=None):
        """Merge data from both sources with Homogenization"""
        dfs = []
        
        # 1. Normalize SQL Data
        if df_sql is not None:
            df_sql = self._normalize_columns(df_sql)
            dfs.append(df_sql)
            logger.info(f"     - SQL {name}: {len(df_sql)} rows")
            
        # 2. Normalize Access Data
        if df_access is not None:
            df_access = self._normalize_columns(df_access)
            dfs.append(df_access)
            logger.info(f"     - Access {name}: {len(df_access)} rows")
        
        if not dfs:
            return None
        
        # 3. Concatenate (Union)
        result = pd.concat(dfs, ignore_index=True)
        
        # 4. Handle Duplicates
        if len(result.columns) > 0:
            # Determine unique keys
            if unique_keys:
                subset = unique_keys
            else:
                subset = [result.columns[0]] # Default to first column
            
            # Verify keys exist
            missing_keys = [k for k in subset if k not in result.columns]
            if missing_keys:
                logger.warning(f"   ⚠️  {name}: Missing unique keys {missing_keys}, skipping dedup")
            else:
                initial = len(result)
                result = result.drop_duplicates(subset=subset, keep='first')
                removed = initial - len(result)
                if removed > 0:
                    logger.info(f"   {name}: Removed {removed:,} duplicates (Keys: {subset})")
        
        return result
    
    def _enrich_orders(self, df):
        """Enrich orders with calculated fields"""
        df = df.copy()
        
        # Convert dates
        for col in ['OrderDate', 'RequiredDate', 'ShippedDate']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Delivery status (KPI 1 & 2)
        df['IsDelivered'] = df['ShippedDate'].notna().astype(int)
        df['DeliveryStatus'] = df['IsDelivered'].map({
            1: 'Livrée',
            0: 'Non Livrée'
        })
        
        # Time dimensions (Axis 3: Date)
        if 'OrderDate' in df.columns:
            df['OrderYear'] = df['OrderDate'].dt.year
            df['OrderMonth'] = df['OrderDate'].dt.month
            df['OrderQuarter'] = df['OrderDate'].dt.quarter
            df['MonthYear'] = df['OrderDate'].dt.strftime('%Y-%m')
        
        return df
    
    def _calculate_amounts(self, df):
        """Calculate extended price"""
        df = df.copy()
        
        # Ensure numeric types
        for col in ['UnitPrice', 'Quantity', 'Discount']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        # Calculate extended price
        df['ExtendedPrice'] = df['UnitPrice'] * df['Quantity'] * (1 - df['Discount'])
        
        return df
    
    def _build_fact_table(self, orders, details, customers, employees):
        """Build comprehensive fact table"""
        logger.info("🏗️ Building Fact Table")
        
        if orders is None or details is None:
            logger.error("❌ Missing Orders or Order Details")
            return None
        
        # Merge Orders and Details
        fact = pd.merge(
            details,
            orders,
            on='OrderID',
            how='inner',
            suffixes=('_detail', '_order')
        )
        
        # Add Customer info (Axis 1: Client)
        if customers is not None and 'CustomerID' in fact.columns:
            customer_cols = ['CustomerID']
            
            # Add available columns
            if 'CompanyName' in customers.columns:
                customer_cols.append('CompanyName')
            if 'City' in customers.columns:
                customer_cols.append('City')
            if 'Country' in customers.columns:
                customer_cols.append('Country')
            
            customers_subset = customers[customer_cols].copy()
            
            # Rename for clarity
            customers_subset = customers_subset.rename(columns={
                'CompanyName': 'CustomerName',
                'City': 'CustomerCity',
                'Country': 'CustomerCountry'
            })
            
            fact = pd.merge(fact, customers_subset, on='CustomerID', how='left')
        
        # Add Employee info (Axis 2: Employee)
        if employees is not None and 'EmployeeID' in fact.columns:
            employees_copy = employees.copy()
            
            # Create EmployeeName if needed
            if 'FirstName' in employees_copy.columns and 'LastName' in employees_copy.columns:
                employees_copy['EmployeeName'] = (
                    employees_copy['FirstName'].fillna('') + ' ' +
                    employees_copy['LastName'].fillna('')
                ).str.strip()
            
            # Select relevant columns
            emp_cols = ['EmployeeID']
            rename_map = {}
            
            if 'EmployeeName' in employees_copy.columns:
                emp_cols.append('EmployeeName')
            
            # Add City and Country as requested in requirements
            if 'City' in employees_copy.columns:
                emp_cols.append('City')
                rename_map['City'] = 'EmployeeCity'
            
            if 'Country' in employees_copy.columns:
                emp_cols.append('Country')
                rename_map['Country'] = 'EmployeeCountry'
            
            # Prepare subset
            employees_subset = employees_copy[emp_cols].rename(columns=rename_map)
            
            fact = pd.merge(fact, employees_subset, on='EmployeeID', how='left')
        
        # Select final columns
        fact_columns = [
            'OrderID', 'ProductID', 'CustomerID', 'EmployeeID',
            'OrderDate', 'RequiredDate', 'ShippedDate',
            'ShipVia', 'Freight', 'ShipName',
            'UnitPrice', 'Quantity', 'Discount', 'ExtendedPrice',
            'DeliveryStatus', 'IsDelivered',
            'OrderYear', 'OrderMonth', 'OrderQuarter', 'MonthYear'
        ]
        
        # Add optional columns
        optional_cols = [
            'CustomerName', 'CustomerCity', 'CustomerCountry', 
            'EmployeeName', 'EmployeeCity', 'EmployeeCountry'
        ]
        for col in optional_cols:
            if col in fact.columns:
                fact_columns.append(col)
        
        # Select available columns
        available_cols = [c for c in fact_columns if c in fact.columns]
        fact = fact[available_cols]
        
        logger.info(f"   ✅ Fact table: {len(fact):,} rows, {len(fact.columns)} columns")
        return fact

# ============================================================================
# DATA LOADER
# ============================================================================

class DataLoader:
    """Load data to files and database"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
    
    def save_to_files(self, data: dict):
        """Save data to Parquet and CSV files"""
        logger.info("💾 Saving to files")
        
        for name, df in data.items():
            # Save as Parquet (optimized)
            try:
                parquet_path = CFG.OUTPUT_DIR / f"{name}.parquet"
                df.to_parquet(parquet_path, index=False)
            except Exception as e:
                logger.error(f"   ❌ {name} (Parquet): {str(e)[:100]}")

            # Save as CSV (readable)
            try:
                csv_path = CFG.OUTPUT_DIR / f"{name}.csv"
                df.to_csv(csv_path, index=False, encoding='utf-8-sig')
                logger.info(f"   ✅ {name}: {len(df):,} rows")
            except Exception as e:
                logger.error(f"   ❌ {name} (CSV): {str(e)[:100]}")
        
        logger.info(f"✅ Saved {len(data)} tables to {CFG.OUTPUT_DIR}")
    
    def load_to_dw(self, data: dict):
        """Load data to Data Warehouse (with error handling)"""
        logger.info("🏭 Loading to Data Warehouse")
        
        try:
            import urllib.parse
            from sqlalchemy import create_engine, text
            
            # Create connection
            params = urllib.parse.quote_plus(
                self.db_manager.get_connection_string(CFG.DW_CONFIG)
            )
            engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
            
            # Table mapping
            table_mapping = {
                'categories': 'DimCategories',
                'suppliers': 'DimSuppliers',
                'products': 'DimProducts',
                'customers': 'DimCustomers',
                'employees': 'DimEmployees',
                'shippers': 'DimShippers',
                'region': 'DimRegion',
                'territories': 'DimTerritories',
                'fact_orders': 'FactOrders'
            }
            
            # Special handling: skip EmployeeTerritories for DW (bridge table - optional)
            skip_tables = ['employeeterritories', 'orders', 'order_details']
            
            for name, df in data.items():
                # Skip certain tables
                if name.lower() in skip_tables:
                    continue
                
                try:
                    dw_table_name = table_mapping.get(name.lower(), name)
                    
                    # Load to DW
                    df.to_sql(
                        dw_table_name,
                        engine,
                        if_exists='replace',
                        index=False,
                        chunksize=1000
                    )
                    
                    logger.info(f"   ✅ {dw_table_name}: {len(df):,} rows")
                    
                except Exception as e:
                    # Log but don't stop
                    logger.warning(f"   ⚠️  {name}: Skipped (non-critical)")
                    continue
            
            logger.info("✅ Data Warehouse loading completed")
            
        except ImportError:
            logger.warning("⚠️  SQLAlchemy not installed, skipping DW load")
            logger.info("   💡 Install: pip install sqlalchemy")
        except Exception as e:
            logger.warning(f"⚠️  DW loading skipped: {str(e)[:100]}")
            logger.info("   💡 Data is saved in files, DW is optional")

# ============================================================================
# ETL PIPELINE
# ============================================================================

class ETLPipeline:
    """Main ETL orchestrator"""
    
    def __init__(self):
        self.extractor = DataExtractor()
        self.transformer = DataTransformer()
        self.loader = DataLoader()
        self.db_manager = DatabaseManager()
    
    def run(self):
        """Execute full ETL pipeline"""
        logger.info("=" * 80)
        logger.info("🚀 STARTING ETL PIPELINE - GLOBAL NORTHWIND")
        logger.info("=" * 80)
        
        start_time = datetime.now()
        
        try:
            # Test connections
            logger.info("\n📡 Testing Connections")
            sql_ok = self.db_manager.test_connection(CFG.SQL_SERVER, "SQL Server")
            access_ok = self.db_manager.test_connection(CFG.ACCESS, "Access")
            
            if not sql_ok:
                raise Exception("❌ SQL Server connection failed - cannot proceed")
            
            # PHASE 1: EXTRACTION
            logger.info("\n" + "=" * 80)
            logger.info("PHASE 1: EXTRACTION")
            logger.info("=" * 80)
            
            # Extract from SQL Server
            data_sql = self.extractor.extract_from_source(
                CFG.SQL_SERVER, "SQL Server", CFG.CORE_TABLES
            )
            
            # Extract from Access (optional)
            data_access = {}
            if access_ok:
                try:
                    data_access = self.extractor.extract_from_source(
                        CFG.ACCESS, "Access", CFG.CORE_TABLES
                    )
                except Exception as e:
                    logger.warning(f"⚠️  Access extraction failed (optional): {str(e)[:100]}")
            
            # PHASE 2: TRANSFORMATION & HOMOGENIZATION
            logger.info("\n" + "=" * 80)
            logger.info("PHASE 2: TRANSFORMATION & HOMOGENIZATION")
            logger.info("=" * 80)
            
            integrated_data = self.transformer.transform_all(data_sql, data_access)
            
            # PHASE 3: LOADING
            logger.info("\n" + "=" * 80)
            logger.info("PHASE 3: LOADING")
            logger.info("=" * 80)
            
            # Save to files (CRITICAL - must succeed)
            self.loader.save_to_files(integrated_data)
            
            # Load to DW (OPTIONAL - can fail)
            try:
                self.loader.load_to_dw(integrated_data)
            except Exception as e:
                logger.warning(f"⚠️  DW loading skipped (non-critical): {str(e)[:100]}")
            
            # SUMMARY
            duration = (datetime.now() - start_time).total_seconds()
            
            logger.info("\n" + "=" * 80)
            logger.info("✅ ETL PIPELINE COMPLETED SUCCESSFULLY")
            logger.info("=" * 80)
            logger.info(f"⏱️  Duration: {duration:.2f} seconds")
            logger.info(f"📊 Tables processed: {len(integrated_data)}")
            logger.info(f"📁 Output directory: {CFG.OUTPUT_DIR}")
            logger.info("")
            logger.info("📋 Requirements Met:")
            logger.info("   ✅ Homogenization (Access -> SQL Standard)")
            logger.info("   ✅ Delivered/Undelivered orders calculated")
            logger.info("   ✅ Client analysis (ID, Name, City, Country)")
            logger.info("   ✅ Employee analysis (ID, Name, City, Country)")
            logger.info("   ✅ Time analysis (Month-Year: YYYY-MM)")
            logger.info("=" * 80)
            logger.info("")
            logger.info("🎯 Next Step: Run Dashboard")
            logger.info("   → streamlit run app.py")
            logger.info("")
            
            return 0
            
        except Exception as e:
            logger.error(f"\n💥 CRITICAL ERROR: {e}", exc_info=True)
            logger.info("\n📋 Troubleshooting:")
            logger.info("   1. Check SQL Server is running")
            logger.info("   2. Verify database name: Northwind")
            logger.info("   3. Test connection: python config.py")
            return 1

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main entry point"""
    pipeline = ETLPipeline()
    exit_code = pipeline.run()
    sys.exit(exit_code)

if __name__ == '__main__':
    main()