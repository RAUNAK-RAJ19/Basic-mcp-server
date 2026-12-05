import pandas as pd


def detect_outliers(frame: pd.DataFrame, method: str = "iqr", threshold: float = 1.5) -> dict:
    """Detect univariate numeric outliers using IQR fences or absolute Z-score."""
    if method not in {"iqr", "zscore"}:
        raise ValueError("method must be 'iqr' or 'zscore'.")
    if method == "iqr" and threshold <= 0:
        raise ValueError("IQR threshold must be greater than zero.")
    if method == "zscore" and threshold <= 0:
        raise ValueError("Z-score threshold must be greater than zero.")

    numeric = frame.select_dtypes(include="number")
    results = {}
    for column in numeric.columns:
        series = numeric[column].dropna()
        if series.empty:
            results[str(column)] = {"outlier_count": 0, "outlier_indices": [], "bounds": None}
            continue

        if method == "iqr":
            q1, q3 = series.quantile([0.25, 0.75])
            spread = q3 - q1
            lower, upper = q1 - threshold * spread, q3 + threshold * spread
            mask = (series < lower) | (series > upper)
            bounds = {"lower": float(lower), "upper": float(upper)}
        else:
            std = series.std(ddof=0)
            if std == 0:
                mask = pd.Series(False, index=series.index)
            else:
                mask = ((series - series.mean()).abs() / std) > threshold
            bounds = {"mean": float(series.mean()), "std": float(std), "zscore_threshold": float(threshold)}

        indices = [int(i) if isinstance(i, (int,)) else str(i) for i in series.index[mask]]
        results[str(column)] = {
            "outlier_count": int(mask.sum()),
            "outlier_indices": indices[:100],
            "bounds": bounds,
        }

    return {
        "method": method,
        "threshold": threshold,
        "columns": results,
        "note": "Univariate outlier flags require domain review; do not delete observations automatically.",
    }
