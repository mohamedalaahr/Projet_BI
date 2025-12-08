"""
Configuration Module - Northwind BI Solution
============================================
Centralized configuration for all data sources and settings

Author: ING3 Sécu - Business Intelligence
Date: 2025
Version: 3.0 Production - FIXED PATHS
"""

import pyodbc
from pathlib import Path
import logging

# ============================================================================
# LOGGING SETUP
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger(__name__)

# ============================================================================
# PATH CONFIGURATION
# ============================================================================

BASE_DIR = Path(__file__).parent.absolute()
PROJECT_ROOT = BASE_DIR.parent  # Go up to project root
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
OUTPUT_DIR = DATA_DIR / "Global_Northwind"

# Create directories
for directory in [DATA_DIR, LOGS_DIR, OUTPUT_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ============================================================================
# SQL SERVER CONFIGURATION (Source)
# ============================================================================

SQLSERVER = {
    'DRIVER': '{ODBC Driver 17 for SQL Server}',
    'SERVER': r'LAPTOP-LUM19KI0\SQLEXPHARRIDI',
    'DATABASE': 'Northwind',
    'Trusted_Connection': 'yes',
    'Encrypt': 'no',
}

# ============================================================================
# ACCESS DATABASE CONFIGURATION (Source)
# ============================================================================

ACCESS = {
    'DRIVER': '{Microsoft Access Driver (*.mdb, *.accdb)}',
    # ✅ المسار الصحيح - الملف موجود في data/raw
    'DBQ': str(PROJECT_ROOT / 'data' / 'raw' / 'Northwind_2012.accdb')
}

# ملاحظة: إذا لم يكن Access متوفراً، سيعمل النظام بدون مشاكل مع SQL Server فقط

# ============================================================================
# DATA WAREHOUSE CONFIGURATION (Target)
# ============================================================================

DW_CONFIG = {
    'DRIVER': '{ODBC Driver 17 for SQL Server}',
    'SERVER': r'LAPTOP-LUM19KI0\SQLEXPHARRIDI',
    'DATABASE': 'Global_Northwind',
    'Trusted_Connection': 'yes',
    'Encrypt': 'no',
}

# ============================================================================
# ETL CONFIGURATION
# ============================================================================

# Core tables to extract
CORE_TABLES = [
    'Categories',
    'Suppliers', 
    'Products',
    'Customers',
    'Employees',
    'Shippers',
    'Orders',
    'Order Details',
    'Region',
    'Territories',
    'EmployeeTerritories'
]

# ETL Settings
ETL_SETTINGS = {
    'chunk_size': 10000,
    'max_workers': 4,
    'timeout': 30,
    'retry_attempts': 3
}

# ============================================================================
# CONNECTION STRING BUILDERS
# ============================================================================

def build_sqlserver_conn_str(config: dict) -> str:
    """Build SQL Server connection string"""
    parts = [
        f"DRIVER={config['DRIVER']}", 
        f"SERVER={config['SERVER']}", 
        f"DATABASE={config.get('DATABASE', 'master')}"
    ]
    
    if str(config.get('Trusted_Connection', 'no')).lower() in ('yes', 'true', '1'):
        parts.append("Trusted_Connection=yes")
    else:
        if 'UID' in config:
            parts.append(f"UID={config['UID']}")
        if 'PWD' in config:
            parts.append(f"PWD={config['PWD']}")
    
    if config.get('Encrypt'):
        parts.append(f"Encrypt={config['Encrypt']}")
    
    if config.get('TrustServerCertificate'):
        parts.append(f"TrustServerCertificate={config['TrustServerCertificate']}")
    
    return ";".join(parts) + ";"


def build_access_conn_str(config: dict) -> str:
    """Build Access connection string"""
    if not config.get('DBQ'):
        raise ValueError("❌ Access DBQ path is required")
    
    dbq_path = Path(config['DBQ'])
    if not dbq_path.exists():
        raise FileNotFoundError(f"❌ Access file not found: {config['DBQ']}")
    
    return f"DRIVER={config['DRIVER']};DBQ={config['DBQ']};"

# ============================================================================
# CONNECTION TESTS
# ============================================================================

def test_sqlserver_connection(config: dict = SQLSERVER, verbose: bool = True) -> bool:
    """Test SQL Server connection"""
    try:
        conn_str = build_sqlserver_conn_str(config)
        conn = pyodbc.connect(conn_str, timeout=5)
        
        cursor = conn.cursor()
        cursor.execute("SELECT @@VERSION")
        version = cursor.fetchone()
        
        conn.close()
        
        if verbose:
            logger.info("✅ SQL Server connection OK")
            logger.info(f"   Server: {config['SERVER']}")
            logger.info(f"   Database: {config['DATABASE']}")
            logger.info(f"   Version: {version[0][:70]}...")
        
        return True
        
    except Exception as e:
        if verbose:
            logger.error("❌ SQL Server connection FAILED")
            logger.error(f"   Server: {config['SERVER']}")
            logger.error(f"   Database: {config['DATABASE']}")
            logger.error(f"   Error: {e}")
        return False


def test_access_connection(config: dict = ACCESS, verbose: bool = True) -> bool:
    """Test Access connection"""
    if not config.get('DBQ'):
        if verbose:
            logger.warning("⚠️  Access: No DBQ path configured (optional)")
        return False
    
    # Check if file exists
    access_path = Path(config['DBQ'])
    if not access_path.exists():
        if verbose:
            logger.error(f"❌ Access file not found: {config['DBQ']}")
        return False
    
    try:
        conn_str = build_access_conn_str(config)
        conn = pyodbc.connect(conn_str, timeout=5)
        
        cursor = conn.cursor()
        tables = [table.table_name for table in cursor.tables(tableType='TABLE')]
        tables = [t for t in tables if not t.startswith('MSys')]
        
        conn.close()
        
        if verbose:
            logger.info("✅ Access connection OK")
            logger.info(f"   File: {config['DBQ']}")
            logger.info(f"   Found {len(tables)} tables: {', '.join(tables[:5])}...")
        
        return True
        
    except Exception as e:
        if verbose:
            logger.error("❌ Access connection FAILED")
            logger.error(f"   File: {config['DBQ']}")
            logger.error(f"   Error: {e}")
        return False


def test_dw_connection(config: dict = DW_CONFIG, verbose: bool = True) -> bool:
    """Test Data Warehouse connection"""
    try:
        conn_str = build_sqlserver_conn_str(config)
        conn = pyodbc.connect(conn_str, timeout=5)
        
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
        """)
        table_count = cursor.fetchone()[0]
        
        conn.close()
        
        if verbose:
            logger.info("✅ Data Warehouse connection OK")
            logger.info(f"   Database: {config['DATABASE']}")
            logger.info(f"   Tables found: {table_count}")
        
        return True
        
    except Exception as e:
        if verbose:
            logger.warning("⚠️  Data Warehouse not found (will be created)")
            logger.info(f"   Database: {config['DATABASE']}")
            logger.info(f"   Note: Run create_dw.sql to create the warehouse")
        return False


def test_all_connections(verbose: bool = True) -> dict:
    """Test all data source connections"""
    if verbose:
        logger.info("=" * 80)
        logger.info("TESTING DATA SOURCE CONNECTIONS")
        logger.info("=" * 80)
        logger.info("")
    
    results = {
        'sql_server': test_sqlserver_connection(SQLSERVER, verbose),
        'access': test_access_connection(ACCESS, verbose),
        'data_warehouse': test_dw_connection(DW_CONFIG, verbose)
    }
    
    if verbose:
        logger.info("")
        logger.info("=" * 80)
        logger.info("CONNECTION TEST SUMMARY")
        logger.info("=" * 80)
        logger.info(f"SQL Server Source: {'✅ OK' if results['sql_server'] else '❌ FAILED'}")
        logger.info(f"Access Source:     {'✅ OK' if results['access'] else '⚠️  NOT CONFIGURED'}")
        logger.info(f"Data Warehouse:    {'✅ OK' if results['data_warehouse'] else '⚠️  NOT CREATED'}")
        logger.info("=" * 80)
        
        if results['sql_server']:
            logger.info("")
            logger.info("🎉 Ready to run ETL!")
            logger.info("   Run: python etl.py")
        else:
            logger.error("")
            logger.error("❌ Cannot proceed without SQL Server connection")
            logger.error("   Please check your configuration")
    
    return results

# ============================================================================
# VALIDATION
# ============================================================================

def validate_configuration() -> bool:
    """Validate all configuration settings"""
    logger.info("🔍 Validating configuration...")
    
    errors = []
    
    # Check SQL Server config
    if not SQLSERVER.get('SERVER'):
        errors.append("SQL Server SERVER not configured")
    
    if not SQLSERVER.get('DATABASE'):
        errors.append("SQL Server DATABASE not configured")
    
    # Check directories
    if not OUTPUT_DIR.exists():
        logger.warning(f"⚠️  Creating output directory: {OUTPUT_DIR}")
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Report errors
    if errors:
        logger.error("❌ Configuration validation failed:")
        for error in errors:
            logger.error(f"   - {error}")
        return False
    
    logger.info("✅ Configuration is valid")
    return True

# ============================================================================
# MAIN TEST
# ============================================================================

if __name__ == "__main__":
    logger.info("")
    logger.info("=" * 80)
    logger.info("NORTHWIND BI SOLUTION - CONFIGURATION TEST")
    logger.info("=" * 80)
    logger.info("")
    
    # Validate configuration
    if not validate_configuration():
        exit(1)
    
    # Test connections
    results = test_all_connections(verbose=True)
    
    # Summary
    logger.info("")
    if results['sql_server']:
        logger.info("✅ Configuration test PASSED")
        logger.info("")
        logger.info("📋 Next Steps:")
        logger.info("   1. Run: python etl.py           (Extract, Transform, Load data)")
        logger.info("   2. Run: streamlit run app.py    (Launch BI Dashboard)")
        logger.info("")
    else:
        logger.error("❌ Configuration test FAILED")
        logger.error("")
        logger.error("📋 Troubleshooting:")
        logger.error("   1. Check SQL Server is running")
        logger.error("   2. Verify ODBC Driver 17 is installed")
        logger.error("   3. Confirm server name and database exist")
        logger.error("   4. Test with: sqlcmd -S YOUR_SERVER\\INSTANCE -Q \"SELECT @@VERSION\"")
        logger.error("")
        exit(1)
