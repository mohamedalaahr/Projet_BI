import pandas as pd
import pyodbc
import re
import os
from pathlib import Path
from datetime import datetime

# Configuration
RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("scripts/data/Global_Northwind")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def extract_sql_data(sql_file):
    """
    Extracts data from SQL INSERT statements in the .sql file.
    This is a simplified parser tailored for standard SQL dumps.
    """
    print(f"Extracting SQL data from {sql_file}...")
    
    with open(sql_file, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    tables = {}
    
    # Regex to find INSERT statements
    # Pattern: INSERT [INTO] [dbo].[TableName] (...) VALUES (...)
    # We'll focus on the values.
    
    # 1. Orders
    print("  - Parsing Orders...")
    orders_data = []
    # Look for INSERT [dbo].[Orders]
    matches = re.finditer(r"INSERT\s+(?:INTO\s+)?(?:\[dbo\]\.)?\[?Orders\]?\s*\((.*?)\)\s*VALUES\s*\((.*?)\)", content, re.IGNORECASE | re.DOTALL)
    
    for match in matches:
        cols = [c.strip().strip('[]') for c in match.group(1).split(',')]
        vals = match.group(2)
        # Split values respecting quotes
        vals_list = []
        current_val = ""
        in_quote = False
        for char in vals:
            if char == "'" and not in_quote:
                in_quote = True
            elif char == "'" and in_quote:
                in_quote = False
            elif char == ',' and not in_quote:
                vals_list.append(current_val.strip().strip("'"))
                current_val = ""
                continue
            current_val += char
        vals_list.append(current_val.strip().strip("'"))
        
        row = dict(zip(cols, vals_list))
        orders_data.append(row)
        
    tables['Orders'] = pd.DataFrame(orders_data)
    
    # 2. Order Details
    print("  - Parsing Order Details...")
    od_data = []
    matches = re.finditer(r"INSERT\s+(?:INTO\s+)?(?:\[dbo\]\.)?\[?Order Details\]?\s*\((.*?)\)\s*VALUES\s*\((.*?)\)", content, re.IGNORECASE | re.DOTALL)
    for match in matches:
        cols = [c.strip().strip('[]') for c in match.group(1).split(',')]
        vals = match.group(2).split(',') # Simple split might fail with commas in text, but OrderDetails usually numeric
        vals = [v.strip().strip("'") for v in vals]
        row = dict(zip(cols, vals))
        od_data.append(row)
    tables['Order Details'] = pd.DataFrame(od_data)

    # 3. Customers
    print("  - Parsing Customers...")
    cust_data = []
    matches = re.finditer(r"INSERT\s+(?:INTO\s+)?(?:\[dbo\]\.)?\[?Customers\]?\s*\((.*?)\)\s*VALUES\s*\((.*?)\)", content, re.IGNORECASE | re.DOTALL)
    for match in matches:
        # This is tricky with regex for complex values, simplified approach:
        # We'll assume standard format or skip complex parsing for now if regex fails
        # For a robust solution, we'd need a proper SQL parser.
        # Let's try to capture the block.
        pass 
        # Actually, parsing SQL text dumps robustly with Regex is hard. 
        # Let's try a different approach for Customers: 
        # We mainly need CustomerID, CompanyName, City, Country.
    
    # Let's try to extract Customers using a more lenient regex
    # INSERT [Customers] ([CustomerID], [CompanyName], ...) VALUES ('ALFKI', 'Alfreds Futterkiste', ...)
    customer_pattern = re.compile(r"INSERT\s+(?:INTO\s+)?(?:\[dbo\]\.)?\[?Customers\]?.*VALUES\s*\((.*)\)", re.IGNORECASE)
    for line in content.splitlines():
        if "INSERT" in line and "Customers" in line:
            match = customer_pattern.search(line)
            if match:
                val_str = match.group(1)
                # Naive CSV split
                parts = [p.strip().strip("'") for p in val_str.split(',')]
                if len(parts) >= 9: # Ensure enough columns
                    cust_data.append({
                        'CustomerID': parts[0],
                        'CompanyName': parts[1],
                        'City': parts[5],
                        'Country': parts[8]
                    })
    tables['Customers'] = pd.DataFrame(cust_data)

    # 4. Employees
    print("  - Parsing Employees...")
    emp_data = []
    employee_pattern = re.compile(r"INSERT\s+(?:INTO\s+)?(?:\[dbo\]\.)?\[?Employees\]?.*VALUES\s*\((.*)\)", re.IGNORECASE)
    for line in content.splitlines():
        if "INSERT" in line and "Employees" in line:
            match = employee_pattern.search(line)
            if match:
                val_str = match.group(1)
                parts = [p.strip().strip("'") for p in val_str.split(',')]
                if len(parts) >= 3:
                    emp_data.append({
                        'EmployeeID': parts[0],
                        'LastName': parts[1],
                        'FirstName': parts[2],
                        # City/Country might be further down, let's assume standard positions
                        # (EmployeeID, LastName, FirstName, Title, TitleOfCourtesy, BirthDate, HireDate, Address, City, Region, PostalCode, Country)
                        'City': parts[8] if len(parts) > 8 else 'Unknown',
                        'Country': parts[11] if len(parts) > 11 else 'Unknown'
                    })
    tables['Employees'] = pd.DataFrame(emp_data)

    return tables

def extract_access_data(access_file):
    """
    Extracts data from Access DB using pyodbc.
    """
    print(f"Extracting Access data from {access_file}...")
    
    conn_str = (
        r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
        f"DBQ={access_file};"
    )
    
    try:
        conn = pyodbc.connect(conn_str)
        
        tables = {}
        
        # Read Orders
        print("  - Reading Orders...")
        orders = pd.read_sql("SELECT * FROM Orders", conn)
        print(f"    Orders Columns: {orders.columns.tolist()}")
        tables['Orders'] = orders
        
        # Read Order Details
        print("  - Reading Order Details...")
        try:
            od = pd.read_sql("SELECT * FROM [Order Details]", conn)
        except:
            od = pd.read_sql("SELECT * FROM OrderDetails", conn)
        print(f"    Order Details Columns: {od.columns.tolist()}")
        tables['Order Details'] = od
        
        # Read Customers
        print("  - Reading Customers...")
        cust = pd.read_sql("SELECT * FROM Customers", conn)
        print(f"    Customers Columns: {cust.columns.tolist()}")
        tables['Customers'] = cust
        
        # Read Employees
        print("  - Reading Employees...")
        emp = pd.read_sql("SELECT * FROM Employees", conn)
        print(f"    Employees Columns: {emp.columns.tolist()}")
        tables['Employees'] = emp
        
        conn.close()
        return tables
        
    except Exception as e:
        print(f"Error connecting to Access DB: {e}")
        # Fallback: Try to find CSVs if they exist (user hint)
        return {}

def transform_and_merge(sql_data, access_data):
    """
    Merges and transforms data from both sources.
    """
    print("Transforming and merging data...")
    
    # --- PROCESS SQL DATA ---
    sql_orders = sql_data.get('Orders', pd.DataFrame())
    sql_details = sql_data.get('Order Details', pd.DataFrame())
    sql_cust = sql_data.get('Customers', pd.DataFrame())
    sql_emp = sql_data.get('Employees', pd.DataFrame())
    
    # Merge SQL Orders with Details
    if not sql_orders.empty and not sql_details.empty:
        # Convert IDs to string to ensure matching
        sql_orders['OrderID'] = sql_orders['OrderID'].astype(str)
        sql_details['OrderID'] = sql_details['OrderID'].astype(str)
        
        sql_full = pd.merge(sql_orders, sql_details, on='OrderID', how='inner')
        
        # Merge with Customer
        if not sql_cust.empty:
            sql_cust['CustomerID'] = sql_cust['CustomerID'].astype(str)
            sql_full = pd.merge(sql_full, sql_cust[['CustomerID', 'CompanyName', 'City', 'Country']], on='CustomerID', how='left')
            sql_full.rename(columns={'CompanyName': 'CustomerName', 'City': 'ShipCity', 'Country': 'ShipCountry'}, inplace=True)
            
        # Merge with Employee
        if not sql_emp.empty:
            sql_emp['EmployeeID'] = sql_emp['EmployeeID'].astype(str)
            sql_full = pd.merge(sql_full, sql_emp[['EmployeeID', 'LastName', 'FirstName', 'City', 'Country']], on='EmployeeID', how='left')
            sql_full['EmployeeName'] = sql_full['FirstName'] + ' ' + sql_full['LastName']
            sql_full.rename(columns={'City': 'EmployeeCity', 'Country': 'EmployeeCountry'}, inplace=True)
            
        sql_full['Source'] = 'SQL'
    else:
        sql_full = pd.DataFrame()

    # --- PROCESS ACCESS DATA ---
    acc_orders = access_data.get('Orders', pd.DataFrame())
    acc_details = access_data.get('Order Details', pd.DataFrame())
    acc_cust = access_data.get('Customers', pd.DataFrame())
    acc_emp = access_data.get('Employees', pd.DataFrame())
    
    if not acc_orders.empty and not acc_details.empty:
        # Standardize Column Names
        acc_orders = acc_orders.rename(columns={
            'Order ID': 'OrderID',
            'Customer ID': 'CustomerID',
            'Employee ID': 'EmployeeID',
            'Order Date': 'OrderDate',
            'Required Date': 'RequiredDate',
            'Shipped Date': 'ShippedDate',
            'Ship City': 'ShipCity',
            'Ship Country/Region': 'ShipCountry'
        })
        
        acc_details = acc_details.rename(columns={
            'Order ID': 'OrderID',
            'Product ID': 'ProductID',
            'Unit Price': 'UnitPrice'
        })
        
        acc_cust = acc_cust.rename(columns={
            'ID': 'CustomerID',
            'Company': 'CustomerName',
            'City': 'ShipCity',
            'Country/Region': 'ShipCountry'
        })
        
        acc_emp = acc_emp.rename(columns={
            'ID': 'EmployeeID',
            'First Name': 'FirstName',
            'Last Name': 'LastName',
            'City': 'EmployeeCity',
            'Country/Region': 'EmployeeCountry'
        })

        acc_orders['OrderID'] = acc_orders['OrderID'].astype(str)
        acc_orders['CustomerID'] = acc_orders['CustomerID'].astype(str)
        acc_orders['EmployeeID'] = acc_orders['EmployeeID'].astype(str)
        
        acc_details['OrderID'] = acc_details['OrderID'].astype(str)
        
        acc_full = pd.merge(acc_orders, acc_details, on='OrderID', how='inner')
        
        if not acc_cust.empty:
            acc_cust['CustomerID'] = acc_cust['CustomerID'].astype(str)
            acc_full = pd.merge(acc_full, acc_cust[['CustomerID', 'CustomerName']], on='CustomerID', how='left')

        if not acc_emp.empty:
            acc_emp['EmployeeID'] = acc_emp['EmployeeID'].astype(str)
            acc_full = pd.merge(acc_full, acc_emp[['EmployeeID', 'FirstName', 'LastName', 'EmployeeCity', 'EmployeeCountry']], on='EmployeeID', how='left')
            acc_full['EmployeeName'] = acc_full['FirstName'] + ' ' + acc_full['LastName']
            
        acc_full['Source'] = 'Access'
    else:
        acc_full = pd.DataFrame()

    # --- MERGE ---
    # Select common columns
    common_cols = [
        'OrderID', 'OrderDate', 'RequiredDate', 'ShippedDate', 
        'UnitPrice', 'Quantity', 'Discount',
        'CustomerID', 'CustomerName', 'ShipCity', 'ShipCountry',
        'EmployeeID', 'EmployeeName'
    ]
    
    # Align columns
    for col in common_cols:
        if col not in sql_full.columns: sql_full[col] = None
        if col not in acc_full.columns: acc_full[col] = None
        
    df = pd.concat([sql_full[common_cols], acc_full[common_cols]], ignore_index=True)
    
    # --- TRANSFORMATIONS ---
    # 1. Dates
    for col in ['OrderDate', 'RequiredDate', 'ShippedDate']:
        df[col] = pd.to_datetime(df[col], errors='coerce')
        
    # 2. ExtendedPrice
    df['UnitPrice'] = pd.to_numeric(df['UnitPrice'], errors='coerce').fillna(0)
    df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce').fillna(0)
    df['Discount'] = pd.to_numeric(df['Discount'], errors='coerce').fillna(0)
    
    df['ExtendedPrice'] = df['UnitPrice'] * df['Quantity'] * (1 - df['Discount'])
    
    # 3. DeliveryStatus
    # Logic: If ShippedDate is present -> Delivered, else Undelivered
    df['IsDelivered'] = df['ShippedDate'].notna().astype(int)
    df['DeliveryStatus'] = df['IsDelivered'].map({1: 'Delivered', 0: 'Undelivered'})
    
    # 4. MonthYear
    df['MonthYear'] = df['OrderDate'].dt.strftime('%Y-%m')
    
    return df

def main():
    print("Starting ETL Pipeline...")
    
    # 1. Extract
    sql_tables = extract_sql_data(RAW_DIR / "instnwnd.sql")
    access_tables = extract_access_data(RAW_DIR / "Northwind_2012.accdb")
    
    # 2. Transform & Load
    final_df = transform_and_merge(sql_tables, access_tables)
    
    if final_df.empty:
        print("❌ ETL Failed: No data generated.")
        return
        
    # 3. Save
    output_file = OUTPUT_DIR / "fact_orders.parquet"
    final_df.to_parquet(output_file)
    print(f"✅ ETL Success! Data saved to {output_file}")
    print(f"   Total Rows: {len(final_df)}")
    print(f"   Columns: {final_df.columns.tolist()}")

if __name__ == "__main__":
    main()
