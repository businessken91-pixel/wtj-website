---
name: context-engineering-prp
description: Context engineering workflow for feature development using PRPs (Product Requirements Prompts) — research the codebase and docs first, write a complete implementation blueprint with validation gates, then execute it. Use this skill whenever the user asks to build, add, implement, or scaffold a feature of any real size, asks for a spec/plan/blueprint before coding, mentions "PRP", "context engineering", "INITIAL.md", "one-pass implementation", or complains that AI-generated code keeps missing project conventions. Prefer this over jumping straight into code for anything bigger than a one-file change.
---

# Context Engineering: PRP Workflow

Adapted from `coleam00/context-engineering-intro`. The premise: most bad AI code comes from missing context, not weak models. So the work happens **before** the code — assemble everything the implementing agent needs, then implement in one validated pass.

## When to use which phase

- User describes a feature vaguely → **Phase 1** (write INITIAL.md)
- INITIAL.md or a clear feature brief exists → **Phase 2** (generate PRP)
- A PRP exists → **Phase 3** (execute it)
- New/empty project → run **Project Setup** first

## Project Setup (once per repo)

Create at the repo root:

- `CLAUDE.md` — project-wide rules the agent follows every conversation. Copy `assets/CLAUDE_rules_template.md` and edit. Cover: project awareness (which docs to read first), code structure (file size limits, module layout), testing requirements, style conventions, docs standards.
- `examples/` — the highest-leverage folder. Put real code in it that shows the patterns you want mirrored: module structure, test style, error handling, API/CLI patterns, integration examples. Then explain in a README what each example demonstrates and what to imitate.
- `PRPs/` — where generated blueprints live.
- `INITIAL.md` — the current feature request.

## Phase 1 — Write INITIAL.md

Copy `assets/INITIAL_template.md`. Four sections, and be explicit — vagueness here is where the whole thing fails:

- **FEATURE** — exact behaviour and scope. Not "build a scraper" but what it scrapes, how it handles rate limits, where results go.
- **EXAMPLES** — which files in `examples/` to follow, and which aspect of each.
- **DOCUMENTATION** — URLs to library docs, API references, MCP servers the agent will need.
- **OTHER CONSIDERATIONS** — auth, env vars, gotchas, performance limits, things AI assistants habitually get wrong in this codebase.

See `assets/INITIAL_EXAMPLE.md` for the level of detail expected. Interview the user until each section is concrete.

## Phase 2 — Generate the PRP

A PRP is a PRD written for an implementing agent. Research first, then write.

1. **Codebase analysis** — find similar features, note conventions, identify files to reference, check how tests are written here.
2. **External research** — library docs (capture *specific* URLs and section anchors), real implementation examples, known pitfalls and version quirks.
3. **Clarify with the user** — anything ambiguous about patterns to mirror or integration points.

Then fill `assets/prp_base.md`. The PRP must be self-contained: assume the implementing agent has the codebase and web search but none of your research. It must include:

- All context: doc URLs, real code snippets from this repo, gotchas, patterns to follow
- Implementation blueprint: pseudocode → ordered task list, with error handling strategy
- **Validation gates**: executable commands (lint, type-check, unit tests, integration) that the agent runs and must get to pass

Save to `PRPs/{feature-name}.md`. Before handing off, score it 1–10 on "would a one-pass implementation succeed from this alone?" — if under 8, the gaps are in context, so go get it.

## Phase 3 — Execute the PRP

1. **Load** — read the PRP fully; extend research if anything is still thin.
2. **Plan hard** — break into tracked todos before writing code. Identify existing patterns to follow.
3. **Implement** — all of it.
4. **Validate** — run every validation command. On failure, use the PRP's error patterns to fix, then re-run. Loop until green.
5. **Verify** — re-read the PRP and confirm every checklist item is actually done.

Never mark complete with failing tests. If a validation gate keeps failing, that's a context gap in the PRP — say so rather than papering over it.

## Bundled assets

- `assets/prp_base.md` — the PRP template
- `assets/INITIAL_template.md` — feature request skeleton
- `assets/INITIAL_EXAMPLE.md` — worked example
- `assets/CLAUDE_rules_template.md` — project rules starter
