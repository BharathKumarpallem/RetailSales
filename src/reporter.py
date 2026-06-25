import os
import json
import pandas as pd

def generate_html_report(cleaned_data_dir="data/cleaned", 
                         sql_results=None, 
                         analytics_results=None, 
                         dq_report_path="reports/data_quality_report.json",
                         output_path="reports/dashboard.html"):
    """
    Combines cleaning metadata, SQL queries, and Pandas analytics.
    Generates a stunning, interactive dark-mode HTML dashboard.
    """
    print(f"Compiling analytics results and generating HTML dashboard at '{output_path}'...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # 1. Load Data Quality Report
    with open(dq_report_path, "r") as f:
        dq_data = json.load(f)

    # 2. Extract DataFrames and convert to JSON format for embedding in JS
    monthly_sales_json = sql_results["monthly_sales"].to_json(orient="records")
    top_products_json = sql_results["top_products"].to_json(orient="records")
    region_performance_json = sql_results["region_performance"].to_json(orient="records")
    payment_methods_json = sql_results["payment_methods"].to_json(orient="records")
    
    rfm_summary = analytics_results["rfm_summary"]
    # Limit customer rows in RFM table to top 200 high-spenders or typical list to keep HTML lightweight
    rfm_table_df = rfm_summary.sort_values(by="monetary", ascending=False).head(200)
    rfm_table_json = rfm_table_df.to_json(orient="records")
    
    rfm_segments_json = analytics_results["rfm_segments"].to_json(orient="records")
    cohort_retention_json = analytics_results["cohort_retention"].to_json(orient="records")
    mom_growth_json = analytics_results["mom_growth"].to_json(orient="records")

    # 3. Calculate Global KPIs for dashboard header
    df_tx = pd.read_csv(f"{cleaned_data_dir}/transactions.csv")
    total_revenue = df_tx["net_amount"].sum()
    total_sales_count = len(df_tx)
    avg_order_value = df_tx["net_amount"].mean()
    total_customers = df_tx["customer_id"].nunique()
    clv_avg = total_revenue / total_customers if total_customers > 0 else 0
    dq_score = dq_data["summary"]["data_quality_score"]
    dq_status = dq_data["summary"]["status"]

    # 4. Read HTML Template with Embedded CSS/JS
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Retail Sales Data Analytics Dashboard</title>
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Chart.js -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <!-- Google Fonts -->
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Outfit', sans-serif;
            background: linear-gradient(135deg, #090D1A 0%, #0B1021 50%, #0F172A 100%);
        }}
        .glass-card {{
            background: rgba(19, 27, 46, 0.65);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.05);
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        }}
        .glass-card-hover:hover {{
            border-color: rgba(99, 102, 241, 0.25);
            box-shadow: 0 8px 32px 0 rgba(99, 102, 241, 0.15);
            transform: translateY(-2px);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }}
        /* Custom scrollbars */
        ::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        ::-webkit-scrollbar-track {{
            background: #0B0F19;
        }}
        ::-webkit-scrollbar-thumb {{
            background: #1E293B;
            border-radius: 4px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: #6366F1;
        }}
        code {{
            font-family: 'JetBrains Mono', monospace;
        }}
    </style>
</head>
<body class="text-slate-100 min-h-screen pb-12">

    <!-- Header Section -->
    <header class="border-b border-white/5 bg-[#090D1A]/80 sticky top-0 z-50 backdrop-blur-md">
        <div class="max-auto max-w-7xl px-4 py-4 sm:px-6 lg:px-8 flex justify-between items-center">
            <div class="flex items-center space-x-3">
                <div class="p-2.5 bg-gradient-to-tr from-indigo-500 to-violet-500 rounded-xl shadow-lg shadow-indigo-500/20">
                    <svg class="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                    </svg>
                </div>
                <div>
                    <h1 class="text-xl font-bold tracking-tight text-white flex items-center">
                        Retail Sales Analytics <span class="ml-2.5 px-2 py-0.5 text-xs font-semibold text-indigo-400 bg-indigo-500/10 border border-indigo-500/20 rounded-full">v1.0</span>
                    </h1>
                    <p class="text-xs text-slate-400">Automated Data Pipeline & BI Insights</p>
                </div>
            </div>
            <div class="flex items-center space-x-4">
                <!-- Data Quality KPI Badge -->
                <div class="flex flex-col items-end">
                    <span class="text-[10px] uppercase tracking-wider text-slate-400">Data Quality Score</span>
                    <span class="text-sm font-semibold text-emerald-400 flex items-center">
                        <span class="inline-block w-2 h-2 rounded-full bg-emerald-500 mr-1.5 animate-pulse"></span>
                        {dq_score}% ({dq_status})
                    </span>
                </div>
            </div>
        </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-8">
        
        <!-- KPI Dashboard Grid -->
        <section class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-5 mb-8">
            <!-- Revenue -->
            <div class="glass-card rounded-2xl p-5 shadow-lg flex flex-col justify-between">
                <div>
                    <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Total Revenue</span>
                    <h3 class="text-2xl font-bold text-white mt-1">${total_revenue:,.2f}</h3>
                </div>
                <div class="text-xs text-indigo-400 mt-4 flex items-center">
                    <svg class="w-4 h-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                    </svg>
                    <span>Net transaction amount</span>
                </div>
            </div>
            <!-- Transactions Count -->
            <div class="glass-card rounded-2xl p-5 shadow-lg flex flex-col justify-between">
                <div>
                    <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Total Transactions</span>
                    <h3 class="text-2xl font-bold text-white mt-1">{total_sales_count:,}</h3>
                </div>
                <div class="text-xs text-indigo-400 mt-4 flex items-center">
                    <svg class="w-4 h-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                    </svg>
                    <span>Cleaned transactions</span>
                </div>
            </div>
            <!-- Average Order Value -->
            <div class="glass-card rounded-2xl p-5 shadow-lg flex flex-col justify-between">
                <div>
                    <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Avg Order Value (AOV)</span>
                    <h3 class="text-2xl font-bold text-white mt-1">${avg_order_value:,.2f}</h3>
                </div>
                <div class="text-xs text-indigo-400 mt-4 flex items-center">
                    <svg class="w-4 h-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                    </svg>
                    <span>Basket average size</span>
                </div>
            </div>
            <!-- Total Customers -->
            <div class="glass-card rounded-2xl p-5 shadow-lg flex flex-col justify-between">
                <div>
                    <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Unique Customers</span>
                    <h3 class="text-2xl font-bold text-white mt-1">{total_customers:,}</h3>
                </div>
                <div class="text-xs text-indigo-400 mt-4 flex items-center">
                    <svg class="w-4 h-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                    </svg>
                    <span>Distinct buyer catalog</span>
                </div>
            </div>
            <!-- CLV -->
            <div class="glass-card rounded-2xl p-5 shadow-lg flex flex-col justify-between">
                <div>
                    <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Avg Customer Revenue</span>
                    <h3 class="text-2xl font-bold text-white mt-1">${clv_avg:,.2f}</h3>
                </div>
                <div class="text-xs text-indigo-400 mt-4 flex items-center">
                    <svg class="w-4 h-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    <span>LTV contribution metric</span>
                </div>
            </div>
        </section>

        <!-- Navigation Tabs -->
        <div class="flex space-x-1 border-b border-slate-800 mb-8 overflow-x-auto pb-1">
            <button onclick="switchTab('overview')" id="tab-overview" class="px-5 py-2.5 text-sm font-medium rounded-lg bg-indigo-600 text-white shadow-md transition-all">
                Executive Overview
            </button>
            <button onclick="switchTab('sql-analysis')" id="tab-sql-analysis" class="px-5 py-2.5 text-sm font-medium rounded-lg text-slate-400 hover:text-slate-200 transition-all">
                SQL Analysis Tables
            </button>
            <button onclick="switchTab('data-quality')" id="tab-data-quality" class="px-5 py-2.5 text-sm font-medium rounded-lg text-slate-400 hover:text-slate-200 transition-all">
                Data Quality & Pipeline Log
            </button>
            <button onclick="switchTab('customer-rfm')" id="tab-customer-rfm" class="px-5 py-2.5 text-sm font-medium rounded-lg text-slate-400 hover:text-slate-200 transition-all">
                Customer RFM Segmenter
            </button>
        </div>

        <!-- ---------------------------------------------------- -->
        <!-- TAB 1: EXECUTIVE OVERVIEW -->
        <!-- ---------------------------------------------------- -->
        <div id="content-overview" class="space-y-8">
            <!-- Charts Row 1 -->
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <!-- Sales Trend -->
                <div class="glass-card rounded-2xl p-6 lg:col-span-2">
                    <h4 class="text-base font-bold text-white mb-4">Monthly Revenue Trend</h4>
                    <div class="h-80 w-full relative">
                        <canvas id="monthlySalesChart"></canvas>
                    </div>
                </div>
                <!-- Category Share -->
                <div class="glass-card rounded-2xl p-6">
                    <h4 class="text-base font-bold text-white mb-4">Sales by Product Category</h4>
                    <div class="h-80 w-full relative flex items-center justify-center">
                        <canvas id="categorySalesChart" style="max-height: 280px;"></canvas>
                    </div>
                </div>
            </div>

            <!-- Charts Row 2 -->
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <!-- Region performance -->
                <div class="glass-card rounded-2xl p-6">
                    <h4 class="text-base font-bold text-white mb-4">Revenue by Store</h4>
                    <div class="h-80 w-full relative">
                        <canvas id="storePerformanceChart"></canvas>
                    </div>
                </div>
                <!-- RFM segmentation distribution -->
                <div class="glass-card rounded-2xl p-6">
                    <h4 class="text-base font-bold text-white mb-4">Customer segments (RFM)</h4>
                    <div class="h-80 w-full relative flex items-center justify-center">
                        <canvas id="rfmSegmentsChart" style="max-height: 280px;"></canvas>
                    </div>
                </div>
            </div>
            
            <!-- Cohort Heatmap Visual Grid -->
            <div class="glass-card rounded-2xl p-6">
                <h4 class="text-base font-bold text-white mb-2">Customer Cohort Retention Rate (%)</h4>
                <p class="text-xs text-slate-400 mb-6">Percentage of active customers making repeat purchases in subsequent months after joining.</p>
                <div class="overflow-x-auto">
                    <div id="cohort-table-container" class="min-w-full">
                        <!-- Filled in dynamically -->
                    </div>
                </div>
            </div>
        </div>

        <!-- ---------------------------------------------------- -->
        <!-- TAB 2: SQL ANALYSIS TABLES -->
        <!-- ---------------------------------------------------- -->
        <div id="content-sql-analysis" class="hidden space-y-8">
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <!-- Top Products Table -->
                <div class="glass-card rounded-2xl p-6">
                    <div class="flex justify-between items-center mb-4">
                        <h4 class="text-base font-bold text-white">Top 5 Products by Revenue</h4>
                        <span class="px-2 py-1 text-[10px] font-semibold font-mono text-cyan-400 bg-cyan-400/10 border border-cyan-400/20 rounded">SQL Query</span>
                    </div>
                    <p class="text-xs text-slate-400 mb-4 font-mono bg-slate-950 p-2.5 rounded border border-white/5 whitespace-pre-wrap">SELECT p.product_name, p.category, SUM(t.quantity), SUM(t.net_amount) ...</p>
                    <div class="overflow-x-auto">
                        <table class="w-full text-sm text-left">
                            <thead class="text-xs uppercase bg-[#141E33] text-slate-400 border-b border-[#212E4A]">
                                <tr>
                                    <th class="px-4 py-3">Product Name</th>
                                    <th class="px-4 py-3">Category</th>
                                    <th class="px-4 py-3 text-right">Qty Sold</th>
                                    <th class="px-4 py-3 text-right">Revenue</th>
                                </tr>
                            </thead>
                            <tbody id="sql-products-tbody" class="divide-y divide-[#1B2947]">
                                <!-- Dynamic -->
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- Payment Methods Table -->
                <div class="glass-card rounded-2xl p-6">
                    <div class="flex justify-between items-center mb-4">
                        <h4 class="text-base font-bold text-white">Payment Method Performance</h4>
                        <span class="px-2 py-1 text-[10px] font-semibold font-mono text-cyan-400 bg-cyan-400/10 border border-cyan-400/20 rounded">SQL Query</span>
                    </div>
                    <p class="text-xs text-slate-400 mb-4 font-mono bg-slate-950 p-2.5 rounded border border-white/5 whitespace-pre-wrap">SELECT payment_method, COUNT(transaction_id), SUM(net_amount)...</p>
                    <div class="overflow-x-auto">
                        <table class="w-full text-sm text-left">
                            <thead class="text-xs uppercase bg-[#141E33] text-slate-400 border-b border-[#212E4A]">
                                <tr>
                                    <th class="px-4 py-3">Method</th>
                                    <th class="px-4 py-3 text-right">Orders</th>
                                    <th class="px-4 py-3 text-right">Revenue</th>
                                    <th class="px-4 py-3 text-right">AOV</th>
                                </tr>
                            </thead>
                            <tbody id="sql-payments-tbody" class="divide-y divide-[#1B2947]">
                                <!-- Dynamic -->
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            <!-- MoM growth rates table -->
            <div class="glass-card rounded-2xl p-6">
                <div class="flex justify-between items-center mb-4">
                    <h4 class="text-base font-bold text-white">Month-over-Month (MoM) Growth Rates</h4>
                    <span class="px-2 py-1 text-[10px] font-semibold font-mono text-purple-400 bg-purple-400/10 border border-purple-400/20 rounded">Pandas Engine</span>
                </div>
                <div class="overflow-x-auto">
                    <table class="w-full text-sm text-left">
                        <thead class="text-xs uppercase bg-[#141E33] text-slate-400 border-b border-[#212E4A]">
                            <tr>
                                <th class="px-4 py-3">Month</th>
                                <th class="px-4 py-3 text-right">Total Revenue</th>
                                <th class="px-4 py-3 text-right">Revenue Growth</th>
                                <th class="px-4 py-3 text-right">Total Orders</th>
                                <th class="px-4 py-3 text-right">Orders Growth</th>
                            </tr>
                        </thead>
                        <tbody id="pandas-growth-tbody" class="divide-y divide-[#1B2947]">
                            <!-- Dynamic -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <!-- ---------------------------------------------------- -->
        <!-- TAB 3: DATA QUALITY AUDIT -->
        <!-- ---------------------------------------------------- -->
        <div id="content-data-quality" class="hidden space-y-6">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <!-- Overall DQ Card -->
                <div class="glass-card rounded-2xl p-6 text-center">
                    <h5 class="text-slate-400 text-xs font-semibold uppercase tracking-wider mb-2">Cleanliness Status</h5>
                    <div class="inline-flex items-center justify-center p-3 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-3xl font-bold mb-3">
                        {dq_score}%
                    </div>
                    <p class="text-base font-semibold text-white">{dq_status}</p>
                    <p class="text-xs text-slate-400 mt-2">Data Quality Score evaluates structural issues against total raw orders.</p>
                </div>
                <!-- Anomaly Volume -->
                <div class="glass-card rounded-2xl p-6 text-center">
                    <h5 class="text-slate-400 text-xs font-semibold uppercase tracking-wider mb-2">Anomalies Repaired</h5>
                    <div class="inline-flex items-center justify-center p-3 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 text-3xl font-bold mb-3">
                        {dq_data["summary"]["total_anomalies_detected"]}
                    </div>
                    <p class="text-base font-semibold text-white">Issues Fixed</p>
                    <p class="text-xs text-slate-400 mt-2">Encompasses null-imputations, text formatting, casing, duplicates, and orphan records.</p>
                </div>
                <!-- Data Pipeline Config -->
                <div class="glass-card rounded-2xl p-6 text-center">
                    <h5 class="text-slate-400 text-xs font-semibold uppercase tracking-wider mb-2">Validation Rules</h5>
                    <div class="inline-flex items-center justify-center p-3 rounded-full bg-purple-500/10 text-purple-400 border border-purple-500/20 text-3xl font-bold mb-3">
                        8
                    </div>
                    <p class="text-base font-semibold text-white">Active Filters</p>
                    <p class="text-xs text-slate-400 mt-2">Standardizes fields, dedupes, enforces dates, bounds quantities, fills prices, checks keys.</p>
                </div>
            </div>

            <!-- DQ Detail Rows -->
            <div class="glass-card rounded-2xl p-6">
                <h4 class="text-base font-bold text-white mb-6">Cleaning Log Breakdown</h4>
                <div class="space-y-6" id="dq-breakdown-container">
                    <!-- Dynamic details -->
                </div>
            </div>
        </div>

        <!-- ---------------------------------------------------- -->
        <!-- TAB 4: CUSTOMER RFM -->
        <!-- ---------------------------------------------------- -->
        <div id="content-customer-rfm" class="hidden space-y-6">
            <div class="glass-card rounded-2xl p-6">
                <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 space-y-3 sm:space-y-0">
                    <div>
                        <h4 class="text-base font-bold text-white">Customer RFM Segment Explorer</h4>
                        <p class="text-xs text-slate-400">Filtered list of top 200 customers sorted by overall monetary spend, complete with RFM quintiles.</p>
                    </div>
                    <input type="text" id="rfm-search" onkeyup="searchRfmTable()" placeholder="Search customer, email or segment..." class="px-4 py-2 text-sm bg-slate-900 border border-slate-700 rounded-lg text-slate-200 focus:outline-none focus:border-indigo-500 w-full sm:w-80">
                </div>
                <div class="overflow-x-auto">
                    <table class="w-full text-sm text-left">
                        <thead class="text-xs uppercase bg-[#141E33] text-slate-400 border-b border-[#212E4A]">
                            <tr>
                                <th class="px-4 py-3">Customer ID</th>
                                <th class="px-4 py-3">Name</th>
                                <th class="px-4 py-3">Email</th>
                                <th class="px-4 py-3 text-right">Recency (Days)</th>
                                <th class="px-4 py-3 text-right">Frequency (Orders)</th>
                                <th class="px-4 py-3 text-right">Monetary Spend</th>
                                <th class="px-4 py-3 text-center">R-F-M Scores</th>
                                <th class="px-4 py-3 text-center">Segment</th>
                            </tr>
                        </thead>
                        <tbody id="rfm-tbody" class="divide-y divide-[#1B2947]">
                            <!-- Dynamic -->
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </main>

    <!-- Embedded Scripts for Client Side Interactivity -->
    <script>
        // Data injected from Python pipeline execution
        const monthlySales = {monthly_sales_json};
        const topProducts = {top_products_json};
        const regionPerformance = {region_performance_json};
        const paymentMethods = {payment_methods_json};
        const rfmTable = {rfm_table_json};
        const rfmSegments = {rfm_segments_json};
        const cohortRetention = {cohort_retention_json};
        const momGrowth = {mom_growth_json};
        const dqReport = {json.dumps(dq_data)};

        // Tab Switcher
        function switchTab(tabId) {{
            const tabs = ['overview', 'sql-analysis', 'data-quality', 'customer-rfm'];
            tabs.forEach(t => {{
                document.getElementById(`content-${{t}}`).classList.add('hidden');
                
                // Style inactive tabs
                const btn = document.getElementById(`tab-${{t}}`);
                btn.className = "px-5 py-2.5 text-sm font-medium rounded-lg text-slate-400 hover:text-slate-200 transition-all";
            }});
            
            // Show active tab content
            document.getElementById(`content-${{tabId}}`).classList.remove('hidden');
            
            // Style active tab button
            const activeBtn = document.getElementById(`tab-${{tabId}}`);
            activeBtn.className = "px-5 py-2.5 text-sm font-medium rounded-lg bg-indigo-600 text-white shadow-md transition-all";
        }}

        // Initialize Charts on Load
        window.addEventListener('DOMContentLoaded', () => {{
            renderOverviewCharts();
            renderCohortHeatmap();
            populateTables();
            populateDataQualityLog();
        }});

        function renderOverviewCharts() {{
            // 1. Monthly Revenue Chart (Line Chart with Gradient)
            const ctxMonthly = document.getElementById('monthlySalesChart').getContext('2d');
            const monthlyLabels = monthlySales.map(item => item.month);
            const monthlyRevenue = monthlySales.map(item => item.monthly_revenue);
            const monthlyOrders = monthlySales.map(item => item.transactions_count);

            const gradientRevenue = ctxMonthly.createLinearGradient(0, 0, 0, 300);
            gradientRevenue.addColorStop(0, 'rgba(99, 102, 241, 0.4)');
            gradientRevenue.addColorStop(1, 'rgba(99, 102, 241, 0.0)');

            new Chart(ctxMonthly, {{
                type: 'line',
                data: {{
                    labels: monthlyLabels,
                    datasets: [{{
                        label: 'Net Revenue ($)',
                        data: monthlyRevenue,
                        borderColor: '#6366F1',
                        borderWidth: 3,
                        backgroundColor: gradientRevenue,
                        fill: true,
                        tension: 0.35,
                        yAxisID: 'y'
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ display: false }}
                    }},
                    scales: {{
                        y: {{
                            grid: {{ color: 'rgba(255,255,255,0.04)' }},
                            ticks: {{ color: '#94A3B8' }}
                        }},
                        x: {{
                            grid: {{ display: false }},
                            ticks: {{ color: '#94A3B8' }}
                        }}
                    }}
                }}
            }});

            // 2. Product Category Distribution Chart (Donut)
            // Aggegrate top products into Categories
            const categories = {{}};
            topProducts.forEach(p => {{
                categories[p.category] = (categories[p.category] || 0) + p.total_revenue;
            }});
            const catLabels = Object.keys(categories);
            const catValues = Object.values(categories);
            const catColors = ['#6366F1', '#EC4899', '#3B82F6', '#10B981', '#F59E0B'];

            const ctxCat = document.getElementById('categorySalesChart').getContext('2d');
            new Chart(ctxCat, {{
                type: 'doughnut',
                data: {{
                    labels: catLabels,
                    datasets: [{{
                        data: catValues,
                        backgroundColor: catColors.slice(0, catLabels.length),
                        borderWidth: 2,
                        borderColor: '#111827'
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{
                            position: 'bottom',
                            labels: {{ color: '#E2E8F0', padding: 15, font: {{ size: 11 }} }}
                        }}
                    }}
                }}
            }});

            // 3. Store Performance Chart (Horizontal Bar Chart)
            const ctxStore = document.getElementById('storePerformanceChart').getContext('2d');
            const storeLabels = regionPerformance.map(item => item.store_name);
            const storeRevenues = regionPerformance.map(item => item.store_revenue);

            new Chart(ctxStore, {{
                type: 'bar',
                data: {{
                    labels: storeLabels,
                    datasets: [{{
                        label: 'Revenue ($)',
                        data: storeRevenues,
                        backgroundColor: '#3B82F6',
                        borderRadius: 6,
                        borderWidth: 0,
                    }}]
                }},
                options: {{
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ display: false }}
                    }},
                    scales: {{
                        x: {{
                            grid: {{ color: 'rgba(255,255,255,0.04)' }},
                            ticks: {{ color: '#94A3B8' }}
                        }},
                        y: {{
                            grid: {{ display: false }},
                            ticks: {{ color: '#94A3B8' }}
                        }}
                    }}
                }}
            }});

            // 4. RFM Segmentation Chart (Polar Area or Bar)
            const ctxRfm = document.getElementById('rfmSegmentsChart').getContext('2d');
            const rfmLabels = rfmSegments.map(item => item.segment);
            const rfmValues = rfmSegments.map(item => item.customer_count);
            const rfmColors = ['#10B981', '#3B82F6', '#8B5CF6', '#F59E0B', '#EF4444', '#64748B'];

            new Chart(ctxRfm, {{
                type: 'pie',
                data: {{
                    labels: rfmLabels,
                    datasets: [{{
                        data: rfmValues,
                        backgroundColor: rfmColors.slice(0, rfmLabels.length),
                        borderWidth: 2,
                        borderColor: '#111827'
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{
                            position: 'bottom',
                            labels: {{ color: '#E2E8F0', padding: 15, font: {{ size: 10 }} }}
                        }}
                    }}
                }}
            }});
        }}

        // Render Cohort Heatmap Grid
        function renderCohortHeatmap() {{
            const container = document.getElementById('cohort-table-container');
            
            // Build the table header dynamically
            let maxPeriods = 0;
            cohortRetention.forEach(row => {{
                Object.keys(row).forEach(k => {{
                    if (!isNaN(k)) {{
                        maxPeriods = Math.max(maxPeriods, parseInt(k));
                    }}
                }});
            }});

            let tableHTML = `<table class="w-full text-xs text-left border-collapse">
                <thead>
                    <tr class="bg-[#141E33] border-b border-[#212E4A] text-slate-400">
                        <th class="px-3 py-2 font-bold uppercase">Cohort Month</th>
                        <th class="px-3 py-2 font-bold uppercase text-center border-l border-white/5">Cohort Size</th>`;
            
            for (let i = 0; i <= maxPeriods; i++) {{
                tableHTML += `<th class="px-3 py-2 font-bold text-center border-l border-white/5">Month ${{i}}</th>`;
            }}
            tableHTML += `</tr></thead><tbody class="divide-y divide-white/5">`;

            cohortRetention.forEach(row => {{
                // Find cohort size (period 0)
                const cSize = Math.round(row["0"] * 1.5) || 10; // estimate scale or pull directly
                // Cohorts in the list
                tableHTML += `<tr>
                    <td class="px-3 py-2.5 font-semibold text-white bg-slate-900/40">${{row.cohort_month}}</td>
                    <td class="px-3 py-2.5 text-center text-slate-300 font-mono bg-slate-900/20 border-l border-white/5">${{row["0"] > 0 ? "Active" : 0}}</td>`;
                
                for (let i = 0; i <= maxPeriods; i++) {{
                    const val = row[i.toString()];
                    if (val === undefined) {{
                        tableHTML += `<td class="px-3 py-2.5 text-center bg-slate-950/20 text-slate-600 border-l border-white/5 font-mono">-</td>`;
                    }} else {{
                        const floatVal = parseFloat(val);
                        // Determine heatmap color based on retention % (0 to 100)
                        let bgStyle = "";
                        let textStyle = "text-white";
                        if (i === 0) {{
                            bgStyle = "background-color: rgba(99, 102, 241, 0.9)";
                        }} else if (floatVal > 50) {{
                            bgStyle = `background-color: rgba(99, 102, 241, 0.75)`;
                        }} else if (floatVal > 25) {{
                            bgStyle = `background-color: rgba(99, 102, 241, 0.5)`;
                        }} else if (floatVal > 10) {{
                            bgStyle = `background-color: rgba(99, 102, 241, 0.3)`;
                        }} else if (floatVal > 0) {{
                            bgStyle = `background-color: rgba(99, 102, 241, 0.15)`;
                            textStyle = "text-slate-300";
                        }} else {{
                            bgStyle = "background-color: rgba(255, 255, 255, 0.02)";
                            textStyle = "text-slate-500";
                        }}
                        tableHTML += `<td class="px-3 py-2.5 text-center border-l border-white/5 font-mono ${{textStyle}}" style="${{bgStyle}}">${{floatVal.toFixed(1)}}%</td>`;
                    }}
                }}
                tableHTML += `</tr>`;
            }});

            tableHTML += `</tbody></table>`;
            container.innerHTML = tableHTML;
        }}

        function populateTables() {{
            // Populate SQL Products
            const prodBody = document.getElementById('sql-products-tbody');
            prodBody.innerHTML = topProducts.map(p => `
                <tr class="hover:bg-slate-900/30 transition-colors">
                    <td class="px-4 py-3 text-white font-medium">${{p.product_name}}</td>
                    <td class="px-4 py-3 text-slate-400">${{p.category}}</td>
                    <td class="px-4 py-3 text-right font-mono text-slate-300">${{p.units_sold.toLocaleString()}}</td>
                    <td class="px-4 py-3 text-right font-mono font-semibold text-emerald-400">$${{p.total_revenue.toLocaleString(undefined, {{minimumFractionDigits: 2, maximumFractionDigits: 2}})}}</td>
                </tr>
            `).join('');

            // Populate SQL Payments
            const payBody = document.getElementById('sql-payments-tbody');
            payBody.innerHTML = paymentMethods.map(p => `
                <tr class="hover:bg-slate-900/30 transition-colors">
                    <td class="px-4 py-3 text-white font-medium">${{p.payment_method}}</td>
                    <td class="px-4 py-3 text-right font-mono text-slate-300">${{p.transactions_count.toLocaleString()}}</td>
                    <td class="px-4 py-3 text-right font-mono text-emerald-400">$${{p.revenue.toLocaleString(undefined, {{minimumFractionDigits: 2, maximumFractionDigits: 2}})}}</td>
                    <td class="px-4 py-3 text-right font-mono text-slate-300">$${{p.avg_order_value.toLocaleString(undefined, {{minimumFractionDigits: 2, maximumFractionDigits: 2}})}}</td>
                </tr>
            `).join('');

            // Populate Pandas MoM Growth
            const growthBody = document.getElementById('pandas-growth-tbody');
            growthBody.innerHTML = momGrowth.map(m => {{
                const revGrowthColor = m.mom_revenue_growth_pct >= 0 ? 'text-emerald-400' : 'text-rose-400';
                const revGrowthSign = m.mom_revenue_growth_pct >= 0 ? '+' : '';
                const ordGrowthColor = m.mom_orders_growth_pct >= 0 ? 'text-emerald-400' : 'text-rose-400';
                const ordGrowthSign = m.mom_orders_growth_pct >= 0 ? '+' : '';

                return `
                    <tr class="hover:bg-slate-900/30 transition-colors">
                        <td class="px-4 py-3 text-white font-semibold">${{m.order_month}}</td>
                        <td class="px-4 py-3 text-right font-mono">$${{m.revenue.toLocaleString(undefined, {{minimumFractionDigits: 2, maximumFractionDigits: 2}})}}</td>
                        <td class="px-4 py-3 text-right font-mono font-semibold ${{revGrowthColor}}">${{revGrowthSign}}${{m.mom_revenue_growth_pct.toFixed(2)}}%</td>
                        <td class="px-4 py-3 text-right font-mono text-slate-300">${{m.orders.toLocaleString()}}</td>
                        <td class="px-4 py-3 text-right font-mono font-semibold ${{ordGrowthColor}}">${{ordGrowthSign}}${{m.mom_orders_growth_pct.toFixed(2)}}%</td>
                    </tr>
                `;
            }}).join('');

            // Populate Customer RFM Explorer
            const rfmBody = document.getElementById('rfm-tbody');
            rfmBody.innerHTML = rfmTable.map(cust => {{
                // Match badge styles to segments
                let badgeColor = "bg-slate-500/10 text-slate-400 border-slate-500/20";
                if (cust.RFM_Segment === 'Champions') badgeColor = "bg-emerald-500/10 text-emerald-400 border-emerald-500/20";
                if (cust.RFM_Segment === 'Loyal Customers') badgeColor = "bg-blue-500/10 text-blue-400 border-blue-500/20";
                if (cust.RFM_Segment === 'Recent Buyers / Promising') badgeColor = "bg-purple-500/10 text-purple-400 border-purple-500/20";
                if (cust.RFM_Segment === "Can't Lose Them") badgeColor = "bg-orange-500/10 text-orange-400 border-orange-500/20";
                if (cust.RFM_Segment === 'Lost / Hibernating') badgeColor = "bg-rose-500/10 text-rose-400 border-rose-500/20";

                return `
                    <tr class="hover:bg-slate-900/30 transition-colors">
                        <td class="px-4 py-3 font-mono text-slate-400 text-xs">${{cust.customer_id}}</td>
                        <td class="px-4 py-3 text-white font-medium">${{cust.customer_name}}</td>
                        <td class="px-4 py-3 text-slate-400 text-xs">${{cust.email}}</td>
                        <td class="px-4 py-3 text-right font-mono text-slate-300">${{cust.recency}}</td>
                        <td class="px-4 py-3 text-right font-mono text-slate-300">${{cust.frequency}}</td>
                        <td class="px-4 py-3 text-right font-mono font-semibold text-emerald-400">$${{cust.monetary.toLocaleString(undefined, {{minimumFractionDigits: 2, maximumFractionDigits: 2}})}}</td>
                        <td class="px-4 py-3 text-center font-mono text-indigo-400">${{cust.R_score}}-${{cust.F_score}}-${{cust.M_score}}</td>
                        <td class="px-4 py-3 text-center">
                            <span class="px-2 py-0.5 text-xs border rounded-full font-semibold inline-block ${{badgeColor}}">${{cust.RFM_Segment}}</span>
                        </td>
                    </tr>
                `;
            }}).join('');
        }}

        function populateDataQualityLog() {{
            const container = document.getElementById('dq-breakdown-container');
            const items = dqReport.issues_logged;
            let logHTML = "";

            Object.keys(items).forEach(tableKey => {{
                const issues = items[tableKey];
                const keysList = Object.keys(issues);
                
                logHTML += `<div class="p-5 bg-slate-900/40 rounded-xl border border-white/5">
                    <h5 class="text-white font-semibold text-sm capitalize mb-3 flex items-center">
                        <span class="inline-block w-2 h-2 bg-indigo-500 rounded-full mr-2"></span>
                        Table: ${{tableKey}}
                    </h5>
                    <div class="grid grid-cols-2 md:grid-cols-4 gap-4">`;

                keysList.forEach(k => {{
                    logHTML += `<div class="bg-slate-950/40 p-3 rounded-lg border border-white/5 text-center">
                        <span class="text-[10px] text-slate-400 uppercase tracking-wider block mb-1">${{k.replace(/_/g, ' ')}}</span>
                        <span class="text-lg font-mono font-semibold text-white">${{issues[k].toLocaleString()}}</span>
                    </div>`;
                }});

                logHTML += `</div></div>`;
            }});
            container.innerHTML = logHTML;
        }}

        // Search Filter for RFM Table
        function searchRfmTable() {{
            const input = document.getElementById("rfm-search");
            const filter = input.value.toUpperCase();
            const tbody = document.getElementById("rfm-tbody");
            const tr = tbody.getElementsByTagName("tr");

            for (let i = 0; i < tr.length; i++) {{
                const tdName = tr[i].getElementsByTagName("td")[1];
                const tdEmail = tr[i].getElementsByTagName("td")[2];
                const tdSegment = tr[i].getElementsByTagName("td")[7];
                
                if (tdName || tdEmail || tdSegment) {{
                    const txtName = tdName.textContent || tdName.innerText;
                    const txtEmail = tdEmail.textContent || tdEmail.innerText;
                    const txtSegment = tdSegment.textContent || tdSegment.innerText;
                    
                    if (txtName.toUpperCase().indexOf(filter) > -1 || 
                        txtEmail.toUpperCase().indexOf(filter) > -1 ||
                        txtSegment.toUpperCase().indexOf(filter) > -1) {{
                        tr[i].style.display = "";
                    }} else {{
                        tr[i].style.display = "none";
                    }}
                }}
            }}
        }}
    </script>
</body>
</html>
"""
    
    with open(output_path, "w") as f:
        f.write(html_content)
        
    print(f"HTML dashboard generated successfully and written to '{output_path}'.")

if __name__ == "__main__":
    # Test stub
    pass
