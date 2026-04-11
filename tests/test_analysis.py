"""Tests for the KPI dashboard analysis.

Write at least 3 tests:
1. test_extraction_returns_dataframes — extract_data returns a dict of DataFrames
2. test_kpi_computation_returns_expected_keys — compute_kpis returns a dict with your 5 KPI names
3. test_statistical_test_returns_pvalue — run_statistical_tests returns results with p-values
"""
import sys
from pathlib import Path
import pytest
import pandas as pd

# -----------------------
# Fix: make 'analysis' importable
# -----------------------
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

import analysis
from analysis import (
    connect_db,
    extract_data,
    compute_kpis,
    run_statistical_tests,
)


def test_extraction_returns_dataframes():
    """Connect to the database, extract data, and verify the result is a dict of DataFrames."""
    engine = connect_db()
    data_dict = extract_data(engine)

    # Check return type and structure
    assert isinstance(data_dict, dict), "extract_data should return a dict"
    expected_tables = {"customers", "products", "orders", "order_items"}
    actual_tables = set(data_dict.keys())
    assert actual_tables == expected_tables, f"Expected tables {expected_tables}, got {actual_tables}"

    # Check each value is a non-empty DataFrame
    for table, df in data_dict.items():
        assert isinstance(df, pd.DataFrame), f"{table} is not a DataFrame"
        assert len(df) > 0, f"{table} DataFrame is empty"


def test_kpi_computation_returns_expected_keys():
    """Compute KPIs and verify the result contains all expected KPI names."""
    engine = connect_db()
    data = extract_data(engine)
    kpi_results = compute_kpis(data)

    # Check return type
    assert isinstance(kpi_results, dict), "compute_kpis should return a dict"

    # Your 5 KPI names (must match exactly kpi_framework.md)
    expected_kpi_keys = {
        "Monthly Revenue",
        "Weekly Orders",
        "Average Order Value",
        "Revenue by City",
        "Top Product Category",
    }
    actual_kpi_keys = set(kpi_results.keys())

    assert actual_kpi_keys == expected_kpi_keys, (
        f"Expected KPIs {expected_kpi_keys}, got {actual_kpi_keys}"
    )

    # Optional: check some types
    for name, value in kpi_results.items():
        if "Revenue" in name or "Orders" in name or "City" in name:
            assert isinstance(value, pd.DataFrame), f"{name} should be a DataFrame"
        elif "Average Order Value" in name:
            assert isinstance(value, float), f"{name} should be a float"
        elif "Top Product Category" in name:
            assert isinstance(value, pd.Series), f"{name} should be a Series"


def test_statistical_test_returns_pvalue():
    """Run statistical tests and verify results include p-values."""
    engine = connect_db()
    data = extract_data(engine)
    stat_results = run_statistical_tests(data)

    # Check return type
    assert isinstance(stat_results, dict), "run_statistical_tests should return a dict"
    assert len(stat_results) >= 1, "No test results returned"

    # At least one result should have a numeric p-value in [0, 1]
    found_pvalue = False
    for test_name, results in stat_results.items():
        assert isinstance(results, dict), f"Result {test_name} is not a dict"

        if "p-value" in results:
            p_val = results["p-value"]
            assert isinstance(p_val, (float, int)), f"p-value {p_val} is not numeric"
            assert 0 <= p_val <= 1, f"p-value {p_val} is not in [0, 1]"
            found_pvalue = True

    assert found_pvalue, "No numeric p-value found in results"
    