from nexus_mcp.services.data_science.cleaning import clean_dataframe
from nexus_mcp.services.data_science.correlation import correlation_matrix
from nexus_mcp.services.data_science.io import load_csv_from_workspace
from nexus_mcp.services.data_science.outliers import detect_outliers
from nexus_mcp.services.data_science.profiling import automated_eda_dataframe, profile_dataframe


def register_data_science_tools(mcp) -> None:
    @mcp.tool()
    def csv_profile(path: str, sample_rows: int = 5) -> dict:
        """Profile a CSV: dimensions, column types, missingness, uniqueness and sample rows."""
        frame, _ = load_csv_from_workspace(path)
        return profile_dataframe(frame, sample_rows)

    @mcp.tool()
    def csv_numeric_summary(path: str) -> dict:
        """Return descriptive statistics for numeric CSV columns."""
        frame, _ = load_csv_from_workspace(path)
        numeric = frame.select_dtypes(include="number")
        if numeric.empty:
            return {"message": "No numeric columns found.", "columns": []}
        summary = numeric.describe().transpose()
        return {
            str(column): {
                str(metric): (None if value != value else float(value))
                for metric, value in row.items()
            }
            for column, row in summary.iterrows()
        }

    @mcp.tool()
    def automated_eda(path: str) -> dict:
        """Generate an automated EDA report with profiles, summaries and data-quality recommendations."""
        frame, _ = load_csv_from_workspace(path)
        return automated_eda_dataframe(frame)

    @mcp.tool()
    def correlation_analysis(path: str, method: str = "pearson") -> dict:
        """Calculate Pearson, Spearman or Kendall correlations for numeric columns."""
        frame, _ = load_csv_from_workspace(path)
        return correlation_matrix(frame, method)

    @mcp.tool()
    def detect_dataset_outliers(path: str, method: str = "iqr", threshold: float = 1.5) -> dict:
        """Flag numeric outliers using IQR (default threshold 1.5) or Z-score (often 3)."""
        frame, _ = load_csv_from_workspace(path)
        return detect_outliers(frame, method, threshold)

    @mcp.tool()
    def clean_dataset(
        path: str,
        missing_strategy: str = "none",
        drop_duplicates: bool = False,
    ) -> dict:
        """Preview cleaning results and return a report; original CSV is never modified or overwritten."""
        frame, _ = load_csv_from_workspace(path)
        cleaned, report = clean_dataframe(frame, drop_duplicates, missing_strategy)
        report["preview"] = cleaned.head(10).astype(object).where(cleaned.head(10).notna(), None).to_dict(orient="records")
        report["columns"] = [str(c) for c in cleaned.columns]
        return report
