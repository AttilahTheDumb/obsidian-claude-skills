# Obsidian + Claude Code Skills

Ten Claude Code slash commands that turn your Obsidian vault into a persistent AI brain — with
a real memory pipeline (not just transcript replay), automatic relevance-scored context
loading, and structured note creation.

## What this does

### Memory pipeline
Five stages — Capture, Consolidate, Retrieve, Reconcile, Decay — backed by
`scripts/memory.py` and a `Memory/` store in your vault. See
[`docs/memory-engineering-plan.md`](docs/memory-engineering-plan.md) for the design and why
it's built this way rather than as "read the whole history every time."

- **`/resume`** — Loads memory *relevant to what you're doing*, not just the last N logs, plus recent session-log continuity. Claude knows what you were working on, what decisions you made, what's pending — without re-reading everything you've ever discussed.
- **`/remember`** — Pins a durable fact to memory right now, mid-session.
- **`/compress`** — Saves the session as a searchable log, then runs a capture pass that distills durable facts into memory (with a rejected-list shown, so over- and under-capture are both visible).
- **`/memory-gc`** — Retroactively consolidates the store — collapses duplicates, resolves obvious contradictions, flags ambiguous ones.
- **`/memory-conflicts`** — Reviews facts flagged as contradicting each other and resolves them with your input; nothing auto-resolves silently.
- **`/memory-health`** — Reports store health (decay status, drift, pending conflicts) and runs decay when it's due.

### Notes
- **`/preserve`** — Writes standing conventions/decisions into CLAUDE.md's pinned block (permanent, never auto-generated or auto-archived by the memory pipeline).
- **`/daily-note`** — Creates today's note with a priorities prompt.
- **`/meeting-note`** — Processes a transcript or rough notes into a structured meeting note with proper frontmatter.
- **`/weekly-review`** — Summarises the week from your daily notes and session logs.

## Requirements

- [Claude Code](https://claude.ai/code)
- [Obsidian](https://obsidian.md)
- Node.js 22 or newer for the pinned MCP server
- Python 3.9 or newer and Bash (macOS, Linux or WSL)

## Install

```bash
git clone https://github.com/AttilahTheDumb/obsidian-claude-skills
cd obsidian-claude-skills
chmod +x install.sh
./install.sh
```

Enter the absolute path to the intended vault. You may also pass it as the sole argument to install.sh. The installer creates missing commands and templates, initializes the memory store, and registers a pinned local filesystem MCP server scoped to that vault. Existing commands, memory files and MCP registrations are preserved. The new registration requires no API key. Run the command printed by the installer if Claude Code is installed later.

Then restart Claude Code and run `/daily-note` to try it.

If you already have a `CLAUDE.md` from before this pipeline existed, the installer leaves it
untouched and tells you how to run `memory.py migrate-claude-md` — a non-destructive,
one-time extraction of its bullet points into the memory store.

## Vault structure created

```
YourVault/
├── +Inbox/
├── Areas/
│   ├── Work/
│   │   ├── Projects/
│   │   ├── Meetings/
│   │   └── Session-Logs/      ← episodic record: raw, append-only, never decayed
│   ├── Personal/
│   └── Health/
├── Calendar/
│   ├── Daily/                 ← YYYY-MM-DD.md
│   ├── Weekly/
│   └── Monthly/
├── Memory/
│   ├── Facts/                 ← semantic store: distilled, deduplicated, decaying
│   ├── Archive/                   (decayed/superseded — never deleted, always recoverable)
│   ├── Conflicts/              ← ambiguous contradictions awaiting review
│   └── index.json             ← derived cache, rebuildable from Facts/ + Archive/ at any time
├── System/
│   ├── Templates/
│   ├── Dashboards/
│   └── Scripts/memory.py      ← the memory engine (stdlib-only Python)
└── CLAUDE.md                  ← pinned block (permanent) + generated memory view
```

## Upgrade and recovery

Back up the vault and your Claude command directory before upgrading. Rerun the installer after interruption. Compare any preserved files with the new templates in this checkout and merge your local changes. Run the documented migration on a copy first. Existing REST-based MCP registrations remain valid for their original clients. To switch, record the old registration privately, remove it from its original scope, then rerun setup. Restore your backup to roll back.

## Development

The memory engine's deterministic core (decay math, retrieval scoring, record I/O) has a
test suite — the parts of the pipeline that require semantic judgment (is this durable? do
these two facts contradict?) are deliberately left to Claude at runtime and aren't unit
tested, since that judgment lives in the slash commands under `commands/`, not in Python.

```bash
python3 -m unittest tests.test_memory -v
```

## The philosophy

Write once, surface everywhere. You add frontmatter once when you create a note (`type`, `date`, `project`). From that point, the note automatically appears in project queries, daily notes, and search results without any manual linking.

Full writeup: [Claude Code + Obsidian](https://www.reddit.com/r/ClaudeAI/comments/1j6wy7k/claude_code_obsidian_how_i_use_it_short_guide/) by the original author.

## Related

- [CPR Skills](https://github.com/EliaAlberti/cpr-compress-preserve-resume) — the original `/compress`, `/preserve`, `/resume` skills this builds on

For a newly created directory, open it as a vault in Obsidian before connecting the MCP client. The server checks for the Obsidian settings directory. Use `npx -y obsidian-mcp@2.0.1 doctor --vault "notes=/absolute/path/to/vault"` to diagnose a connection locally.
