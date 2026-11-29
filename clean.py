"""
ISM2411 Lab 14 - Data Cleaning
"""

import pandas as pd
from pathlib import Path

# SELF-ASSESSMENT

# 1. The most ambiguous decision is whether to drop or fill missing values.
# I would want to know if the missing information is important for the business.
# For example, a missing customer ID might be acceptable, but a missing order
# ID makes it difficult to identify a transaction.

# 2. I explained why I made each cleaning decision.
# Missing numeric values are filled with the mean to keep usable orders.
# Rows missing order_id or order_date are dropped because these are essential
# for identifying and tracking transactions.
# Duplicates are removed so sales are not counted twice.
# The 9,999 quantity is removed because it is an incorrect placeholder.

# 3. The biggest surprise was the quantity_sold maximum of 9,999.
# The median is much smaller, which shows that this number is an unusual
# placeholder. I also noticed negative revenues, which represent returns
# and should be kept in the dataset.


# File locations
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

# EXERCISE 1 - INSPECT

df = pd.read_csv(DATA_DIR / "messy_sales.csv")

print("\nEXERCISE 1 - INSPECT")
df.info()

print("\nMissing values:")
print(df.isnull().sum())

# Data quality issues:
# - Order ID has 31 missing values (0.65%).
# - Order Date has 25 missing values (0.52%).
# - Region has 111 missing values (2.31%).
# - Customer ID has 362 missing values (7.54%).
# - Unit Price is stored as object instead of float.
# - Order Date is stored as object instead of datetime.
# - Quantity Sold has 94 missing values (1.96%).


# EXERCISE 2 - STANDARDIZE COLUMN NAMES

df.columns = df.columns.str.lower().str.replace(" ", "_", regex=False)

print("\nEXERCISE 2 - COLUMN NAMES")
print(df.columns.tolist())


# EXERCISE 3 - HANDLE MISSING VALUES

print("\nEXERCISE 3 - MISSING VALUES")

print("Shape before:", df.shape)

# Fill missing numeric values with the column mean.
# This keeps otherwise usable orders in the dataset.
numeric_columns = df.select_dtypes(include="number").columns

for column in numeric_columns:
    if df[column].isnull().any():
        df[column] = df[column].fillna(df[column].mean())

# Drop rows missing essential identifiers because orders need an ID
# and a date to be reliably tracked.
df = df.dropna(subset=["order_id", "order_date"])

print("Shape after:", df.shape)

print("\nMissing values after handling:")
print(df.isnull().sum())


# EXERCISE 4 - FIX TYPES

print("\nEXERCISE 4 - FIX TYPES")

# Convert order_date to datetime.
df["order_date"] = pd.to_datetime(
    df["order_date"], errors="coerce"
)

# Count invalid dates converted to NaT.
nat_count = df["order_date"].isna().sum()
print("Dates converted to NaT:", nat_count)

# Remove invalid dates because order_date is essential.
df = df.dropna(subset=["order_date"])

# Remove dollar signs and commas before converting prices to float.
df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)

# Convert quantity_sold to integer.
df["quantity_sold"] = df["quantity_sold"].astype(int)

# Calculate revenue and round to two decimal places.
df["revenue"] = (
    df["unit_price"] * df["quantity_sold"]
).round(2)

print("\nUpdated data types:")
print(df.dtypes)


# EXERCISE 5 - CHECK DUPLICATES

print("\nEXERCISE 5 - DUPLICATES")

print("Shape before:", df.shape)

duplicate_count = df.duplicated().sum()

print("Duplicate rows:", duplicate_count)

# Remove duplicate rows so the same transaction is not counted twice.
df = df.drop_duplicates()

print("Shape after:", df.shape)


# EXERCISE 6 - DESCRIBE

print("\nEXERCISE 6 - DESCRIPTIVE STATISTICS")

print(df.describe())

# Suspicious statistics:
# - The maximum quantity_sold is 9,999, while the median is much lower.
#   This is a placeholder and not a realistic order quantity.
# - The mean quantity is much higher than the median because the 9,999
#   placeholder increases the average.
# - Negative revenue represents customer returns and refunds.
#   These values are real transactions, so they should remain.
# - A high maximum unit price could represent an expensive product.

# Remove the incorrect 9,999 placeholder rows.
placeholder_count = (df["quantity_sold"] == 9999).sum()

print("9,999 placeholder rows:", placeholder_count)

df = df[df["quantity_sold"] != 9999].copy()

print("Shape after removing placeholders:", df.shape)


# EXERCISE 7 - SAVE

print("\nEXERCISE 7 - SAVE")

# Save cleaned data without the index.
df.to_csv(DATA_DIR / "clean_sales.csv", index=False)

print("Cleaned data saved successfully!")

# Reload without parse_dates to show that CSV reads dates as text.
df_check = pd.read_csv(DATA_DIR / "clean_sales.csv")

print("\nReloaded without parse_dates:")
df_check.info()

# Reload with parse_dates to convert order_date back to datetime.
df_check = pd.read_csv(
    DATA_DIR / "clean_sales.csv",
    parse_dates=["order_date"]
)

print("\nReloaded with parse_dates:")
df_check.info()

print("\nFINAL RESULTS")
print("Final shape:", df_check.shape)
print("Final columns:", df_check.columns.tolist())
print("Final data types:")
print(df_check.dtypes)
