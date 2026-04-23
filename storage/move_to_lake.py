#!/usr/bin/env python3
"""
Move raw CSV files to staging as Parquet files.
Performs basic data validation and normalization.
"""

import os
import pandas as pd
from pathlib import Path

# Create staging directory if it doesn't exist
os.makedirs("data/staging", exist_ok=True)

def validate_users(df):
    """Validate users dataframe structure."""
    expected_columns = ["id", "email", "full_name", "country", "created_at"]
    missing = set(expected_columns) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in users: {missing}")
    return True

def validate_orders(df):
    """Validate orders dataframe structure."""
    expected_columns = ["order_id", "user_id", "amount", "currency", "status", "ordered_at"]
    missing = set(expected_columns) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in orders: {missing}")
    return True

def normalize_users(df):
    """Normalize users data."""
    df = df.copy()
    
    # Trim string columns
    df["full_name"] = df["full_name"].astype(str).str.strip()
    df["country"] = df["country"].astype(str).str.strip()
    
    # Normalize email (lowercase, trim)
    df["email"] = df["email"].astype(str).str.lower().str.strip()
    df["email"] = df["email"].replace("none", None)
    df["email"] = df["email"].replace("nan", None)
    
    # Parse timestamps
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    
    # Ensure id is integer
    df["id"] = pd.to_numeric(df["id"], errors="coerce").astype("Int64")
    
    return df

def normalize_orders(df):
    """Normalize orders data."""
    df = df.copy()
    
    # Trim string columns
    df["currency"] = df["currency"].astype(str).str.strip()
    df["status"] = df["status"].astype(str).str.strip()
    df["status"] = df["status"].replace("none", None)
    df["status"] = df["status"].replace("nan", None)
    
    # Parse timestamps
    df["ordered_at"] = pd.to_datetime(df["ordered_at"], errors="coerce")
    
    # Parse numeric amount
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    
    # Ensure integer columns
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce").astype("Int64")
    df["user_id"] = pd.to_numeric(df["user_id"], errors="coerce").astype("Int64")
    
    return df

def process_file(raw_file, output_name, validator, normalizer):
    """Process a single CSV file to Parquet."""
    raw_path = os.path.join("data/raw", raw_file)
    
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw file not found: {raw_path}")
    
    print(f"Reading {raw_file}...")
    df = pd.read_csv(raw_path)
    
    print(f"  Original rows: {len(df)}")
    
    # Validate structure
    validator(df)
    
    # Normalize
    df_normalized = normalizer(df)
    
    # Write to parquet
    output_path = os.path.join("data/staging", output_name)
    df_normalized.to_parquet(output_path, index=False, engine="pyarrow")
    
    print(f"  Written rows: {len(df_normalized)}")
    print(f"  Output: {output_path}")
    
    return len(df_normalized)

def main():
    print("Moving raw data to staging (Parquet format)...")
    print("-" * 50)
    
    # Process users
    users_count = process_file(
        "users.csv",
        "users.parquet",
        validate_users,
        normalize_users
    )
    
    print()
    
    # Process orders
    orders_count = process_file(
        "orders.csv",
        "orders.parquet",
        validate_orders,
        normalize_orders
    )
    
    print("-" * 50)
    print("\nSummary:")
    print(f"  Users: {users_count} rows")
    print(f"  Orders: {orders_count} rows")
    print(f"\nStaging files written to: {os.path.abspath('data/staging')}")

if __name__ == "__main__":
    main()




