import os
import re
import json
import pandas as pd
import numpy as np

def clean_and_validate_data(raw_dir="data/raw", cleaned_dir="data/cleaned", report_path="reports/data_quality_report.json"):
    """
    Cleans raw retail datasets, validates schemas and data ranges,
    enforces referential integrity, and generates a data quality report.
    """
    os.makedirs(cleaned_dir, exist_ok=True)
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    print("Starting automated data cleaning and validation pipeline...")

    # Data Quality Report tracking dictionary
    dq_report = {
        "summary": {},
        "issues_logged": {
            "stores": {},
            "products": {},
            "customers": {},
            "transactions": {}
        }
    }

    # ----------------------------------------------------
    # 1. Clean Stores Data
    # ----------------------------------------------------
    df_stores = pd.read_csv(f"{raw_dir}/stores.csv")
    orig_stores_count = len(df_stores)
    
    # Track whitespace fixes
    stores_ws_fixes = 0
    for col in ['store_id', 'store_name', 'city', 'state']:
        old_col = df_stores[col].copy()
        df_stores[col] = df_stores[col].astype(str).str.strip()
        stores_ws_fixes += (old_col != df_stores[col]).sum()
        
    # Standardize casing
    old_cities = df_stores['city'].copy()
    df_stores['city'] = df_stores['city'].str.title()
    city_case_fixes = (old_cities != df_stores['city']).sum()
    
    dq_report["issues_logged"]["stores"] = {
        "original_rows": orig_stores_count,
        "whitespace_trimmed": int(stores_ws_fixes),
        "city_casing_corrected": int(city_case_fixes),
        "cleaned_rows": len(df_stores)
    }

    # ----------------------------------------------------
    # 2. Clean Products Data
    # ----------------------------------------------------
    df_products = pd.read_csv(f"{raw_dir}/products.csv")
    orig_products_count = len(df_products)
    
    # Standardize category casing
    old_categories = df_products['category'].copy()
    df_products['category'] = df_products['category'].astype(str).str.title()
    category_casing_fixes = (old_categories != df_products['category']).sum()
    
    # Handle missing unit prices (imputation)
    missing_prices = df_products['unit_price'].isnull().sum()
    if missing_prices > 0:
        # Impute missing unit price as cost price * 1.8 (standard markup)
        df_products['unit_price'] = df_products.apply(
            lambda row: row['cost_price'] * 1.8 if pd.isnull(row['unit_price']) else row['unit_price'],
            axis=1
        )
    
    dq_report["issues_logged"]["products"] = {
        "original_rows": orig_products_count,
        "category_casing_corrected": int(category_casing_fixes),
        "missing_prices_imputed": int(missing_prices),
        "cleaned_rows": len(df_products)
    }

    # ----------------------------------------------------
    # 3. Clean Customers Data
    # ----------------------------------------------------
    df_customers = pd.read_csv(f"{raw_dir}/customers.csv")
    orig_customers_count = len(df_customers)
    
    # Handle empty/missing names
    empty_names = (df_customers['customer_name'].isnull()) | (df_customers['customer_name'].str.strip() == "")
    empty_names_count = empty_names.sum()
    if empty_names_count > 0:
        # Fill missing names with 'Valued Customer'
        df_customers.loc[empty_names, 'customer_name'] = "Valued Customer"
        
    # Email Validation
    email_regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    invalid_emails = df_customers['email'].apply(lambda x: not re.match(email_regex, str(x)) if pd.notnull(x) else True)
    invalid_emails_count = invalid_emails.sum()
    if invalid_emails_count > 0:
        # Replace invalid emails with a placeholder or generated one
        df_customers.loc[invalid_emails, 'email'] = df_customers.loc[invalid_emails, 'customer_name'].apply(
            lambda name: f"{name.lower().replace(' ', '.') or 'customer'}@example.com"
        )
        
    dq_report["issues_logged"]["customers"] = {
        "original_rows": orig_customers_count,
        "empty_names_fixed": int(empty_names_count),
        "invalid_emails_corrected": int(invalid_emails_count),
        "cleaned_rows": len(df_customers)
    }

    # ----------------------------------------------------
    # 4. Clean Transactions Data
    # ----------------------------------------------------
    df_tx = pd.read_csv(f"{raw_dir}/transactions.csv")
    orig_tx_count = len(df_tx)
    
    # Deduplicate transactions (by transaction_id)
    duplicates_count = df_tx.duplicated(subset=['transaction_id']).sum()
    df_tx = df_tx.drop_duplicates(subset=['transaction_id'], keep='first')
    
    # Standardize and validate transaction dates
    # We will try parsing with format coercion, and drop invalid dates
    parsed_dates = pd.to_datetime(df_tx['transaction_date'], errors='coerce', format='mixed')
    invalid_dates_count = parsed_dates.isnull().sum()
    df_tx['transaction_date'] = parsed_dates
    # Drop rows with invalid dates
    df_tx = df_tx.dropna(subset=['transaction_date'])
    
    # Standardize date as ISO string (YYYY-MM-DD HH:MM:SS)
    df_tx['transaction_date'] = df_tx['transaction_date'].dt.strftime('%Y-%m-%d %H:%M:%S')

    # Impute missing unit price from product catalog lookup
    missing_tx_price_count = df_tx['unit_price'].isnull().sum()
    if missing_tx_price_count > 0:
        # Merge with products to get unit_price
        df_tx = df_tx.merge(df_products[['product_id', 'unit_price']], on='product_id', how='left', suffixes=('', '_catalog'))
        df_tx['unit_price'] = df_tx['unit_price'].fillna(df_tx['unit_price_catalog'])
        df_tx = df_tx.drop(columns=['unit_price_catalog'])
        
    # Impute discount: nulls to 0.0, invalid discounts (>1.0 or <0) to 0.0
    null_discounts = df_tx['discount'].isnull().sum()
    df_tx['discount'] = df_tx['discount'].fillna(0.0)
    
    invalid_discounts = (df_tx['discount'] > 1.0) | (df_tx['discount'] < 0.0)
    invalid_discounts_count = invalid_discounts.sum()
    df_tx.loc[invalid_discounts, 'discount'] = 0.0
    
    # Impute payment method
    null_payments = df_tx['payment_method'].isnull().sum()
    df_tx['payment_method'] = df_tx['payment_method'].fillna('Unknown')
    
    # Validate Quantity: Drop quantities <= 0 or null
    invalid_qty_rows = (df_tx['quantity'].isnull()) | (df_tx['quantity'] <= 0)
    invalid_qty_count = invalid_qty_rows.sum()
    df_tx = df_tx[~invalid_qty_rows]
    
    # Enforce Referential Integrity: Check store_id, product_id, customer_id
    invalid_cust_id_count = (~df_tx['customer_id'].isin(df_customers['customer_id'])).sum()
    df_tx = df_tx[df_tx['customer_id'].isin(df_customers['customer_id'])]
    
    invalid_prd_id_count = (~df_tx['product_id'].isin(df_products['product_id'])).sum()
    df_tx = df_tx[df_tx['product_id'].isin(df_products['product_id'])]
    
    invalid_str_id_count = (~df_tx['store_id'].isin(df_stores['store_id'])).sum()
    df_tx = df_tx[df_tx['store_id'].isin(df_stores['store_id'])]
    
    total_integrity_drops = invalid_cust_id_count + invalid_prd_id_count + invalid_str_id_count
    
    # Calculate revenue columns for subsequent analytics
    df_tx['quantity'] = df_tx['quantity'].astype(int)
    df_tx['unit_price'] = df_tx['unit_price'].astype(float)
    df_tx['discount'] = df_tx['discount'].astype(float)
    df_tx['gross_amount'] = df_tx['quantity'] * df_tx['unit_price']
    df_tx['net_amount'] = df_tx['gross_amount'] * (1 - df_tx['discount'])
    df_tx['net_amount'] = df_tx['net_amount'].round(2)
    
    dq_report["issues_logged"]["transactions"] = {
        "original_rows": orig_tx_count,
        "duplicate_rows_removed": int(duplicates_count),
        "invalid_dates_dropped": int(invalid_dates_count),
        "missing_prices_imputed": int(missing_tx_price_count),
        "null_discounts_filled": int(null_discounts),
        "invalid_discounts_reset": int(invalid_discounts_count),
        "null_payments_filled": int(null_payments),
        "invalid_quantities_dropped": int(invalid_qty_count),
        "referential_integrity_violations_dropped": int(total_integrity_drops),
        "cleaned_rows": len(df_tx)
    }

    # ----------------------------------------------------
    # Calculate Data Quality Metrics
    # ----------------------------------------------------
    total_issues = (
        stores_ws_fixes + city_case_fixes +
        category_casing_fixes + missing_prices +
        empty_names_count + invalid_emails_count +
        duplicates_count + invalid_dates_count + missing_tx_price_count +
        null_discounts + invalid_discounts_count + null_payments +
        invalid_qty_count + total_integrity_drops
    )
    
    # Let's define a Data Quality Score
    total_tx_issues = (duplicates_count + invalid_dates_count + missing_tx_price_count +
                       null_discounts + invalid_discounts_count + null_payments +
                       invalid_qty_count + total_integrity_drops)
    
    dq_score = max(0, 100 - (total_tx_issues / orig_tx_count * 100))
    
    dq_report["summary"] = {
        "total_anomalies_detected": int(total_issues),
        "data_quality_score": round(dq_score, 2),
        "status": "Excellent" if dq_score >= 95 else "Good" if dq_score >= 85 else "Needs Attention"
    }

    # Save cleaned datasets
    df_stores.to_csv(f"{cleaned_dir}/stores.csv", index=False)
    df_products.to_csv(f"{cleaned_dir}/products.csv", index=False)
    df_customers.to_csv(f"{cleaned_dir}/customers.csv", index=False)
    df_tx.to_csv(f"{cleaned_dir}/transactions.csv", index=False)
    
    # Save validation report
    with open(report_path, "w") as f:
        json.dump(dq_report, f, indent=4)
        
    print(f"Data cleaning pipeline finished. Cleaned files saved to '{cleaned_dir}'. Quality score: {dq_score:.2f}%.")
    return dq_report

if __name__ == "__main__":
    clean_and_validate_data()
