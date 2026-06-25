import argparse
import time
import os
from src.generator import generate_mock_data
from src.pipeline import clean_and_validate_data
from src.db_loader import load_data_to_sqlite
from src.analytics import perform_advanced_analytics
from src.reporter import generate_html_report

def main():
    parser = argparse.ArgumentParser(description="Retail Sales Data Analytics & BI Pipeline")
    parser.add_argument("--raw-dir", default="data/raw", help="Directory for raw input files")
    parser.add_argument("--clean-dir", default="data/cleaned", help="Directory for cleaned output files")
    parser.add_argument("--db-path", default="data/retail_sales.db", help="Path to SQLite database")
    parser.add_argument("--report-json", default="reports/data_quality_report.json", help="Path to write data quality JSON report")
    parser.add_argument("--report-html", default="reports/dashboard.html", help="Path to write interactive HTML dashboard")
    parser.add_argument("--step", choices=["generate", "clean", "db", "analytics", "report", "all"], default="all",
                        help="Run a specific step or the entire pipeline (default: all)")
    
    args = parser.parse_args()
    
    start_time = time.time()
    print("=" * 60)
    print("  RETAIL SALES DATA ANALYTICS & PIPELINE ORCHESTRATOR  ")
    print("=" * 60)

    # 1. Generate Step
    if args.step in ["generate", "all"]:
        t0 = time.time()
        print("\n--- STEP 1: GENERATING MOCK SALES DATA ---")
        generate_mock_data(output_dir=args.raw_dir)
        print(f"Mock generation finished in {time.time() - t0:.2f} seconds.")

    # 2. Clean & Validate Step
    dq_report = None
    if args.step in ["clean", "all"]:
        t0 = time.time()
        print("\n--- STEP 2: DATA CLEANING & VALIDATION PIPELINE ---")
        dq_report = clean_and_validate_data(
            raw_dir=args.raw_dir,
            cleaned_dir=args.clean_dir,
            report_path=args.report_json
        )
        print(f"Data cleaning finished in {time.time() - t0:.2f} seconds.")
    
    # 3. Database SQL Loading
    sql_results = None
    if args.step in ["db", "all"]:
        t0 = time.time()
        print("\n--- STEP 3: RELATIONAL DB LOADER (SQL) ---")
        sql_results = load_data_to_sqlite(
            cleaned_dir=args.clean_dir,
            db_path=args.db_path
        )
        print(f"Database insertion and SQL queries finished in {time.time() - t0:.2f} seconds.")

    # 4. Advanced Analytics Engine (Pandas)
    analytics_results = None
    if args.step in ["analytics", "all"]:
        t0 = time.time()
        print("\n--- STEP 4: ADVANCED DATA ANALYTICS (PANDAS) ---")
        analytics_results = perform_advanced_analytics(
            cleaned_dir=args.clean_dir
        )
        print(f"Pandas analytics finished in {time.time() - t0:.2f} seconds.")

    # 5. Visual Dashboard Generation
    if args.step in ["report", "all"]:
        t0 = time.time()
        print("\n--- STEP 5: VISUAL DASHBOARD COMPILING ---")
        
        # Load from disk if step ran in isolation and variables are not memory-cached
        if sql_results is None:
            print("Running DB Loader query fallback for report...")
            sql_results = load_data_to_sqlite(cleaned_dir=args.clean_dir, db_path=args.db_path)
            
        if analytics_results is None:
            print("Running Analytics fallback for report...")
            analytics_results = perform_advanced_analytics(cleaned_dir=args.clean_dir)
            
        generate_html_report(
            cleaned_data_dir=args.clean_dir,
            sql_results=sql_results,
            analytics_results=analytics_results,
            dq_report_path=args.report_json,
            output_path=args.report_html
        )
        print(f"Report generation finished in {time.time() - t0:.2f} seconds.")

    print("\n" + "=" * 60)
    print(f"Pipeline executed successfully in {time.time() - start_time:.2f} seconds.")
    if args.step in ["report", "all"]:
        print(f"Interactive Dashboard HTML generated at: {os.path.abspath(args.report_html)}")
        print("Double-click the dashboard file to view the metrics in your browser.")
    print("=" * 60)

if __name__ == "__main__":
    main()
