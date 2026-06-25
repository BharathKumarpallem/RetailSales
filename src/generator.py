import os
import random
import uuid
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_mock_data(output_dir="data/raw", num_customers=100, num_products=20, num_transactions=2000, seed=42):
    """
    Generates realistic retail sales data with intentionally introduced anomalies for cleaning.
    """
    np.random.seed(seed)
    random.seed(seed)
    
    os.makedirs(output_dir, exist_ok=True)
    print(f"Generating raw retail sales data into '{output_dir}'...")

    # ----------------------------------------------------
    # 1. Stores Data
    # ----------------------------------------------------
    stores_data = [
        {"store_id": "STR_01", "store_name": "Downtown Metro", "city": "New York", "state": "NY"},
        {"store_id": "STR_02", "store_name": "Uptown Plaza", "city": "Los Angeles", "state": "CA"},
        {"store_id": "STR_03", "store_name": "Westside Mall", "city": "Chicago", "state": "IL"},
        {"store_id": "STR_04", "store_name": "Eastside Outlet", "city": "Houston", "state": "TX"},
        {"store_id": "STR_05", "store_name": "Northside Hub", "city": "Seattle", "state": "WA"}
    ]
    df_stores = pd.DataFrame(stores_data)
    
    # Introduce minor naming inconsistencies in stores
    df_stores.loc[1, 'store_name'] = "  Uptown Plaza  " # Whitespace
    df_stores.loc[3, 'city'] = "houston" # Casing

    # ----------------------------------------------------
    # 2. Products Data
    # ----------------------------------------------------
    product_categories = {
        "Electronics": [
            ("Wireless Mouse", 25.0, 12.0),
            ("Mechanical Keyboard", 85.0, 40.0),
            ("Noise-Canceling Headphones", 150.0, 75.0),
            ("Bluetooth Speaker", 45.0, 22.0),
            ("USB-C Hub", 35.0, 15.0)
        ],
        "Office Supplies": [
            ("Ergonomic Mousepad", 15.0, 6.0),
            ("Desk Organizer", 20.0, 9.0),
            ("Whiteboard Marker Pack", 8.0, 3.0),
            ("Notebook Journal", 12.0, 5.0),
            ("Heavy Duty Stapler", 18.0, 8.0)
        ],
        "Furniture": [
            ("Ergonomic Office Chair", 249.0, 120.0),
            ("Standing Desk", 399.0, 200.0),
            ("Dual Monitor Stand", 65.0, 30.0),
            ("LED Desk Lamp", 30.0, 13.0),
            ("Mobile Filing Cabinet", 95.0, 45.0)
        ],
        "Accessories": [
            ("Leather Laptop Sleeve", 40.0, 18.0),
            ("Blue Light Glasses", 20.0, 8.0),
            ("Cable Management Clips", 10.0, 4.0),
            ("Travel Backpack", 75.0, 35.0),
            ("Water Flask 32oz", 28.0, 12.0)
        ]
    }

    products_list = []
    p_id = 1
    for category, items in product_categories.items():
        for item_name, list_price, cost_price in items:
            products_list.append({
                "product_id": f"PRD_{p_id:03d}",
                "product_name": item_name,
                "category": category,
                "unit_price": list_price,
                "cost_price": cost_price
            })
            p_id += 1

    df_products = pd.DataFrame(products_list)
    # Introduce anomalies in products
    df_products.loc[2, 'category'] = "electronics" # Casing
    df_products.loc[5, 'unit_price'] = np.nan # Missing price (needs imputation)

    # ----------------------------------------------------
    # 3. Customers Data
    # ----------------------------------------------------
    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth", "David", "Barbara"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez"]
    regions = ["North", "South", "East", "West"]
    
    customers_list = []
    start_date = datetime(2024, 1, 1)
    for c_id in range(1, num_customers + 1):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"{name.lower().replace(' ', '.')}@example.com"
        join_date = start_date + timedelta(days=random.randint(0, 500))
        customers_list.append({
            "customer_id": f"CST_{c_id:04d}",
            "customer_name": name,
            "email": email,
            "join_date": join_date.strftime("%Y-%m-%d"),
            "region": random.choice(regions)
        })
    df_customers = pd.DataFrame(customers_list)
    
    # Introduce email and name anomalies
    df_customers.loc[10, 'email'] = "invalid_email_at_domain.com" # Invalid email format
    df_customers.loc[15, 'customer_name'] = "" # Empty name

    # ----------------------------------------------------
    # 4. Transactions Data
    # ----------------------------------------------------
    payment_methods = ["Credit Card", "Debit Card", "PayPal", "Cash", "Mobile Wallet"]
    transactions_list = []
    
    tx_start_date = datetime(2025, 1, 1)
    
    for t_id in range(1, num_transactions + 1):
        txn_id = f"TXN_{t_id:05d}"
        
        # Select entities
        cust = df_customers.sample(n=1).iloc[0]
        prod = df_products.sample(n=1).iloc[0]
        store = df_stores.sample(n=1).iloc[0]
        
        c_id = cust["customer_id"]
        p_id = prod["product_id"]
        s_id = store["store_id"]
        
        # Quantities and price with some noise
        qty = random.choices([1, 2, 3, 4, 5, -1, 0], weights=[70, 15, 7, 3, 2, 2, 1], k=1)[0] # negative and zero quantities
        u_price = prod["unit_price"]
        
        # Discount logic
        discount = random.choices([0.0, 0.05, 0.1, 0.2, 0.5, 1.2], weights=[60, 15, 12, 8, 4, 1], k=1)[0] # > 1.0 discount
        
        # Payment Method
        pay_method = random.choice(payment_methods)
        
        # Date formats variation
        dt = tx_start_date + timedelta(days=random.randint(0, 364), minutes=random.randint(0, 1440))
        date_format = random.choices(["%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "invalid_date"], weights=[80, 18, 2], k=1)[0]
        if date_format == "invalid_date":
            txn_date = "N/A"
        else:
            txn_date = dt.strftime(date_format)

        transactions_list.append({
            "transaction_id": txn_id,
            "transaction_date": txn_date,
            "customer_id": c_id,
            "product_id": p_id,
            "store_id": s_id,
            "quantity": qty,
            "unit_price": u_price,
            "discount": discount,
            "payment_method": pay_method
        })

    # Add duplicate transactions (approx 1.5% duplicates)
    for _ in range(int(num_transactions * 0.015)):
        dup_tx = random.choice(transactions_list).copy()
        dup_tx["transaction_id"] = dup_tx["transaction_id"] # Identical transaction ID
        transactions_list.append(dup_tx)

    df_transactions = pd.DataFrame(transactions_list)
    
    # Introduce referential integrity breaks (some transactions have non-existent product or customer ids)
    df_transactions.loc[100, 'customer_id'] = "CST_9999" # Non-existent customer
    df_transactions.loc[200, 'product_id'] = "PRD_999"  # Non-existent product
    df_transactions.loc[300, 'store_id'] = "STR_99"     # Non-existent store
    
    # Introduce nulls in quantities, prices, discounts
    df_transactions.loc[50, 'quantity'] = np.nan
    df_transactions.loc[150, 'unit_price'] = np.nan # Needs imputation from products
    df_transactions.loc[250, 'discount'] = np.nan   # Needs default 0.0
    df_transactions.loc[350, 'payment_method'] = np.nan # Needs default 'Unknown'

    # Save to files
    df_stores.to_csv(f"{output_dir}/stores.csv", index=False)
    df_products.to_csv(f"{output_dir}/products.csv", index=False)
    df_customers.to_csv(f"{output_dir}/customers.csv", index=False)
    df_transactions.to_csv(f"{output_dir}/transactions.csv", index=False)
    
    print(f"Mock data generation complete. Saved stores, products, customers, transactions to '{output_dir}'.")

if __name__ == "__main__":
    generate_mock_data()
