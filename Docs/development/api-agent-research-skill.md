---
name: api-agent-research
description: Build, extend, and validate this API Agent repository's registry-driven public API research workflows. Use when working on API catalog entries, public API adapters, allowlisted operations, planner heuristics, executor behavior, normalization envelopes, citations, MCP tool surface, smoke tests, or Codex project commands for API research.
---

# API Agent Research

## Overview

Use this skill specification to preserve the project architecture: a searchable API registry, deterministic planning, allowlisted adapter operations, normalized result envelopes, and citations.

The intended repository-scoped Codex skill path is `.agents/skills/api-agent-research/SKILL.md`. In the current managed sandbox, `.agents` is read-only after initialization, so this writable copy is the source specification for that skill content.

## Workflow

1. Read `AGENTS.md` and `Docs/development/architecture.md` before changing architecture.
2. Search `config/api_registry.seed.json` and `config/api_registry.local.json` before adding a new API.
3. Add or update catalog metadata before implementing execution.
4. Implement execution only through `src/api_agent/adapters/<api_id>.py`.
5. Register adapters in `src/api_agent/adapters/__init__.py`.
6. Keep operation names in the catalog synchronized with adapter `OperationSpec` names.
7. Return `ResultEnvelope` from every adapter operation.
8. Add focused tests and run validation commands.

## Adapter Rules

- Use HTTPS APIs and structured JSON responses where possible.
- Keep request construction inside adapter methods.
- Do not expose arbitrary URL fetch as a default operation.
- Include API-specific rate-limit, attribution, key, or reliability concerns in `risk_notes`.
- Fill the catalog quality block on every new entry: `attribution`, `rate_limit_notes`, `freshness`, `commercial_use`, and one `example_params` set per allowlisted operation. `scripts/validate_apis.py` reports what is still missing.
- Cache raw payloads through `make_envelope(..., raw_payload=payload)` unless the payload is sensitive.

## Planning Rules

- Keep planner behavior deterministic and inspectable.
- Catalog text is the planner's ranking signal. Write `description` and `research_use_cases` to say what a source is *for*, never to enumerate the fields it returns: naming `country` and `population` among a geocoder's returned fields ranked it into "population by country". Planner scoring counts whole-word tokens, not substrings.
- Prefer no-auth validated sources first.
- Express research modes as profiles in `config/research_profiles.json`, not as new planner branches. A profile carries `max_sources`, `require_no_auth`, `prefer_statuses`, `avoid_statuses`, and `category_weights`.
- Category weights only re-rank entries that already scored as relevant. Do not use them to force an off-topic source into a plan.
- Treat keyed APIs as phase-4 work unless the user provides explicit setup instructions.
- Return a plan before execution when the user asks for research.
- For place-name weather execution, chain only through the allowlisted Nominatim `search_places` operation and Open-Meteo `forecast`; do not invent coordinates or call a generic geocoder.

## Validation Commands

Run from the repository root:

```powershell
python -m pip install -e ".[dev]"
pytest
python scripts\validate_apis.py
python scripts\smoke_test_adapters.py --dry-run
python -m api_agent.cli plan "population by country"
```
---

<p align="center">
  <a href="README.md">← Development docs</a> ·
  <a href="architecture.md">Architecture</a> ·
  <a href="../../README.md">Repository home</a>
</p>
