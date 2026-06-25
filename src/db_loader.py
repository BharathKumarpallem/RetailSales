import sqlite3
import pandas as pd
import os

def load_data_to_sqlite(cleaned_dir="data/cleaned", db_path="data/retail_sales.db"):
    """
    Creates SQL tables in a SQLite database and loads the cleaned datasets.
    Runs analytical SQL queries and returns the results.
    """
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    print(f"Connecting to SQLite database at '{db_path}'...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Drop existing tables if they exist (to ensure idempotency)
    cursor.execute("DROP TABLE IF EXISTS transactions;")
    cursor.execute("DROP TABLE IF EXISTS customers;")
    cursor.execute("DROP TABLE IF EXISTS products;")
    cursor.execute("DROP TABLE IF EXISTS stores;")

    # 2. Create Schemas
    print("Creating relational table schemas...")
    
    cursor.execute("""
    CREATE TABLE stores (
        store_id TEXT PRIMARY KEY,
        store_name TEXT NOT NULL,
        city TEXT NOT NULL,
        state TEXT NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE products (
        product_id TEXT PRIMARY KEY,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        unit_price REAL NOT NULL,
        cost_price REAL NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE customers (
        customer_id TEXT PRIMARY KEY,
        customer_name TEXT NOT NULL,
        email TEXT,
        join_date TEXT NOT NULL,
        region TEXT NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE transactions (
        transaction_id TEXT PRIMARY KEY,
        transaction_date TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        store_id TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        discount REAL NOT NULL,
        payment_method TEXT NOT NULL,
        gross_amount REAL NOT NULL,
        net_amount REAL NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
        FOREIGN KEY (product_id) REFERENCES products (product_id),
        FOREIGN KEY (store_id) REFERENCES stores (store_id)
    );
    """)
    conn.commit()

    # 3. Load Cleaned CSVs into SQLite
    print("Loading cleaned CSV files into database tables...")
    
    df_stores = pd.read_csv(f"{cleaned_dir}/stores.csv")
    df_products = pd.read_csv(f"{cleaned_dir}/products.csv")
    df_customers = pd.read_csv(f"{cleaned_dir}/customers.csv")
    df_tx = pd.read_csv(f"{cleaned_dir}/transactions.csv")

    df_stores.to_sql("stores", conn, if_exists="append", index=False)
    df_products.to_sql("products", conn, if_exists="append", index=False)
    df_customers.to_sql("customers", conn, if_exists="append", index=False)
    df_tx.to_sql("transactions", conn, if_exists="append", index=False)
    
    conn.commit()
    print("Data loaded successfully.")

    # 4. Run SQL Analytics Queries
    print("Running business intelligence SQL queries...")
    
    sql_results = {}

    # Query 1: Top 5 products by revenue
    q_top_products = """
    SELECT p.product_name, p.category, 
           SUM(t.quantity) as units_sold,
           ROUND(SUM(t.net_amount), 2) as total_revenue
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    GROUP BY p.product_id, p.product_name, p.category
    ORDER BY total_revenue DESC
    LIMIT 5;
    """
    sql_results["top_products"] = pd.read_sql_query(q_top_products, conn)

    # Query 2: Monthly revenue and sales count
    q_monthly_sales = """
    SELECT strftime('%Y-%m', transaction_date) as month,
           COUNT(transaction_id) as transactions_count,
           ROUND(SUM(net_amount), 2) as monthly_revenue
    FROM transactions
    GROUP BY month
    ORDER BY month;
    """
    sql_results["monthly_sales"] = pd.read_sql_query(q_monthly_sales, conn)

    # Query 3: Store region performance
    q_region_performance = """
    SELECT s.state, s.city, s.store_name,
           COUNT(t.transaction_id) as transactions,
           ROUND(SUM(t.net_amount), 2) as store_revenue
    FROM transactions t
    JOIN stores s ON t.store_id = s.store_id
    GROUP BY s.store_id, s.state, s.city, s.store_name
    ORDER BY store_revenue DESC;
    """
    sql_results["region_performance"] = pd.read_sql_query(q_region_performance, conn)

    # Query 4: Payment method performance
    q_payment_methods = """
    SELECT payment_method,
           COUNT(transaction_id) as transactions_count,
           ROUND(SUM(net_amount), 2) as revenue,
           ROUND(AVG(net_amount), 2) as avg_order_value
    FROM transactions
    GROUP BY payment_method
    ORDER BY revenue DESC;
    """
    sql_results["payment_methods"] = pd.read_sql_query(q_payment_methods, conn)

    conn.close()
    return sql_results

if __name__ == "__main__":
    load_data_to_sqlite()
