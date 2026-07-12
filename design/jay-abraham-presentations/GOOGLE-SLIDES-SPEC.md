# Google Slides Master Spec — Jay Abraham System

*Every value below rebuilds this design system natively in Google Slides (the format Jay's team actually edits). Font is Georgia — ships with Slides, PowerPoint, and every browser.*

---

## Slide setup

- Page size: Widescreen 16:9 (10 × 5.625 in / 720 × 405 pt)
- Theme font: Georgia throughout — no second typeface
- Background: paper `#FAF8F3` (light slides) · ink `#1A1814` (title, quote) · gold `#C8901C` (section dividers)

## Colors — three families, never more

| Token | Hex | Use |
|---|---|---|
| paper | `#FAF8F3` | default slide background |
| ink | `#1A1814` | all body text · band header fill · dark slides |
| gold | `#C8901C` | band underline · bullets · rules · divider background |
| gold-deep | `#8A6410` | kickers · gold text on paper (text-safe) |
| gold-soft | `#F3E9CE` | diagram fills · panels |
| muted | `#6B6355` | footer rail only — never body text |

- Contrast law: ink on paper or the full reverse. No mid-tone gray body text.
- On ink slides: text is paper `#FAF8F3`, accents gold `#C8901C`.
- On gold dividers: text is ink.

## Type scale — points, Georgia

| Role | Size | Weight | Notes |
|---|---|---|---|
| Title slide | 60pt | bold | title + thank-you bookends only |
| Section divider | 52pt | bold | on gold background |
| Content headline | 36–40pt | bold | written as a conclusion, never a topic |
| Single statement | 27pt | regular, bold pivots | the one-claim slide |
| Body / bullets | 24pt | regular | hard floor 18pt — below that it does not ship |
| Support / evidence | 20pt | regular | subtitles, evidence lines |
| Band header title | 22pt | bold, white on ink | identical wording across a section — set it in the master |
| Kicker / eyebrow | 13–14pt | bold, all caps, gold-deep | letter-spaced |
| Footer rail | 13pt | regular, muted | source left · brand + slide number right |

## Master layouts to create

- **Title (bookend)** — ink background · gold kicker · 60pt title · short gold rule · 20pt subtitle · footer rail
- **Section divider** — gold background · kicker · 52pt ink title · short ink rule
- **Header + bullets (workhorse)** — ink band across the top (band title 22pt white, small gold tag right, 3pt gold underline) · 36pt conclusion headline · up to 6 gold-dot bullets at 24pt · footer rail
- **Header + statement** — band · kicker · one 27pt statement with bold pivots
- **Big claim** — no band · kicker · 48–52pt claim, key phrase in gold-deep · gold rule · 20pt support
- **Big number** — kicker · 90pt gold-deep figure · 27pt label · source in footer
- **Quote** — ink background · one giant gold `“` top-left (~140pt Georgia) · 32pt italic quote · gold attribution
- **Exemplar grid** — band · claim headline · 4-column grid of brand names at ~23pt, alternating bold
- **Diagram (Parthenon)** — ink entablature bar labeled REVENUE · gold-soft pillars with 2px gold borders and **horizontal** labels · one dashed "Your next pillar"
- **Next action** — kicker "Your move" · 44pt directive · up to 3 bullets

## Print / handout rule

- Handout exports use light backgrounds everywhere: ink and gold slides get paper backgrounds, band becomes a gold-ruled light header. Duplicate the deck, apply the light layouts, export PDF.

## The gate before any deck ships

- One idea per slide · headers are conclusions · max 6 bullets · every figure sourced on-slide
- Select All → font panel: anything under 18pt fails
- Thumbnail test: shrink the deck — any text that disappears, fails
- One credibility figure set: $75B · 10,000+ companies · 1,000+ industries — never mixed with older figures
- Clients, never customers · bullets, never numbered lists · verified Jay canon only
