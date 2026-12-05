import pandas as pd


def clean_dataframe(
    frame: pd.DataFrame,
    drop_duplicates: bool = False,
    missing_strategy: str = "none",
) -> tuple[pd.DataFrame, dict]:
    """Return a cleaned copy; supported missing strategies: none, drop_rows, median, mean, mode."""
    if missing_strategy not in {"none", "drop_rows", "median", "mean", "mode"}:
        raise ValueError("missing_strategy must be none, drop_rows, median, mean, or mode.")

    cleaned = frame.copy()
    before_rows = len(cleaned)
    before_missing = int(cleaned.isna().sum().sum())
    duplicates_removed = 0

    if drop_duplicates:
        duplicates_removed = int(cleaned.duplicated().sum())
        cleaned = cleaned.drop_duplicates()

    if missing_strategy == "drop_rows":
        cleaned = cleaned.dropna()
    elif missing_strategy in {"median", "mean"}:
        numeric = cleaned.select_dtypes(include="number").columns
        for column in numeric:
            if missing_strategy == "median":
                fill_value = cleaned[column].median()
            else:
                fill_value = cleaned[column].mean()
            if pd.notna(fill_value):
                cleaned[column] = cleaned[column].fillna(fill_value)
    elif missing_strategy == "mode":
        for column in cleaned.columns:
            modes = cleaned[column].mode(dropna=True)
            if not modes.empty:
                cleaned[column] = cleaned[column].fillna(modes.iloc[0])

    report = {
        "rows_before": int(before_rows),
        "rows_after": int(len(cleaned)),
        "rows_removed": int(before_rows - len(cleaned)),
        "missing_before": before_missing,
        "missing_after": int(cleaned.isna().sum().sum()),
        "duplicates_removed": duplicates_removed,
        "missing_strategy": missing_strategy,
        "note": "Cleaning is performed in memory. Original CSV is never overwritten.",
    }
    return cleaned, report
