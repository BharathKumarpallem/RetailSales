# Retail Sales Data Analytics & Data Cleaning Pipeline

A production-grade retail data engineering and business intelligence (BI) system written in Python. This project generates realistic retail transaction datasets, automates a data quality and cleaning pipeline, loads cleaned datasets into a relational SQLite database (SQL), executes advanced sales/cohort analytics in Pandas, and compiles a premium, glassmorphic dark-theme interactive HTML dashboard report.

## 🚀 Key Features

1. **Automated Raw Data Generation (`src/generator.py`)**:
   - Creates stores, products, customers, and transaction histories spanning over a year.
   - Intentionally introduces anomalies like whitespace issues, casing mismatches, invalid emails, date formatting discrepancies, negative quantities, missing unit prices, duplicate orders, and referential integrity violations.
2. **Data Cleaning & Validation Pipeline (`src/pipeline.py`)**:
   - Standardizes text and formats columns.
   - Cleans date fields using datetime parsing.
   - Dedupes transaction logs.
   - Imputes missing unit prices and fills missing transaction attributes.
   - Validates data ranges and enforces referential integrity constraints.
   - Performs a complete data quality audit and outputs a metric report (`reports/data_quality_report.json`).
3. **Relational Database SQL Loader (`src/db_loader.py`)**:
   - Initializes a relational SQLite schema (`data/retail_sales.db`) with primary/foreign keys.
   - Loads clean datasets into `stores`, `products`, `customers`, and `transactions` tables.
   - Runs pre-defined SQL business intelligence queries (e.g. top products, monthly revenue, regions, payment methods).
4. **Advanced Analytical Calculations (`src/analytics.py`)**:
   - **RFM Customer Segmentation**: Computes Recency, Frequency, and Monetary scores, categorizing customers into behavioral groups ("Champions", "Loyal", "At Risk", "Lost").
   - **Cohort Retention Rates**: Groups customers by registration month and tracks repurchase rates over subsequent months.
   - **MoM Revenue and Order Growth**: Calculates month-over-month growth statistics.
5. **Interactive Dashboard (`reports/dashboard.html`)**:
   - Renders visual KPIs (Revenue, Transaction Volumes, AOV, Data Quality ratings).
   - Generates interactive Chart.js visualizations (revenue line plots, category donuts, store performance charts, RFM pies).
   - Displays dynamic heatmap tables for cohort retention.
   - Integrates search filters for the customer segments.
   - Embeds SQL query table results directly.
6. **Exploration Notebook (`notebooks/exploration.ipynb`)**:
   - step-by-step Jupyter guide walking through ingestion, SQL queries, plotting, and analytics.

---

## 📁 Directory Structure

```
RetailSales/
├── data/
│   ├── raw/                  # Auto-generated CSV files with data noise
│   ├── cleaned/              # Standardized clean CSV output files
│   └── retail_sales.db       # Relational SQLite database
├── notebooks/
│   └── exploration.ipynb     # Jupyter Notebook for exploratory analysis
├── reports/
│   ├── data_quality_report.json # DQ pipeline audit breakdown
│   └── dashboard.html        # Interactive glassmorphic HTML/JS dashboard
├── src/
│   ├── generator.py          # Mock transaction data builder
│   ├── pipeline.py          # Automated cleaning & validation script
│   ├── db_loader.py          # SQLite schema & SQL querying script
│   ├── analytics.py          # Advanced Pandas (RFM, Cohorts) script
│   └── reporter.py           # Dashboard generator
├── main.py                   # Main orchestrator CLI tool
├── requirements.txt          # Project dependencies (pandas, openpyxl, etc.)
└── README.md                 # Project documentation
```

---

## 🛠️ Getting Started

### Prerequisites

You need **Python 3.10+** installed on your system.

### 1. Install Dependencies

Open a command line or terminal inside the `RetailSales` project folder and run:

```bash
pip install -r requirements.txt
```

### 2. Run the Full Analytics Pipeline

Execute the master orchestrator script (`main.py`) to run the mock data generator, pipeline cleaning, SQL database loading, analytics, and dashboard compiler in a single command:

```bash
python main.py
```

To run a specific phase in isolation, use the `--step` flag:
- `python main.py --step generate` (Generates raw files only)
- `python main.py --step clean` (Cleans and validates the data)
- `python main.py --step db` (Loads data to SQLite and queries it)
- `python main.py --step analytics` (Calculates cohorts and RFM segments)
- `python main.py --step report` (Compiles HTML reports)

---

## 📊 Viewing the Dashboard

Once `python main.py` completes, it generates:
- **`reports/dashboard.html`**

Simply **double-click** `reports/dashboard.html` to open it in any web browser (Chrome, Edge, Firefox, Safari). The dashboard is fully self-contained and does not require running a Python server. You can click on the navigation tabs at the top to explore the different sections:
- **Executive Overview**: Key cards, revenue trends, category splits, and store graphs.
- **SQL Analysis Tables**: Raw SQL query results showing top products and growth.
- **Data Quality & Pipeline Log**: Data quality score and list of repaired anomalies.
- **Customer RFM Segmenter**: List of customers searchable by name or group.

---

## 📓 Exploratory Notebook

To walk through the analysis interactively:
1. Start Jupyter:
   ```bash
   jupyter notebook
   ```
2. Navigate to the `notebooks/` directory and open **`exploration.ipynb`**.
3. Run cells to view step-by-step cleaning logs, run SQL queries, and display Matplotlib heatmaps.
