import pandas as pd
import numpy as np
from datetime import datetime

def perform_advanced_analytics(cleaned_dir="data/cleaned"):
    """
    Performs RFM analysis, Cohort retention analysis, and MoM sales growth calculations.
    Returns results as a dictionary of DataFrames.
    """
    print("Performing advanced Pandas analytics (RFM, Cohorts, and growth rates)...")
    
    df_stores = pd.read_csv(f"{cleaned_dir}/stores.csv")
    df_products = pd.read_csv(f"{cleaned_dir}/products.csv")
    df_customers = pd.read_csv(f"{cleaned_dir}/customers.csv")
    df_tx = pd.read_csv(f"{cleaned_dir}/transactions.csv")
    
    # Parse dates
    df_tx['transaction_date'] = pd.to_datetime(df_tx['transaction_date'])
    df_customers['join_date'] = pd.to_datetime(df_customers['join_date'])
    
    analytics_results = {}

    # ----------------------------------------------------
    # 1. RFM Analysis (Recency, Frequency, Monetary)
    # ----------------------------------------------------
    # Baseline date for recency (day after the last transaction date)
    max_date = df_tx['transaction_date'].max()
    baseline_date = max_date + pd.Timedelta(days=1)
    
    # Group by customer_id
    rfm = df_tx.groupby('customer_id').agg({
        'transaction_date': lambda x: (baseline_date - x.max()).days, # Recency
        'transaction_id': 'count',                                   # Frequency
        'net_amount': 'sum'                                          # Monetary
    }).reset_index()
    
    rfm.columns = ['customer_id', 'recency', 'frequency', 'monetary']
    
    # Assign scores from 1 to 5 (5 is best, e.g. low recency, high frequency, high monetary)
    # Use qcut, fallback to rank if data is highly skewed or lacks unique bin edges
    try:
        rfm['R_score'] = pd.qcut(rfm['recency'], 5, labels=[5, 4, 3, 2, 1])
    except ValueError:
        rfm['R_score'] = pd.qcut(rfm['recency'].rank(method='first'), 5, labels=[5, 4, 3, 2, 1])
        
    try:
        rfm['F_score'] = pd.qcut(rfm['frequency'], 5, labels=[1, 2, 3, 4, 5])
    except ValueError:
        rfm['F_score'] = pd.qcut(rfm['frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
        
    try:
        rfm['M_score'] = pd.qcut(rfm['monetary'], 5, labels=[1, 2, 3, 4, 5])
    except ValueError:
        rfm['M_score'] = pd.qcut(rfm['monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])

    # Convert scores to int
    rfm['R_score'] = rfm['R_score'].astype(int)
    rfm['F_score'] = rfm['F_score'].astype(int)
    rfm['M_score'] = rfm['M_score'].astype(int)
    
    # Combined score
    rfm['RFM_Segment'] = rfm.apply(segment_rfm, axis=1)
    
    # Merge back name and email for presentation
    rfm = rfm.merge(df_customers[['customer_id', 'customer_name', 'email']], on='customer_id', how='left')
    
    # Count of customers in each segment
    segment_counts = rfm['RFM_Segment'].value_counts().reset_index()
    segment_counts.columns = ['segment', 'customer_count']
    
    analytics_results["rfm_summary"] = rfm
    analytics_results["rfm_segments"] = segment_counts

    # ----------------------------------------------------
    # 2. Cohort Retention Analysis
    # ----------------------------------------------------
    # Cohort is defined by the month a customer joined
    df_customers['cohort_month'] = df_customers['join_date'].dt.to_period('M')
    df_tx['order_month'] = df_tx['transaction_date'].dt.to_period('M')
    
    # Merge customer join details into transactions
    df_cohort = df_tx.merge(df_customers[['customer_id', 'cohort_month']], on='customer_id', how='left')
    
    # Group by cohort and order month, counting unique customers
    cohort_group = df_cohort.groupby(['cohort_month', 'order_month']).agg(n_customers=('customer_id', 'nunique')).reset_index()
    
    # Period distance: difference in months
    cohort_group['period_number'] = (cohort_group['order_month'] - cohort_group['cohort_month']).apply(lambda x: x.n)
    
    # Filter where period_number is positive (orders occurred on or after joining)
    cohort_group = cohort_group[cohort_group['period_number'] >= 0]
    
    # Pivot cohort table
    cohort_pivot = cohort_group.pivot(index='cohort_month', columns='period_number', values='n_customers')
    
    # Calculate cohort size (period 0 is the starting size)
    cohort_size = cohort_pivot.iloc[:, 0]
    
    # Calculate retention rate as percentage
    retention_pivot = cohort_pivot.divide(cohort_size, axis=0)
    retention_pivot = retention_pivot.round(4) * 100
    
    # Reset index and convert period columns to strings for easy serialization
    retention_df = retention_pivot.reset_index()
    retention_df['cohort_month'] = retention_df['cohort_month'].astype(str)
    
    # Fill N/As with 0.0 representing no retention for those periods
    retention_df = retention_df.fillna(0.0)
    
    analytics_results["cohort_retention"] = retention_df

    # ----------------------------------------------------
    # 3. Month-over-Month (MoM) Growth
    # ----------------------------------------------------
    monthly_sales = df_tx.groupby('order_month').agg(
        revenue=('net_amount', 'sum'),
        orders=('transaction_id', 'count')
    ).reset_index()
    
    monthly_sales['order_month'] = monthly_sales['order_month'].astype(str)
    monthly_sales['mom_revenue_growth_pct'] = monthly_sales['revenue'].pct_change().round(4) * 100
    monthly_sales['mom_orders_growth_pct'] = monthly_sales['orders'].pct_change().round(4) * 100
    
    # Replace NaN with 0.0 (for the first month where growth is not applicable)
    monthly_sales = monthly_sales.fillna(0.0)
    
    analytics_results["mom_growth"] = monthly_sales

    print("Pandas analytics completed successfully.")
    return analytics_results

def segment_rfm(row):
    """
    Segments customers based on Recency, Frequency, and Monetary scores.
    """
    r, f, m = row['R_score'], row['F_score'], row['M_score']
    avg_fm = (f + m) / 2
    
    if r >= 4 and avg_fm >= 4:
        return 'Champions'
    elif r >= 3 and avg_fm >= 3:
        return 'Loyal Customers'
    elif r >= 4 and avg_fm >= 1:
        return 'Recent Buyers / Promising'
    elif r <= 2 and avg_fm >= 4:
        return "Can't Lose Them"
    elif r <= 2 and avg_fm <= 2:
        return 'Lost / Hibernating'
    else:
        return 'Need Attention'

if __name__ == "__main__":
    perform_advanced_analytics()
