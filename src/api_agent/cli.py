from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from api_agent.catalog import Catalog, ProfileRegistry
from api_agent.citations import citation_lines, render_citation_pack_markdown
from api_agent.executor import Executor, run_sync
from api_agent.planner import Planner
from api_agent.query_log import QueryLog
from api_agent.result_store import ResultStore

PROFILE_HELP = "Research profile name from config/research_profiles.json."

app = typer.Typer(help="Registry-driven API research agent commands.")
catalog_app = typer.Typer(help="Search and inspect the API catalog.")
app.add_typer(catalog_app, name="catalog")


def _check_profile(profile: str | None) -> None:
    """Report an unknown profile name as a parameter error, not a traceback."""
    try:
        ProfileRegistry.load().get(profile)
    except KeyError as exc:
        raise typer.BadParameter(str(exc.args[0])) from exc


@catalog_app.command("search")
def search_catalog(
    query: Annotated[str, typer.Argument(help="Catalog search query.")],
    category: Annotated[str | None, typer.Option(help="Optional primary category filter.")] = None,
    tag: Annotated[str | None, typer.Option(help="Optional secondary category slug filter.")] = None,
    auth: Annotated[str | None, typer.Option(help="Optional auth filter, e.g. none.")] = None,
    limit: Annotated[int, typer.Option(min=1, max=50)] = 10,
) -> None:
    catalog = Catalog.load()
    results = catalog.search(query, category=category, tag=tag, auth=auth, limit=limit)
    typer.echo(json.dumps([entry.model_dump(mode="json") for entry in results], indent=2))


@catalog_app.command("status")
def catalog_status() -> None:
    catalog = Catalog.load()
    typer.echo(json.dumps({"total": len(catalog.entries), "statuses": catalog.statuses()}, indent=2))


@app.command("plan")
def plan_research(
    query: Annotated[str, typer.Argument(help="Research question or topic.")],
    profile: Annotated[str | None, typer.Option(help=PROFILE_HELP)] = None,
    max_sources: Annotated[int | None, typer.Option(min=1, max=10)] = None,
    require_no_auth: Annotated[bool | None, typer.Option(help="Exclude keyed APIs.")] = None,
) -> None:
    _check_profile(profile)
    plan = Planner(Catalog.load()).plan(
        query, profile=profile, max_sources=max_sources, require_no_auth=require_no_auth
    )
    typer.echo(plan.model_dump_json(indent=2))


@app.command("profiles")
def list_profiles() -> None:
    registry = ProfileRegistry.load()
    typer.echo(
        json.dumps(
            {name: profile.model_dump(mode="json") for name, profile in registry.profiles.items()},
            indent=2,
        )
    )


@app.command("run")
def run_api_operation(
    api_id: Annotated[str, typer.Argument(help="Catalog API id.")],
    operation: Annotated[str, typer.Argument(help="Allowlisted operation name.")],
    params: Annotated[str, typer.Option(help="JSON object of operation parameters.")] = "{}",
) -> None:
    parsed_params = json.loads(params)
    if not isinstance(parsed_params, dict):
        raise typer.BadParameter("--params must be a JSON object")
    envelope = run_sync(Executor().run_api_operation(api_id, operation, parsed_params))
    payload = envelope.model_dump(mode="json")
    payload["result_id"] = ResultStore.result_id(envelope)
    typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))


@app.command("research")
def run_research_plan(
    query: Annotated[str, typer.Argument(help="Research question or topic.")],
    profile: Annotated[str | None, typer.Option(help=PROFILE_HELP)] = None,
    max_sources: Annotated[int | None, typer.Option(min=1, max=10)] = None,
    require_no_auth: Annotated[bool | None, typer.Option(help="Exclude keyed APIs.")] = None,
) -> None:
    _check_profile(profile)
    envelopes = run_sync(
        Executor().run_research_plan(
            query, profile=profile, max_sources=max_sources, require_no_auth=require_no_auth
        )
    )
    payload = {
        "results": [
            envelope.model_dump(mode="json") | {"result_id": ResultStore.result_id(envelope)}
            for envelope in envelopes
        ],
        "citations": citation_lines(envelopes),
    }
    typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))


@app.command("results")
def list_results(
    limit: Annotated[int, typer.Option(min=1, max=100, help="Maximum results to list.")] = 20,
) -> None:
    typer.echo(json.dumps(ResultStore().list_recent(limit=limit), indent=2, ensure_ascii=False))


@app.command("queries")
def list_queries(
    limit: Annotated[int, typer.Option(min=1, max=100, help="Maximum queries to list.")] = 20,
) -> None:
    typer.echo(json.dumps(QueryLog().list_recent(limit=limit), indent=2, ensure_ascii=False))


@app.command("summarize")
def summarize_results(
    result_ids: Annotated[list[str], typer.Argument(help="Result IDs returned by run/research.")]
) -> None:
    typer.echo(json.dumps(ResultStore().summarize(result_ids), indent=2, ensure_ascii=False))


@app.command("citations")
def export_citations(
    result_ids: Annotated[list[str], typer.Argument(help="Result IDs returned by run/research.")],
    output_format: Annotated[
        str, typer.Option("--format", help="'json' or 'markdown'.")
    ] = "json",
    output: Annotated[
        Path | None, typer.Option(help="Write the citation pack to this file instead of stdout.")
    ] = None,
) -> None:
    """Export a citation pack for the given result IDs, ready to drop into a research report."""
    if output_format not in {"json", "markdown"}:
        raise typer.BadParameter("--format must be 'json' or 'markdown'")

    pack = ResultStore().citation_pack(result_ids)
    text = (
        render_citation_pack_markdown(pack)
        if output_format == "markdown"
        else json.dumps(pack, indent=2, ensure_ascii=False)
    )

    if output is None:
        typer.echo(text)
        return
    output.write_text(text, encoding="utf-8")
    typer.echo(f"Wrote citation pack to {output}")


if __name__ == "__main__":
    app()