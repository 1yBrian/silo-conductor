# Jay Abraham Presentation Design System — Design Mode Template

*Silo/COOK deliverable · built 2026-07-12 · lives in `silo-conductor/design/jay-abraham-presentations/`*

The one visual system for every Silo deck that goes in front of Jay Abraham, the Abraham Group, or a high-net-worth room. It replaces the four competing template eras found in the real decks (Arial/blue Google-Slides defaults, gold/black band theme, legacy yellow Parthenon diagrams, blue-prose walls) with a single black · gold · paper system in Georgia — and it ships with both an **engaging display mode** and an **easy-to-print mode** built into every file.

---

## What it does

- Provides sixteen slide archetypes covering everything Jay's real decks actually do — title bookends, gold section dividers, the header + bullets workhorse, definition pivots, claim → evidence → implication, big numbers, exemplar grids, the ethical-advantage quote close, the redrawn Power Parthenon, facilitation slides, and the next-action close.
- Provides three foundations cards — color, type scale, and the readability law — so any session (or claude.ai/design) can apply the system without re-deriving it.
- Every file carries two modes. **Display:** cream slide floating on a dark stage, black/gold surfaces where darkness is earned. **Print:** `Cmd+P` converts every dark surface to light paper with gold rules (Brian's 2026-07-01 flag, now structural), one slide per letter-landscape page.

## Scope

- Jay Abraham / Abraham Group presentations and any Silo deck for a HNW audience.
- Sample copy is verified Abraham canon — abraham.com 2025–26 register, the $75B / 10,000+ companies / 1,000+ industries figure set, the BM2/UNSTOP corpus language. Never mix in stale figures ($9B, $21.7B, $50B).
- Not for CTCSP-branded surfaces — CTCSP has its own cream/gold token set in `crackingthecodetosuccessprofits-com`.

## Reuse

- **Start any deck:** copy `deck-starter.html`, delete the slides you don't need, duplicate the ones you do, replace the copy. Arrow keys present it; the Print button hands out.
- **Design mode:** push `preview/` to a claude.ai/design project with /design-sync (see `DESIGN-SYNC.md`) — every card lands in the Design System pane, grouped and named.
- **Google Slides:** rebuild the master with `GOOGLE-SLIDES-SPEC.md` — every size is given in points, every color in hex, the font is Georgia (native to Slides).

## Copy rules (the voice floor)

- Clients, never customers. Bullets, never numbered lists. Headers are conclusions, not topics.
- One emphasis channel — bold ink. ALL CAPS only on one to three load-bearing pivot words per slide.
- Every figure sourced on the slide, in the footer rail.
- Jay terminology exactly: Strategy of Preeminence · Three Ways to Grow · Power Parthenon · Partnering · 9 Drivers.

## Specs

- Slide geometry: 16:9, 1280×720 CSS px on screen, 10in × 5.625in in print, 720×405pt in Google Slides.
- Root scale: 1em = 32px screen = 18pt print. Body 24pt · claims 27pt+ · headlines 36–40pt · dividers 52–54pt · titles 60–63pt · chrome floor 13pt.
- Colors: paper `#FAF8F3` · ink `#1A1814` · gold `#C8901C` · gold-deep `#8A6410` (text-safe) · gold-soft `#F3E9CE` · muted `#6B6355` (footers only).
- The full readability gate lives in `preview/00-rules.html` and mirrors COOK.md's Presentation Specialist spec, tightened to: **readable by an 86-year-old from eight feet away.**

## Tools

- `build.py` — the engine. All slides, foundations, tokens, and the deck shell are defined here. Run `python3 build.py` to regenerate everything.
- Render verification: headless Chromium (Playwright) screenshots in screen + print media, with a computed font-size floor audit and overflow check. Every card passed before first commit.

## How to kaizen

- Fix the engine, not the instance — edit `build.py`, rerun, never hand-edit `preview/` output.
- A new slide archetype = a new entry in `SLIDES` — it inherits tokens, chassis, footer rail, and print conversion for free.
- When Brian names a flaw, it becomes a rule in the chassis CSS or the readability card in the same session — the ratchet only rises.
- The system is the Floor. Every real deck still gets its Spark pass — imagery, one unexpected move, copy sharpened for the room.

---

*Provenance: distilled 2026-07-12 from COOK.md Presentation Specialist spec · meliorism2 design canon (Quality Rubric, typography standard, earned darkness, PDF test) · the Jay deck corpus (BM2 style brief, UNSTOP visual read) · abraham.com 2025–26 rebrand voice. Research record in the vault: `B1 — Abraham Group/Presentation OS/JAY-PRESENTATION-DESIGN-SYSTEM.md`.*
