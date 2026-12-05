import pandas as pd


def profile_dataframe(frame: pd.DataFrame, sample_rows: int = 5) -> dict:
    """Create a JSON-safe dataset profile."""
    if not 1 <= sample_rows <= 20:
        raise ValueError("sample_rows must be between 1 and 20.")

    missing = frame.isna().sum()
    columns = []
    for name in frame.columns:
        series = frame[name]
        columns.append({
            "name": str(name),
            "dtype": str(series.dtype),
            "non_null": int(series.notna().sum()),
            "missing": int(series.isna().sum()),
            "missing_percent": round(float(series.isna().mean() * 100), 2),
            "unique": int(series.nunique(dropna=True)),
        })

    sample = frame.head(sample_rows).astype(object).where(frame.head(sample_rows).notna(), None)
    return {
        "rows": int(frame.shape[0]),
        "columns_count": int(frame.shape[1]),
        "columns": columns,
        "missing_values_total": int(missing.sum()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "memory_bytes": int(frame.memory_usage(index=True, deep=True).sum()),
        "sample": sample.to_dict(orient="records"),
    }


def automated_eda_dataframe(frame: pd.DataFrame) -> dict:
    """Produce a compact automated EDA report without writing files."""
    profile = profile_dataframe(frame, sample_rows=5)
    numeric = frame.select_dtypes(include="number")
    categorical = frame.select_dtypes(exclude="number")

    numeric_summary = {}
    if not numeric.empty:
        desc = numeric.describe().transpose()
        numeric_summary = {
            str(column): {
                str(metric): (None if pd.isna(value) else float(value))
                for metric, value in row.items()
            }
            for column, row in desc.iterrows()
        }

    categorical_summary = {}
    for column in categorical.columns:
        counts = categorical[column].astype("string").fillna("<missing>").value_counts().head(10)
        categorical_summary[str(column)] = {
            "unique": int(categorical[column].nunique(dropna=True)),
            "top_values": {str(k): int(v) for k, v in counts.items()},
        }

    recommendations = []
    for col in frame.columns:
        missing_count = int(frame[col].isna().sum())
        if missing_count:
            recommendations.append({
                "column": str(col),
                "issue": "missing_values",
                "recommendation": "Review missingness; choose an imputation strategy appropriate to the feature and task.",
            })
    duplicate_count = int(frame.duplicated().sum())
    if duplicate_count:
        recommendations.append({
            "issue": "duplicate_rows",
            "count": duplicate_count,
            "recommendation": "Inspect duplicate records before removing them.",
        })
    if not recommendations:
        recommendations.append({"issue": "none_detected", "recommendation": "No missing values or duplicate rows detected."})

    return {
        "profile": profile,
        "numeric_summary": numeric_summary,
        "categorical_summary": categorical_summary,
        "recommendations": recommendations,
        "limitations": [
            "Automated findings are descriptive, not causal.",
            "Review domain context before cleaning or transforming data.",
        ],
    }
