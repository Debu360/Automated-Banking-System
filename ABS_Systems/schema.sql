USE ABS_Banking;
GO

-- 1. Drop existing tables in reverse order of Foreign Keys
IF OBJECT_ID('Loans', 'U') IS NOT NULL DROP TABLE Loans;
IF OBJECT_ID('Transactions', 'U') IS NOT NULL DROP TABLE Transactions;
IF OBJECT_ID('Accounts', 'U') IS NOT NULL DROP TABLE Accounts;
IF OBJECT_ID('Users', 'U') IS NOT NULL DROP TABLE Users;
GO

-- 2. Create Users Table (Matches final app.py)
CREATE TABLE Users (
    UserID INT IDENTITY(1,1) PRIMARY KEY,
    Username NVARCHAR(50) UNIQUE NOT NULL,
    Password NVARCHAR(255) NOT NULL, -- The column your code is looking for
    CreditScore INT DEFAULT 700
);

-- 3. Create Accounts Table
CREATE TABLE Accounts (
    AccountID INT IDENTITY(1,1) PRIMARY KEY,
    UserID INT FOREIGN KEY REFERENCES Users(UserID),
    AccountNumber NVARCHAR(20) UNIQUE,
    Balance DECIMAL(18, 2) DEFAULT 0.00
);

-- 4. Create Transactions Table
CREATE TABLE Transactions (
    TransactionID INT IDENTITY(1,1) PRIMARY KEY,
    SenderID INT FOREIGN KEY REFERENCES Users(UserID),
    ReceiverAccount NVARCHAR(20),
    Amount DECIMAL(18, 2),
    TransactionType NVARCHAR(20),
    Timestamp DATETIME DEFAULT GETDATE()
);

-- 5. Create Loans Table
CREATE TABLE Loans (
    LoanID INT IDENTITY(1,1) PRIMARY KEY,
    UserID INT FOREIGN KEY REFERENCES Users(UserID),
    Amount DECIMAL(18, 2),
    Status NVARCHAR(20),
    RemainingBalance DECIMAL(18, 2)
);
GO

-- 6. Insert Fresh Test Data
INSERT INTO Users (Username, Password, CreditScore) VALUES ('customer1', 'pass123', 750);
INSERT INTO Accounts (UserID, AccountNumber, Balance) VALUES (1, 'ABS-1001', 5000.00);
GO

-- Verify Tables
SELECT * FROM Users;
SELECT * FROM Accounts;