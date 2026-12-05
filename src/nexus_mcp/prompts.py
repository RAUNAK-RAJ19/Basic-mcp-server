def register_prompts(mcp) -> None:
    @mcp.prompt()
    def code_review(language: str, focus: str = "correctness, security, readability") -> str:
        """Create a structured code-review prompt."""
        return (
            f"Review the supplied {language} code. Focus on {focus}. "
            "Identify concrete defects, explain impact, propose minimal fixes, "
            "and distinguish verified issues from assumptions. Do not invent code context."
        )

    @mcp.prompt()
    def dataset_analysis(dataset_description: str, objective: str) -> str:
        """Create a practical data-analysis prompt."""
        return (
            f"Dataset: {dataset_description}\\n"
            f"Objective: {objective}\\n"
            "Propose a reproducible analysis plan covering data quality, exploratory "
            "analysis, suitable visualizations, assumptions, and limitations. "
            "Do not claim results without inspecting the data."
        )
