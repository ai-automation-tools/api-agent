<!--
Single source of truth for agent instructions lives in AGENTS.md (shared with Codex).

The line below MUST stay as the bare `@` import form. Prose like "see AGENTS.md"
does NOT work: Claude Code would load only that sentence into context, not the
file's contents. `@` is real import syntax, so the file is expanded inline at
session start and re-injected after /compact. Relative paths resolve from this
file; imports nest up to four hops.

Claude-specific rules (ones that should not apply to Codex) go BELOW the import
line, not in AGENTS.md.

A symlink (`ln -s AGENTS.md CLAUDE.md`) is the documented alternative, but it
needs Administrator or Developer Mode on Windows, so the import is preferred here.

Verify with /context — CLAUDE.md should appear under "Memory files".
-->

@AGENTS.md

## Current domain intel

`Docs/intel/` holds facts about the outside world for this workspace's domain, refreshed
weekly: changes to registry APIs, candidate new APIs, and API spec/practice changes, each
dated and sourced. Check it before giving version, deprecation, pricing, or platform advice
about any API this repo touches.
