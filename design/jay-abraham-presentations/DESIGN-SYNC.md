# Pushing this system to claude.ai/design — /design-sync

*How any Cowork or Claude Code session gets these cards into a Claude Design project so decks can be built in design mode.*

---

## The short version

- Open a session with this repo available (or pull it fresh: `github.com/1yBrian/silo-conductor`).
- Run `/design-sync` and point it at `design/jay-abraham-presentations/preview/`.
- Target project: **Jay Abraham Presentations** (create it as a design-system project if it doesn't exist yet).
- Every file in `preview/` is already design-sync-ready — the first line of each carries the `@dsCard` marker with its group, name, and subtitle, so the Design System pane indexes them automatically.

## What lands where

- **Foundations** — color families · type scale · the readability law
- **Core Slides** — title bookend · gold divider · header + bullets workhorse · header + statement · big claim · "what that means" pivot · claim → evidence → implication
- **Proof Slides** — big number · exemplar grid · quote close · case study
- **Diagram Slides** — Power Parthenon (redrawn) · show of hands · photo pair
- **Close Slides** — next action · thank-you bookend
- **Deck Starter** — `deck-starter.html` (sync it too) — the copyable full-deck shell with keyboard navigation and print mode

## Rules for the sync

- Sync incrementally — one component at a time, never a wholesale replace of someone else's project files.
- After edits, always regenerate first: `python3 design/jay-abraham-presentations/build.py`. Never hand-edit `preview/` output.
- The files are fully self-contained (inline CSS, no external fetches, placeholder frames instead of hotlinked images) — they render under a strict CSP.

## Building a new deck in design mode

- Start from the Deck Starter card, or compose slides from the pane.
- Keep the gate: one idea per slide · headers are conclusions · body ≥18pt equivalent · every figure sourced · clients never customers · bullets never numbers.
- Dark slides are earned — title, divider, quote. Everything else stays on paper.
- Print handouts come free: `Cmd+P` on any file converts dark surfaces to light paper automatically.
