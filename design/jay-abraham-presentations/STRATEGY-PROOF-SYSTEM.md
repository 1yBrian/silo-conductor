# The Strategy-Proof System — real cases, zero repeats, Jay-safe

*Built 2026-07-12 on top of the Jay Abraham Presentation Design System. This is the layer that turns the 97 strategies into slides that prove themselves — with real, documented SMB cases, a registry that makes duplicates impossible, and a grammar that keeps Jay's language untouchable.*

---

## The three laws

- **Jay's language is load-bearing — never rename, only re-frame.** Strategy names come verbatim from `data/strategies-97.json` (mirrored from `exponential_categories`, the canon table). The improvement lives in structure, proof, and typography — never in renaming a concept Jay has taught for decades.
- **Every case is real.** A case goes on a slide only from `data/case-registry.json` — named business, actual numbers, citable source, honest confidence rating (`verified` / `plausible`). No invented examples, ever. `candidate` cases need Brian/team verification before a client-facing deck ships them.
- **One case, one appearance.** The build fails if a case reappears in a deck after its story block ends. A case may run as one consecutive block of slides (the Icy Hot arc runs three); it may never come back later to prop up a different strategy. This is enforced by `validate_deck()` in `build.py` — not by anyone's memory.

## How it works

- `data/strategies-97.json` — the 97, verbatim, numbered by `book_order`. Slides declare `strategies: [25, 14]`; the build rejects any number outside the canon.
- `data/case-registry.json` — every case ever used or cleared for use. Statuses: `book-reserved` (the book/master decks own it — Icy Hot, the diamond companies, the Ch. 3 five, Kodak/Blockbuster), `active` (cleared for new decks), `candidate` (found, needs verification).
- Slides declare `cases: ["case-id"]`. The validator checks existence, blocks non-consecutive reuse, and rejects off-canon strategy numbers — every `python3 build.py` run, automatically.
- `python3 build.py coverage` — the honest gap report: which of the 97 have an active case, which ride book-reserved only, which have none yet. Silent truncation is how decks rot; this keeps the gap visible.

## Why reorganization stays easy (the thing Jay actually does)

- Every proof block is **self-contained**: the band carries the strategy name on every slide of the block, the footer carries the case source and the strategy number. Move the block anywhere — it still explains itself.
- **No numbered sequences anywhere.** Slide counters (`Slide N of NN`) resolve at build time, never hand-typed. Bullets, never numbers — beats stay modular for last-minute restructuring.
- Because the case travels in the slide's data (not in the deck's order), reordering can never silently create a duplicate — the validator re-checks on every build.

## The proof-block grammar (one strategy → 3 slides)

Built from the deck corpus review, the CES-3/Wyrdoz engagement patterns, and the presentation-science research (sources in the research appendix of the vault spec):

- **Slide 1 — the strategy, in Jay's words.** Band = strategy name (verbatim, with its №). One conclusion headline stating what the strategy *does*, plus Jay's signature line where one exists. Nothing else. This is the comfort anchor — the concept exactly as he has taught it for decades.
- **Slide 2 — the proof.** One real case from the registry: the business, the move in two lines, and the arithmetic set huge (the number IS the argument), source on the footer rail. A named single business beats aggregate statistics for belief and recall — and it cannot repeat anywhere else in the deck.
- **Slide 3 — the application.** Kicker "Your move." One first step that is *stupid easy to start* (completable before the next session, no purchase, no new hires) · one sustain line that makes it *silly not to sustain* (the compounding arithmetic of keeping it going) · one **geometric weave** line naming which other strategies this one multiplies ("№25 × №14: each new pillar compounds through your Golden Numbers").

Dividers between families, the quote close, and the next-action law come from the base system unchanged.

## What the engagement layer adds (from CES-3 · Wyrdoz · Class Engine)

- **Prediction before reveal** — the facilitation slide asks the room to commit to a number ("write down what ten first-time buyers are worth") *before* the proof slide shows the case arithmetic. The gap between their guess and the real number is the learning event.
- **Name the want → give the first step** — every application slide runs the Class Engine interaction shape: the outcome named better than the owner would name it, then the smallest move toward it.
- **Personalized callback** — closing slides reference the number the room wrote down at the start, not a generic recap.
- **Assessment as engagement** — a deck can end by sending the room into a diagnostic (the CES cold-prospect pattern: pick your situation → see your result) instead of a pitch.

## The evidence behind the grammar (research appendix)

- **Assertion headlines beat topic titles** — full-sentence assertion + visual evidence outperformed topic-and-bullets on comprehension, misconceptions, and week-later recall in controlled tests (Garner & Alley, Penn State). Every headline in this system is a conclusion.
- **The slide must not say what Jay is saying** — identical on-screen text + narration cuts retention (redundancy effect, d ≈ 0.87, Mayer/Kalyuga). Slides carry the assertion, the number, and 2–5 keywords; Jay carries the rest.
- **Prediction before reveal** — guessing before the answer improves learning of the revealed material (g = 0.54, 2023 meta-analysis). Hence the write-your-guess line on every strategy slide.
- **Story and statistics never share a slide** — adding aggregate stats to a named case measurably suppresses the response that drives action (Small, Loewenstein & Slovic 2007). The named case gets its own slide; industry data gets the next one.
- **Implementation intentions** — written "when X, I will Y" plans raised goal attainment d = 0.65 across 94 studies (Gollwitzer & Sheeran). The closing slide is an if–then stem, written and told to a neighbor (written goals ≈ +33% attainment; sharing groups highest — Matthews).
- **Stupid easy to start** — removing one step lifted response ~22% relative in the HMRC/BIT trials; the first move on every Your Move slide is sized under ten minutes and needs no purchase.
- **Silly not to sustain** — honest timelines (median ~66 days to automaticity, Lally 2010; "missing one day does not break the system"), visible progress (Amabile & Kramer), and the compounding arithmetic stated on-slide. No streaks, no badges, no countdown mechanics — banned by shape in the Wyrdoz engagement standard.
- **From CES-3 / Wyrdoz / Class Engine** — name the want → give the first step · the Generous Wrong (honor the guess, never wound it) · pick-your-situation → see-your-result · the walk-out standard (asset · aha · committed action · repeatable habit) · truth locked, recognition king: the subject of every slide is the owner and their business, never the presenter.

## Growing the registry

- New case → one entry in `data/case-registry.json` with source and confidence → `python3 build.py coverage` shows the gap it fills.
- The bar: would this case survive Jay's own scrutiny in front of a $10M-revenue owner? A weaker case waits; it does not ship.
- Candidates graduate to `active` only after a human verifies the numbers against the cited source.

---

*Companion docs: `README.md` (the base design system) · `GOOGLE-SLIDES-SPEC.md` · `DESIGN-SYNC.md`. Demo: `demo-strategy-proofs.html`. Vault record: `B1 — Abraham Group/Presentation OS/JAY-PRESENTATION-DESIGN-SYSTEM.md`.*
