from __future__ import annotations

import json
from typing import Annotated

import typer

from api_agent.catalog import Catalog
from api_agent.citations import citation_lines
from api_agent.executor import Executor, run_sync
from api_agent.planner import Planner
from api_agent.result_store import ResultStore

app = typer.Typer(help="Registry-driven API research agent commands.")
catalog_app = typer.Typer(help="Search and inspect the API catalog.")
app.add_typer(catalog_app, name="catalog")


@catalog_app.command("search")
def search_catalog(
    query: Annotated[str, typer.Argument(help="Catalog search query.")],
    category: Annotated[str | None, typer.Option(help="Optional category filter.")] = None,
    auth: Annotated[str | None, typer.Option(help="Optional auth filter, e.g. none.")] = None,
    limit: Annotated[int, typer.Option(min=1, max=50)] = 10,
) -> None:
    catalog = Catalog.load()
    results = catalog.search(query, category=category, auth=auth, limit=limit)
    typer.echo(json.dumps([entry.model_dump(mode="json") for entry in results], indent=2))


@catalog_app.command("status")
def catalog_status() -> None:
    catalog = Catalog.load()
    typer.echo(json.dumps({"total": len(catalog.entries), "statuses": catalog.statuses()}, indent=2))


@app.command("plan")
def plan_research(
    query: Annotated[str, typer.Argument(help="Research question or topic.")],
    max_sources: Annotated[int, typer.Option(min=1, max=10)] = 3,
    require_no_auth: Annotated[bool, typer.Option(help="Exclude keyed APIs.")] = True,
) -> None:
    plan = Planner(Catalog.load()).plan(
        query, max_sources=max_sources, require_no_auth=require_no_auth
    )
    typer.echo(plan.model_dump_json(indent=2))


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
    max_sources: Annotated[int, typer.Option(min=1, max=10)] = 3,
    require_no_auth: Annotated[bool, typer.Option(help="Exclude keyed APIs.")] = True,
) -> None:
    envelopes = run_sync(
        Executor().run_research_plan(query, max_sources=max_sources, require_no_auth=require_no_auth)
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


@app.command("summarize")
def summarize_results(
    result_ids: Annotated[list[str], typer.Argument(help="Result IDs returned by run/research.")]
) -> None:
    typer.echo(json.dumps(ResultStore().summarize(result_ids), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    app()