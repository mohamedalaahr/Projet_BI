-- Global_Northwind Data Warehouse Schema
-- Star Schema Design

-- Create Database (if permissions allow, otherwise run manually)
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'Global_Northwind')
BEGIN
    CREATE DATABASE Global_Northwind;
END
GO

USE Global_Northwind;
GO

-- =============================================
-- 1. Dimension Tables
-- =============================================

-- DimCategories
IF OBJECT_ID('DimCategories', 'U') IS NOT NULL DROP TABLE DimCategories;
CREATE TABLE DimCategories (
    CategoryID INT PRIMARY KEY,
    CategoryName NVARCHAR(15),
    Description NTEXT
);

-- DimSuppliers
IF OBJECT_ID('DimSuppliers', 'U') IS NOT NULL DROP TABLE DimSuppliers;
CREATE TABLE DimSuppliers (
    SupplierID INT PRIMARY KEY,
    CompanyName NVARCHAR(40),
    ContactName NVARCHAR(30),
    ContactTitle NVARCHAR(30),
    City NVARCHAR(15),
    Country NVARCHAR(15)
);

-- DimProducts
IF OBJECT_ID('DimProducts', 'U') IS NOT NULL DROP TABLE DimProducts;
CREATE TABLE DimProducts (
    ProductID INT PRIMARY KEY,
    ProductName NVARCHAR(40),
    SupplierID INT,
    CategoryID INT,
    QuantityPerUnit NVARCHAR(20),
    UnitPrice MONEY,
    UnitsInStock SMALLINT,
    Discontinued BIT
);

-- DimCustomers
IF OBJECT_ID('DimCustomers', 'U') IS NOT NULL DROP TABLE DimCustomers;
CREATE TABLE DimCustomers (
    CustomerID NCHAR(5) PRIMARY KEY,
    CompanyName NVARCHAR(40),
    ContactName NVARCHAR(30),
    ContactTitle NVARCHAR(30),
    City NVARCHAR(15),
    Region NVARCHAR(15),
    PostalCode NVARCHAR(10),
    Country NVARCHAR(15),
    Phone NVARCHAR(24)
);

-- DimEmployees
IF OBJECT_ID('DimEmployees', 'U') IS NOT NULL DROP TABLE DimEmployees;
CREATE TABLE DimEmployees (
    EmployeeID INT PRIMARY KEY,
    LastName NVARCHAR(20),
    FirstName NVARCHAR(10),
    Title NVARCHAR(30),
    TitleOfCourtesy NVARCHAR(25),
    BirthDate DATETIME,
    HireDate DATETIME,
    City NVARCHAR(15),
    Country NVARCHAR(15)
);

-- DimShippers
IF OBJECT_ID('DimShippers', 'U') IS NOT NULL DROP TABLE DimShippers;
CREATE TABLE DimShippers (
    ShipperID INT PRIMARY KEY,
    CompanyName NVARCHAR(40),
    Phone NVARCHAR(24)
);

-- DimRegion
IF OBJECT_ID('DimRegion', 'U') IS NOT NULL DROP TABLE DimRegion;
CREATE TABLE DimRegion (
    RegionID INT PRIMARY KEY,
    RegionDescription NVARCHAR(50)
);

-- DimTerritories
IF OBJECT_ID('DimTerritories', 'U') IS NOT NULL DROP TABLE DimTerritories;
CREATE TABLE DimTerritories (
    TerritoryID NVARCHAR(20) PRIMARY KEY,
    TerritoryDescription NVARCHAR(50),
    RegionID INT
);

-- EmployeeTerritories (Bridge Table)
IF OBJECT_ID('EmployeeTerritories', 'U') IS NOT NULL DROP TABLE EmployeeTerritories;
CREATE TABLE EmployeeTerritories (
    EmployeeID INT,
    TerritoryID NVARCHAR(20),
    PRIMARY KEY (EmployeeID, TerritoryID)
);

-- =============================================
-- 2. Fact Table
-- =============================================

-- FactOrders
IF OBJECT_ID('FactOrders', 'U') IS NOT NULL DROP TABLE FactOrders;
CREATE TABLE FactOrders (
    OrderID INT,
    ProductID INT,
    CustomerID NCHAR(5),
    EmployeeID INT,
    OrderDate DATETIME,
    RequiredDate DATETIME,
    ShippedDate DATETIME,
    ShipVia INT,
    Freight MONEY,
    ShipName NVARCHAR(40),
    ShipCity NVARCHAR(15),
    ShipCountry NVARCHAR(15),
    UnitPrice MONEY,
    Quantity SMALLINT,
    Discount REAL,
    ExtendedPrice MONEY,
    DeliveryStatus NVARCHAR(20),
    OrderYear INT,
    OrderMonth INT,
    OrderQuarter INT,
    
    -- Composite Primary Key
    CONSTRAINT PK_FactOrders PRIMARY KEY (OrderID, ProductID)
);

-- Create Indexes for Performance
CREATE INDEX IX_FactOrders_CustomerID ON FactOrders(CustomerID);
CREATE INDEX IX_FactOrders_EmployeeID ON FactOrders(EmployeeID);
CREATE INDEX IX_FactOrders_OrderDate ON FactOrders(OrderDate);
