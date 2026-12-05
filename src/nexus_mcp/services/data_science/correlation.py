import pandas as pd


def correlation_matrix(frame: pd.DataFrame, method: str = "pearson") -> dict:
    """Calculate pairwise correlations for numeric columns."""
    if method not in {"pearson", "spearman", "kendall"}:
        raise ValueError("method must be pearson, spearman, or kendall.")
    numeric = frame.select_dtypes(include="number")
    if numeric.shape[1] < 2:
        raise ValueError("At least two numeric columns are required.")
    matrix = numeric.corr(method=method)
    matrix = matrix.astype(object).where(matrix.notna(), None)
    return {
        "method": method,
        "columns": [str(c) for c in matrix.columns],
        "matrix": {
            str(index): {str(column): value for column, value in row.items()}
            for index, row in matrix.iterrows()
        },
        "strong_pairs": _strong_pairs(matrix),
        "note": "Correlation measures association, not causation.",
    }


def _strong_pairs(matrix: pd.DataFrame) -> list[dict]:
    pairs = []
    columns = list(matrix.columns)
    for i, left in enumerate(columns):
        for right in columns[i + 1:]:
            value = matrix.loc[left, right]
            if pd.notna(value):
                pairs.append({
                    "feature_a": str(left),
                    "feature_b": str(right),
                    "correlation": round(float(value), 4),
                    "strength": "strong" if abs(value) >= 0.7 else "moderate" if abs(value) >= 0.4 else "weak",
                })
    return sorted(pairs, key=lambda item: abs(item["correlation"]), reverse=True)
