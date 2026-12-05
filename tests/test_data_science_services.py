import pandas as pd
import pytest

from nexus_mcp.services.data_science.cleaning import clean_dataframe
from nexus_mcp.services.data_science.correlation import correlation_matrix
from nexus_mcp.services.data_science.outliers import detect_outliers
from nexus_mcp.services.data_science.profiling import automated_eda_dataframe, profile_dataframe


def sample_frame():
    return pd.DataFrame({
        "age": [20, 21, None, 22, 100],
        "score": [80, 85, 90, 95, 100],
        "group": ["a", "a", "b", "b", "c"],
    })


def test_profile_counts_missing_values():
    result = profile_dataframe(sample_frame())
    assert result["rows"] == 5
    assert result["columns_count"] == 3
    assert result["missing_values_total"] == 1


def test_automated_eda_contains_recommendations():
    result = automated_eda_dataframe(sample_frame())
    assert "numeric_summary" in result
    assert result["recommendations"]


def test_correlation_requires_two_numeric_columns():
    result = correlation_matrix(sample_frame(), "pearson")
    assert "age" in result["matrix"]
    with pytest.raises(ValueError):
        correlation_matrix(pd.DataFrame({"only": [1, 2, 3]}))


def test_iqr_outlier_detection_flags_extreme_value():
    result = detect_outliers(sample_frame(), "iqr", 1.5)
    assert result["columns"]["age"]["outlier_count"] == 1


def test_cleaning_does_not_mutate_original():
    frame = sample_frame()
    original_missing = int(frame.isna().sum().sum())
    cleaned, report = clean_dataframe(frame, missing_strategy="median")
    assert int(frame.isna().sum().sum()) == original_missing
    assert report["missing_after"] == 0
    assert cleaned["age"].isna().sum() == 0
