"""
============================================================================
CARE TRANSITION EFFICIENCY & PLACEMENT OUTCOME ANALYTICS
Main Execution Script - Runs the Complete Pipeline
============================================================================
Usage:
    python run_pipeline.py              # Run all phases
    python run_pipeline.py --profiling  # Run only profiling
    python run_pipeline.py --analysis   # Run only analysis
    python run_pipeline.py --forecast   # Run only forecasting
============================================================================
"""

import sys
import os
import argparse
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


def main():
    parser = argparse.ArgumentParser(
        description='Care Transition Efficiency & Placement Outcome Analytics Pipeline'
    )
    parser.add_argument('--profiling', action='store_true', help='Run data profiling only')
    parser.add_argument('--analysis', action='store_true', help='Run analysis only')
    parser.add_argument('--forecast', action='store_true', help='Run forecasting only')
    
    args = parser.parse_args()
    
    # If no specific flag, run everything
    run_all = not (args.profiling or args.analysis or args.forecast)
    
    print("+" + "-" * 78 + "+")
    print("|" + " CARE TRANSITION EFFICIENCY & PLACEMENT OUTCOME ANALYTICS".center(78) + "|")
    print("|" + " Complete Data Science Pipeline".center(78) + "|")
    print("+" + "-" * 78 + "+")
    
    start_time = time.time()
    
    # Phase 0: Data Profiling
    if run_all or args.profiling:
        print("\n" + "> PHASE 0: DATA PROFILING")
        from data_profiling import run_profiling
        df_clean, profiling_results = run_profiling()
        print(f"[OK] Profiling complete. Quality Grade: {profiling_results['quality_score']['grade']}")
    
    # Phase 1-11: Analysis
    if run_all or args.analysis:
        print("\n" + "> PHASE 1-11: ANALYSIS & KPI COMPUTATION")
        from analysis import run_analysis
        df_fe, analysis_results = run_analysis()
        print(f"[OK] Analysis complete. Features: {df_fe.shape[1]}")
    
    # ML & Forecasting
    if run_all or args.forecast:
        print("\n" + "> ML & FORECASTING")
        from forecasting import run_forecasting
        forecast_results = run_forecasting()
        print(f"[OK] Forecasting complete.")
    
    elapsed = round(time.time() - start_time, 1)
    
    print("\n" + "+" + "-" * 78 + "+")
    print("|" + f" PIPELINE COMPLETE  (Elapsed: {elapsed}s)".center(78) + "|")
    print("+" + "-" * 78 + "+")
    
    print("\nOutputs saved to:")
    print("  [DIR] outputs/profiling/     - Data quality reports & visualizations")
    print("  [DIR] outputs/analysis/      - KPI analysis & trend charts")
    print("  [DIR] outputs/forecasting/   - ML models & forecast charts")
    print("  [DIR] data/cleaned/          - Cleaned dataset")
    print("  [DIR] data/engineered/       - Feature-engineered dataset")
    
    print("\nTo launch CareFlow AI Enterprise Platform:")
    print("  Backend API:  uvicorn app.main:app --reload --port 8000 (inside /backend)")
    print("  React UI:     npm run dev (inside /frontend)")


if __name__ == '__main__':
    main()
