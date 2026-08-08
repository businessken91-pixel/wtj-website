# Claude Code skills pack

Three skills distilled from the repos in the carousel.

| Skill | From | Triggers on |
|---|---|---|
| `context-engineering-prp` | coleam00/context-engineering-intro | building a feature, specs, plans, "PRP", INITIAL.md |
| `agentic-backend` | microsoft/semantic-kernel + OpenMOSS/ABC-Bench | AI agents with tools, agent backends, production hardening |
| `vibecoding-toolbox` | roboco-io/awesome-vibecoding | "what tool should I use", MCP servers, AI dev workflows |

## Why this lives in `skills/` and not `.claude/skills/`

`.gitignore` deliberately keeps `.claude/` out of the repo — installed agent
tooling is reinstallable from a marketplace and doesn't belong in the history.
This pack has no upstream to reinstall from, so the repo holds the *source*
copy at `skills/` and nothing is installed in tree. `.claude/` stays ignored.

## Install

From the repo root:

```bash
./skills/install.sh              # all projects  -> ~/.claude/skills/
./skills/install.sh --project    # this repo only -> ./.claude/skills/ (gitignored)
```

Or just copy the three folders into `~/.claude/skills/` yourself. Run `/skills`
to confirm they're listed.

## Notes

- Skills are folders containing `SKILL.md` plus optional `assets/` and `references/`. Only the name + description stay loaded; the body loads when the skill triggers, and the bundled files load only when needed.
- If a skill isn't firing, the description is the lever — make it pushier about when to use it.
- `contextengineering/template` from slide 02 does not exist on GitHub; nothing from it is in here.
