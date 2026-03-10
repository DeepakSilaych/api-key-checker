import click
from rich.console import Console
from rich.table import Table

from llm_checker.checker import AnthropicChecker, GeminiChecker, GroqChecker, OpenAIChecker
from llm_checker.models import HealthResult


def render_results(results: list[HealthResult]) -> None:
    console = Console()
    table = Table(title="LLM API Health Check", show_lines=True)

    table.add_column("Provider", style="bold")
    table.add_column("Status")
    table.add_column("Latency", justify="right")
    table.add_column("Default Model")
    table.add_column("Models (top 5)")
    table.add_column("Test Response")
    table.add_column("Error")

    for r in results:
        status = "[green]PASS[/green]" if r.passed else "[red]FAIL[/red]"
        latency = f"{r.latency_ms:.0f} ms" if r.latency_ms else "-"
        models = "\n".join(r.models) if r.models else "-"
        error = f"[red]{r.error}[/red]" if r.error else "-"

        table.add_row(
            r.provider,
            status,
            latency,
            r.default_model or "-",
            models,
            r.test_response or "-",
            error,
        )

    console.print(table)


@click.command()
@click.option("--openai-key", default=None, help="OpenAI API key")
@click.option("--anthropic-key", default=None, help="Anthropic API key")
@click.option("--gemini-key", default=None, help="Google Gemini API key")
@click.option("--groq-key", default=None, help="Groq API key")
def main(openai_key: str | None, anthropic_key: str | None, gemini_key: str | None, groq_key: str | None):
    """Health-check LLM provider APIs (OpenAI, Anthropic, Gemini, Groq)."""
    checkers = []
    if openai_key:
        checkers.append(OpenAIChecker(openai_key))
    if anthropic_key:
        checkers.append(AnthropicChecker(anthropic_key))
    if gemini_key:
        checkers.append(GeminiChecker(gemini_key))
    if groq_key:
        checkers.append(GroqChecker(groq_key))

    if not checkers:
        raise click.UsageError(
            "Provide at least one API key: --openai-key, --anthropic-key, --gemini-key, or --groq-key"
        )

    results = [c.check() for c in checkers]
    render_results(results)
