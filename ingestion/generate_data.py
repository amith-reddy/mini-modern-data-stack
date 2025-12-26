#!/usr/bin/env python3
"""
Generate synthetic user and order data using Faker.
Creates CSV files in data/raw/ directory.
"""

import os
import csv
from datetime import datetime, timedelta
from faker import Faker
import random

# Set seed for reproducibility
Faker.seed(42)
random.seed(42)
fake = Faker()

# Create data/raw directory if it doesn't exist
os.makedirs("data/raw", exist_ok=True)

def generate_users(num_users=1000):
    """Generate user data with realistic fields."""
    users = []
    base_date = datetime(2020, 1, 1)
    
    for i in range(1, num_users + 1):
        created_at = fake.date_time_between(
            start_date=base_date,
            end_date=datetime.now()
        )
        
        # Introduce some data quality issues for testing
        if i % 100 == 0:
            # Missing email
            email = None
        elif i % 50 == 0:
            # Invalid email format
            email = "invalid-email"
        else:
            email = fake.email()
        
        user = {
            "id": i,
            "email": email,
            "full_name": fake.name(),
            "country": fake.country(),
            "created_at": created_at.isoformat()
        }
        users.append(user)
    
    return users

def generate_orders(num_orders=5000, num_users=1000):
    """Generate order data linked to users."""
    orders = []
    base_date = datetime(2020, 1, 1)
    
    # Valid statuses
    valid_statuses = ["created", "paid", "shipped", "cancelled", "refunded"]
    
    for i in range(1, num_orders + 1):
        ordered_at = fake.date_time_between(
            start_date=base_date,
            end_date=datetime.now()
        )
        
        # Link to a user (some may be invalid for testing)
        user_id = random.randint(1, num_users + 50)  # Some invalid user_ids
        
        # Introduce some data quality issues
        if i % 200 == 0:
            # Invalid status
            status = "INVALID_STATUS"
        elif i % 150 == 0:
            # Missing status
            status = None
        else:
            status = random.choice(valid_statuses)
        
        # Amount with some edge cases
        if i % 100 == 0:
            amount = None  # Missing amount
        elif i % 75 == 0:
            amount = "not-a-number"  # Invalid amount
        else:
            amount = round(random.uniform(10.0, 1000.0), 2)
        
        order = {
            "order_id": i,
            "user_id": user_id,
            "amount": amount,
            "currency": random.choice(["USD", "EUR", "GBP", "JPY"]),
            "status": status,
            "ordered_at": ordered_at.isoformat()
        }
        orders.append(order)
    
    return orders

def write_csv(filename, data, fieldnames):
    """Write data to CSV file."""
    filepath = os.path.join("data/raw", filename)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    return filepath

def main():
    print("Generating synthetic data...")
    
    # Generate users
    print("Generating 1,000 users...")
    users = generate_users(1000)
    users_file = write_csv(
        "users.csv",
        users,
        ["id", "email", "full_name", "country", "created_at"]
    )
    print(f"✓ Created {users_file} ({len(users)} rows)")
    
    # Generate orders
    print("Generating 5,000 orders...")
    orders = generate_orders(5000, 1000)
    orders_file = write_csv(
        "orders.csv",
        orders,
        ["order_id", "user_id", "amount", "currency", "status", "ordered_at"]
    )
    print(f"✓ Created {orders_file} ({len(orders)} rows)")
    
    print("\nData generation complete!")
    print(f"Files written to: {os.path.abspath('data/raw')}")

if __name__ == "__main__":
    main()




