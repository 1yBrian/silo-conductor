#!/usr/bin/env python3
"""
JAY ABRAHAM PRESENTATION DESIGN SYSTEM — build engine.

Single source of truth for the Silo/Jay Abraham slide template system.
Generates:
  preview/*.html      — one self-contained card per component, first line carries
                        the @dsCard marker so /design-sync + claude.ai/design can
                        index them into a Design System pane.
  deck-starter.html   — a full copyable deck shell (display mode + print mode)
                        with keyboard navigation and one instance of every slide.

Edit THIS file, then run `python3 build.py`. Never hand-edit preview/ output —
fix the engine, not the instance.

Readability law (non-negotiable, from COOK.md Presentation Specialist spec,
tightened to Brian's ask — readable by an 86-year-old from 8 feet away):
  - body >= 24pt equivalent (hard floor 18pt), key claims >= 28pt, titles 48-72pt
  - dark ink on light paper, or full reverse — no mid-tones for meaning-bearing text
  - one idea per slide · headers are conclusions · max 6 bullets · one emphasis channel
  - three color families max: ink, gold, paper
  - print mode converts every dark surface to light paper (Brian, 2026-07-01)
"""

import json
import os
import re
import sys

OUT = os.path.dirname(os.path.abspath(__file__))
PREVIEW = os.path.join(OUT, "preview")
DATA = os.path.join(OUT, "data")


# ---------------------------------------------------------------------------
# CANON + CASE REGISTRY — the no-duplicates law.
# Every real business case lives once in data/case-registry.json; every slide
# that uses one declares it in its "cases" list. A deck build FAILS if the
# same case appears twice in one deck. Strategy numbers resolve against the
# verbatim 97 canon in data/strategies-97.json — never rename, only re-frame.
# ---------------------------------------------------------------------------

def load_canon():
    strategies = {s["no"]: s for s in json.load(
        open(os.path.join(DATA, "strategies-97.json")))["strategies"]}
    registry = {c["id"]: c for c in json.load(
        open(os.path.join(DATA, "case-registry.json")))["cases"]}
    return strategies, registry


def validate_deck(deck_name, slides, strategies, registry):
    """Fail the build on duplicate cases, unknown cases, or off-canon strategy numbers."""
    seen = {}
    for i, s in enumerate(slides, start=1):
        for cid in s.get("cases", []):
            if cid not in registry:
                raise SystemExit(
                    f"BUILD FAIL [{deck_name}] slide {i}: case '{cid}' not in case-registry.json — "
                    f"register it (real, numbered, sourced) before it goes on a slide.")
            if cid in seen and seen[cid] != i - 1:
                raise SystemExit(
                    f"BUILD FAIL [{deck_name}] slide {i}: case '{cid}' already appeared on slide "
                    f"{seen[cid]} — a case may run as ONE consecutive story block, never "
                    f"reappear later in the deck. Pick a different case from the registry.")
            seen[cid] = i
        for no in s.get("strategies", []):
            if no not in strategies:
                raise SystemExit(
                    f"BUILD FAIL [{deck_name}] slide {i}: strategy #{no} is not in the 97 canon "
                    f"(data/strategies-97.json). Verify the name against exponential_categories.")
    return seen


def coverage_report(strategies, registry):
    covered = {}
    for c in registry.values():
        for no in c.get("strategies", []):
            covered.setdefault(no, []).append((c["id"], c["status"]))
    lines = ["CASE COVERAGE — the 97 strategies", ""]
    have_active = have_reserved_only = missing = 0
    for no in sorted(strategies):
        s = strategies[no]
        cases = covered.get(no, [])
        active = [cid for cid, st in cases if st == "active"]
        if active:
            have_active += 1
            lines.append(f"  #{no:>2} {s['name']}: {', '.join(active)}")
        elif cases:
            have_reserved_only += 1
            lines.append(f"  #{no:>2} {s['name']}: (book-reserved/candidate only: "
                         f"{', '.join(cid for cid, _ in cases)})")
        else:
            missing += 1
            lines.append(f"  #{no:>2} {s['name']}: — NO CASE YET")
    lines.append("")
    lines.append(f"  active-covered: {have_active} · reserved/candidate-only: "
                 f"{have_reserved_only} · uncovered: {missing} of {len(strategies)}")
    return "\n".join(lines)

# ---------------------------------------------------------------------------
# TOKENS — the three families: paper, ink, gold. Georgia everywhere.
# Screen slide = 1280x720 CSS px, root font 32px (= 18pt at print scale).
# Print slide = 10in x 5.625in, root font 18pt. All sizes in em off the root.
# 1em root = 32px screen = 18pt print/Google Slides.
# ---------------------------------------------------------------------------

TOKENS_CSS = """
:root {
  --paper: #FAF8F3;       /* warm paper — the default ground */
  --white: #FFFFFF;
  --ink: #1A1814;         /* near-black warm ink — Abraham band black */
  --ink-soft: #3D3830;    /* secondary ink for support copy */
  --muted: #6B6355;       /* footers + chrome only, never body */
  --gold: #C8901C;        /* Abraham Group amber — bands, dividers, bullets */
  --gold-deep: #8A6410;   /* text-safe gold — kickers, small accents */
  --gold-soft: #F3E9CE;   /* gold tint — panels, table stripes */
  --rule: #DCD3BE;        /* hairline rules on paper */
  --stage: #211E18;       /* display-mode backdrop behind the slide */
}
"""

# Shared slide chassis. Every size is em-relative to .slide so the same
# markup renders on screen (responsive) and in print (fixed inches).
SLIDE_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  background: var(--stage);
  font-family: Georgia, 'Times New Roman', serif;
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 2vmin;
}
.slide {
  position: relative;
  width: min(96vw, 1280px);
  aspect-ratio: 16 / 9;
  font-size: min(2.5vw, 32px);   /* 32px root at full width = 18pt print scale */
  background: var(--paper);
  color: var(--ink);
  padding: 4.2% 5.5%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 14px 48px rgba(0, 0, 0, 0.45);
}

/* --- persistent section band (the orbit anchor) ------------------------- */
.slide--band { padding-top: 9.5%; }
.band {
  position: absolute;
  top: 0; left: 0; right: 0;
  background: var(--ink);
  color: var(--white);
  border-bottom: 0.22em solid var(--gold);
  padding: 0.55em 5.5% 0.5em;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 1em;
}
.band .band-title {
  font-size: 0.8em;                 /* ~22pt — matches Jay's band headers */
  font-weight: bold;
  letter-spacing: 0.04em;
}
.band .band-tag {
  font-size: 0.72em;                /* 13pt chrome floor — nothing smaller, ever */
  color: var(--gold);
  letter-spacing: 0.14em;
  text-transform: uppercase;
  white-space: nowrap;
}

/* --- type roles ---------------------------------------------------------- */
.kicker {
  font-size: 0.75em;                /* 24px / 13.5pt — floor-safe */
  font-weight: bold;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--gold-deep);
  margin-bottom: 0.6em;
}
.headline {
  font-size: 2.25em;                /* 72px / ~40pt — the conclusion, not the topic */
  line-height: 1.08;
  letter-spacing: -0.01em;
  font-weight: bold;
  margin: 0 0 0.35em;
  max-width: 15em;
}
.slide--band .headline {
  font-size: 2em;                   /* 64px / 36pt — leaves room for the band + bullets */
  max-width: 17em;
}
.headline .gold { color: var(--gold-deep); }
.display {
  font-size: 3em;                   /* 96px / 54pt — divider scale */
  line-height: 1.04;
  letter-spacing: -0.012em;
  font-weight: bold;
}
.titan {
  font-size: 3.5em;                 /* 112px / ~63pt — title-slide scale */
  line-height: 1.02;
  letter-spacing: -0.015em;
  font-weight: bold;
}
.sub {
  font-size: 1.125em;               /* 36px / ~20pt */
  line-height: 1.45;
  color: var(--ink-soft);
  max-width: 26em;
}
.body-xl {
  font-size: 1.5em;                 /* 48px / 27pt — single-statement scale */
  line-height: 1.4;
  max-width: 18em;
}
.bullets { list-style: none; margin-top: 0.2em; }
.bullets li {
  font-size: 1.375em;               /* 44px / ~24.75pt — bullet body */
  line-height: 1.35;
  margin: 0.34em 0;
  padding-left: 1.05em;
  position: relative;
  max-width: 22em;
}
.bullets li::before {
  content: '';
  position: absolute;
  left: 0; top: 0.46em;
  width: 0.38em; height: 0.38em;
  border-radius: 50%;
  background: var(--gold);
}
.bullets b { font-weight: bold; }
.bullets--wide li { max-width: none; }
.caps { text-transform: uppercase; letter-spacing: 0.02em; }

/* --- footer rail (every content slide carries it) ------------------------ */
.foot {
  margin-top: auto;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 2em;
  font-size: 0.72em;                /* 23px / 13pt — chrome floor */
  color: var(--muted);
  border-top: 1px solid var(--rule);
  padding-top: 0.55em;
}
.foot .src { font-style: italic; }
.presenter-note {
  font-size: 0.8em;
  font-style: italic;
  color: var(--muted);
  border-top: 1px dashed var(--rule);
  padding-top: 0.5em;
  margin-top: 0.7em;
  max-width: 30em;
}

/* --- dark + gold surfaces (earned darkness: title, divider, quote) ------- */
.slide--ink { background: var(--ink); color: var(--paper); }
.slide--ink .sub { color: var(--gold-soft); }
.slide--ink .foot { color: var(--gold-soft); border-top-color: #3A362E; opacity: 0.85; }
.slide--ink .kicker { color: var(--gold); }
.slide--gold { background: var(--gold); color: var(--ink); }
.slide--gold .kicker { color: var(--ink); opacity: 0.82; }
.slide--gold .foot { color: var(--ink); border-top-color: rgba(26, 24, 20, 0.5); opacity: 0.9; }
.gold-rule {
  width: 3.4em; height: 0.22em;
  background: var(--gold);
  margin: 0.8em 0 1em;
}
.slide--gold .gold-rule { background: var(--ink); }

/* --- print mode: every surface converts to light paper ------------------- */
@page { size: letter landscape; margin: 0.45in; }
@media print {
  body { background: #fff; display: block; padding: 0; }
  .slide {
    width: 10in;
    height: 5.625in;
    aspect-ratio: auto;
    font-size: 18pt;
    box-shadow: none;
    border-radius: 0;
    break-after: page;
    page-break-after: always;
    margin: 0 auto;
    border: none;          /* no frame on paper — Brian, 2026-07-12 */
  }
  .slide--ink, .slide--gold { background: var(--paper); color: var(--ink); }
  .slide--ink .sub, .slide--gold .sub { color: var(--ink-soft); }
  .slide--ink .foot, .slide--gold .foot { color: var(--muted); border-top-color: var(--rule); opacity: 1; }
  .slide--ink .kicker, .slide--gold .kicker { color: var(--gold-deep); opacity: 1; }
  .slide--gold .gold-rule, .gold-rule { background: var(--gold); }
  .band { background: transparent; color: var(--ink); border-bottom: 3pt solid var(--gold); }
  .band .band-tag { color: var(--gold-deep); }
  .roof { background: transparent !important; color: var(--ink) !important; border: 2pt solid var(--ink); }
  .presenter-note { display: none; }
  .no-print { display: none !important; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
"""

# ---------------------------------------------------------------------------
# Slide definitions. Each: id · group · name · subtitle · slide_class · body.
# Sample copy is verified Abraham canon only (abraham.com 2025-26 register,
# BM2/UNSTOP corpus). Clients, never customers. Bullets, never numbers.
# ---------------------------------------------------------------------------

FOOT = ('<div class="foot"><span>{left}</span>'
        '<span>The Abraham Group &middot; Slide {n} of {total}</span></div>')


def foot(left, n="N", total="NN"):
    return FOOT.format(left=left, n=n, total=total)


SLIDES = [
    # ------------------------------------------------------------- core ----
    dict(
        id="01-title",
        group="Core Slides",
        name="Title (bookend)",
        subtitle="Opens and closes the deck — stakes stated, black + gold brand ground",
        slide_class="slide--ink",
        body="""
    <p class="kicker">The Abraham Group &middot; Private Briefing</p>
    <h1 class="titan">Three Ways to Grow<br>Any Business</h1>
    <div class="gold-rule"></div>
    <p class="sub">Advanced lessons in exponential thinking &mdash; the strategic lens
    behind $75B in revenue breakthroughs across 10,000+&nbsp;companies.</p>
    <div class="foot"><span>Jay Abraham &mdash; The $75 Billion Advisor of Advisors</span>
    <span>abraham.com</span></div>
""",
    ),
    dict(
        id="01b-title-light",
        group="Core Slides",
        name="Title (light / print-first)",
        subtitle="The Three Ways title flipped to paper — same look, print-native, no dark ink field",
        slide_class="",
        body="""
    <p class="kicker">The Abraham Group &middot; Private Briefing</p>
    <h1 class="titan">Three Ways to Grow<br>Any Business</h1>
    <div class="gold-rule"></div>
    <p class="sub">Advanced lessons in exponential thinking &mdash; the strategic lens
    behind $75B in revenue breakthroughs across 10,000+&nbsp;companies.</p>
    <div class="foot"><span>Jay Abraham &mdash; The $75 Billion Advisor of Advisors</span>
    <span>abraham.com</span></div>
""",
    ),
    dict(
        id="02-section-divider",
        group="Core Slides",
        name="Section divider (gold)",
        subtitle="A gold title slide defines a section — repeat before each new movement",
        slide_class="slide--gold",
        body="""
    <p class="kicker">Section Three</p>
    <h1 class="display">The Power Parthenon<br>of Geometric Growth</h1>
    <div class="gold-rule"></div>
    <p class="sub" style="color:inherit; opacity:.85; font-weight:bold;">From one
    pillar of revenue to many &mdash; each one its own profit center.</p>
    <div class="foot"><span>Power Parthenon</span><span>The Abraham Group</span></div>
""",
    ),
    dict(
        id="03-header-bullets",
        group="Core Slides",
        name="Header + bullets (the workhorse)",
        subtitle="Persistent section band + conclusion headline + max 6 gold-dot bullets",
        slide_class="slide--band",
        body="""
    <div class="band"><span class="band-title">The Strategy of Preeminence</span>
    <span class="band-tag">Advanced Strategy</span></div>
    <h1 class="headline">Your clients trust you to act in their
    best&nbsp;interest.</h1>
    <ul class="bullets">
      <li><b>Fall in love with your clients</b> &mdash; not your product.</li>
      <li>A client is a person <b>under your protection.</b></li>
      <li>Say what they <b>need</b> to hear &mdash; not what they want.</li>
      <li>The advisor compounds. The vendor erodes.</li>
    </ul>
""" + foot(""),
    ),
    dict(
        id="04-header-statement",
        group="Core Slides",
        name="Header + single statement",
        subtitle="Band header + one claim at 27pt — for the beat that needs air",
        slide_class="slide--band",
        body="""
    <div class="band"><span class="band-title">The Strategy of Preeminence</span>
    <span class="band-tag">Advanced Strategy</span></div>
    <p class="kicker">The position, chosen</p>
    <p class="body-xl">You are seen as the <b>only viable choice</b> &mdash; the most
    trusted advisor &mdash; <b class="caps">for life</b> &mdash; in whatever category
    and price point you&nbsp;serve.</p>
""" + foot(""),
    ),
    dict(
        id="05-big-claim",
        group="Core Slides",
        name="Big claim",
        subtitle="One Ogilvy-scale claim owns the slide — no band, no bullets",
        slide_class="",
        body="""
    <p class="kicker">The premise</p>
    <h1 class="display" style="max-width:12em;">There are only
    <span style="color:var(--gold-deep);">three ways</span> to grow any business.<br>
    Any&nbsp;business.</h1>
    <div class="gold-rule"></div>
    <p class="sub">Do any one and you grow linearly. Combine them and you grow
    exponentially.</p>
""" + foot("Three Ways to Grow", "2", "18"),
    ),
    dict(
        id="06-what-that-means",
        group="Core Slides",
        name="&ldquo;What that means&rdquo; pivot",
        subtitle="Jay's definition-pivot device — converts the claim into operator language",
        slide_class="slide--band",
        body="""
    <div class="band"><span class="band-title">The Strategy of Preeminence</span>
    <span class="band-tag">Advanced Strategy</span></div>
    <p class="kicker">What that means</p>
    <p class="body-xl">Not just you and your team knowing you're the best &mdash;
    but your <b>market and clients</b> knowing it so compellingly that
    <b>there's no&nbsp;contest.</b></p>
""" + foot(""),
    ),
    dict(
        id="07-claim-evidence-implication",
        group="Core Slides",
        name="Claim &rarr; evidence &rarr; implication",
        subtitle="The COOK slide structure made literal — three stacked registers",
        slide_class="slide--band",
        body="""
    <div class="band"><span class="band-title">The Strategy of Preeminence</span>
    <span class="band-tag">Advanced Strategy</span></div>
    <div style="display:flex; flex-direction:column; gap:0.55em; margin-top:0.2em;">
      <div>
        <p class="kicker" style="margin-bottom:0.15em;">The claim</p>
        <p style="font-size:1.5em; font-weight:bold; line-height:1.25;">Preeminence outsells the market.</p>
      </div>
      <div>
        <p class="kicker" style="margin-bottom:0.15em;">The evidence</p>
        <p style="font-size:1.125em; line-height:1.4; color:var(--ink-soft); max-width:26em;">One
        practitioner outsold their closest competition by <b>40%</b> with margins
        <b>35% higher</b> &mdash; in the same market, at the same prices.</p>
      </div>
      <div>
        <p class="kicker" style="margin-bottom:0.15em;">The implication</p>
        <p style="font-size:1.125em; line-height:1.4; max-width:26em;">The most profitable position
        in your market has <b>nothing to do with price.</b></p>
      </div>
    </div>
""" + foot("Source: abraham.com &mdash; Strategy of Preeminence", "7", "18"),
    ),
    # ------------------------------------------------------------ proof ----
    dict(
        id="08-big-number",
        group="Proof Slides",
        name="Big number",
        subtitle="The figure IS the argument — 90pt, labeled, sourced on-slide",
        slide_class="",
        body="""
    <p class="kicker">The record</p>
    <p style="font-size:5em; font-weight:bold; line-height:1; letter-spacing:-0.02em;
    color:var(--gold-deep);">$75B</p>
    <p class="body-xl" style="margin-top:0.25em;"><b>Documented revenue breakthroughs</b>
    across 10,000+ companies in 1,000+ industries &mdash; over four decades.</p>
""" + foot('<span class="src">Source: abraham.com</span>', "3", "18"),
    ),
    dict(
        id="09-exemplar-grid",
        group="Proof Slides",
        name="Exemplar grid",
        subtitle="Jay's stacked-brands proof wall — one claim over a clean name grid",
        slide_class="slide--band",
        body="""
    <div class="band"><span class="band-title">The Strategy of Preeminence</span>
    <span class="band-tag">Advanced Strategy</span></div>
    <h1 class="headline" style="font-size:1.75em;">Preeminence is being seen as
    the <span class="caps">only</span> viable&nbsp;choice.</h1>
    <div style="display:grid; grid-template-columns:repeat(4,auto); justify-content:space-between;
    gap:0.4em 1em; font-size:0.95em; line-height:1.4; margin:0.35em 0 0.55em; font-weight:bold;">
      <span>Apple</span><span>Amazon</span><span>The Ritz-Carlton</span><span>Netflix</span>
      <span>FedEx</span><span>Disney</span><span>Costco</span><span>American Express</span>
      <span>Toyota</span><span>Nordstrom</span><span>Marriott</span><span>JetBlue</span>
      <span>Salesforce</span><span>Microsoft</span><span>Four Seasons</span><span>Patagonia</span>
    </div>
    <p class="sub" style="font-weight:bold;">The preeminent leaders in <span class="caps">their</span> fields.</p>
""" + foot(""),
    ),
    dict(
        id="10-quote",
        group="Proof Slides",
        name="Quote (the signature close)",
        subtitle="Giant gold marks + the ethical-advantage quote — Jay's best slide, systematized",
        slide_class="slide--ink",
        body="""
    <div aria-hidden="true" style="position:absolute; top:-0.1em; left:3%; font-size:8em;
    line-height:1; color:var(--gold); opacity:0.92; font-family:Georgia,serif;">&ldquo;</div>
    <blockquote style="font-size:1.35em; line-height:1.42; font-style:italic;
    margin:1.05em 0 0.3em 1.15em; max-width:20em; z-index:1;">Your goal in business is &mdash;
    &amp; always should be &mdash; to gain absolute ethical advantage by making a bigger
    difference &mdash; by adding more value, by caring far more about the people you
    serve &mdash; your clients, team, and vendors.</blockquote>
    <p style="font-size:1em; color:var(--gold); font-weight:bold; margin:0.4em 0 0 1.6em;">&mdash; Jay Abraham</p>
    <div class="foot" style="z-index:1;"><span class="src">Source: Unstoppable Business Growth
    Playbook &mdash; TRBMII Sept 2024, closing slide</span><span>The Abraham Group</span></div>
""",
    ),
    dict(
        id="11-case-study",
        group="Proof Slides",
        name="Case study (labeled list)",
        subtitle="Name — label: consequence. Two cases per slide maximum, never seven in a row",
        slide_class="slide--band",
        cases=["kodak-failure", "blockbuster-failure"],
        strategies=[39, 84],
        body="""
    <div class="band"><span class="band-title">The Cost of Standing Still</span>
    <span class="band-tag">Evidence</span></div>
    <h1 class="headline" style="font-size:1.75em;">Companies that failed to grow
    paid with the company&nbsp;itself.</h1>
    <div style="display:flex; flex-direction:column; gap:0.7em; margin-top:0.3em;">
      <p style="font-size:1.25em; line-height:1.45; max-width:24em;"><b>Eastman Kodak</b>
      &mdash; <span style="color:var(--gold-deep); font-weight:bold;">Failure:</span>
      reluctance to move from film to digital &mdash; a market it invented.</p>
      <p style="font-size:1.25em; line-height:1.45; max-width:24em;"><b>Blockbuster</b>
      &mdash; <span style="color:var(--gold-deep); font-weight:bold;">Failure:</span>
      dismissed the subscription model while its clients walked to it.</p>
    </div>
""" + foot('<span class="src">Sources: Kodak Ch.&thinsp;11 filing, 2012 &middot; Blockbuster Ch.&thinsp;11 filing, 2010</span>'),
    ),
    # ---------------------------------------------------- diagrams + room ----
    dict(
        id="12-parthenon",
        group="Diagram Slides",
        name="Power Parthenon (redrawn)",
        subtitle="The iconic diagram in brand gold/ink — horizontal labels, progressive build",
        slide_class="",
        body="""
    <p class="kicker">The Power Parthenon</p>
    <h1 class="headline" style="font-size:1.6em;">One pillar is a diving board.
    Many pillars hold a roof.</h1>
    <div style="display:flex; flex-direction:column; max-width:88%;
    margin:0.55em auto 0; width:100%;">
      <div class="roof" style="background:var(--ink); color:var(--paper); text-align:center;
      font-weight:bold; font-size:0.95em; padding:0.45em 0; letter-spacing:0.06em;">REVENUE</div>
      <div style="display:flex; gap:0.55em; justify-content:center; margin-top:0.28em;">
        <div style="flex:1; background:var(--gold-soft); border:2px solid var(--gold);
        border-top:0.28em solid var(--gold); min-height:4.6em; display:grid; place-items:center;
        text-align:center; font-weight:bold; font-size:0.78em; line-height:1.25;
        padding:0.4em 0.3em;">Direct<br>Sales</div>
        <div style="flex:1; background:var(--gold-soft); border:2px solid var(--gold);
        border-top:0.28em solid var(--gold); min-height:4.6em; display:grid; place-items:center;
        text-align:center; font-weight:bold; font-size:0.78em; line-height:1.25;
        padding:0.4em 0.3em;">Referral<br>Systems</div>
        <div style="flex:1; background:var(--gold-soft); border:2px solid var(--gold);
        border-top:0.28em solid var(--gold); min-height:4.6em; display:grid; place-items:center;
        text-align:center; font-weight:bold; font-size:0.78em; line-height:1.25;
        padding:0.4em 0.3em;">Partnering</div>
        <div style="flex:1; background:var(--gold-soft); border:2px solid var(--gold);
        border-top:0.28em solid var(--gold); min-height:4.6em; display:grid; place-items:center;
        text-align:center; font-weight:bold; font-size:0.78em; line-height:1.25;
        padding:0.4em 0.3em;">Endorsed<br>Mailings</div>
        <div style="flex:1; background:var(--gold-soft); border:2px solid var(--gold);
        border-top:0.28em solid var(--gold); min-height:4.6em; display:grid; place-items:center;
        text-align:center; font-weight:bold; font-size:0.78em; line-height:1.25;
        padding:0.4em 0.3em;">Digital<br>Channels</div>
        <div style="flex:1; background:var(--gold-soft); border:2px dashed var(--gold-deep);
        min-height:4.6em; display:grid; place-items:center; text-align:center;
        font-weight:bold; font-size:0.78em; line-height:1.25; padding:0.4em 0.3em;
        color:var(--gold-deep);">Your next<br>pillar</div>
      </div>
    </div>
    <p class="sub" style="text-align:center; margin:0.7em auto 0; font-weight:bold;">All it
    takes is <span class="caps">one big idea</span>. Which one will you pick?</p>
""" + foot("Power Parthenon &mdash; build one pillar per build-slide, in sequence"),
    ),
    dict(
        id="13-show-of-hands",
        group="Diagram Slides",
        name="Show of hands (facilitation)",
        subtitle="Audience-interaction layout — questions plus a stage direction for Jay",
        slide_class="slide--band",
        body="""
    <div class="band"><span class="band-title">Power Parthenon</span>
    <span class="band-tag">Working Session</span></div>
    <p class="kicker">Show of hands</p>
    <ul class="bullets">
      <li>How many of you grow mostly by <b>word-of-mouth referrals?</b></li>
      <li>How many have <b>one</b> primary source of new clients?</li>
      <li>What would a <b>second pillar</b> be worth to you this&nbsp;year?</li>
    </ul>
    <p class="presenter-note">Presenter note &mdash; pause here. Jay comments, then:
    &ldquo;Yell out more!&rdquo; This line is hidden on printed handouts.</p>
""" + foot(""),
    ),
    dict(
        id="14-photo-pair",
        group="Diagram Slides",
        name="Photo pair (before / after)",
        subtitle="Wordless metaphor slide — two composed images, sourced, never text-over-image",
        slide_class="",
        body="""
    <h1 class="headline" style="font-size:1.75em;">The same business,
    rebuilt on many&nbsp;pillars.</h1>
    <div style="flex:1; display:grid; grid-template-columns:1fr 1fr; grid-template-rows:1fr auto;
    gap:0.35em 0.8em; margin-top:0.3em; min-height:0;">
      <div style="background:repeating-linear-gradient(45deg, var(--gold-soft),
      var(--gold-soft) 12px, #EDE2C4 12px, #EDE2C4 24px); border:2px dashed var(--rule);
      display:grid; place-items:center; min-height:0;">
        <span style="font-size:0.85em; color:var(--gold-deep); font-weight:bold; max-width:75%;
        text-align:center; background:var(--paper); padding:0.4em 0.9em;
        border:1px dashed var(--gold);">IMAGE &mdash; the business today</span>
      </div>
      <div style="background:repeating-linear-gradient(45deg, var(--gold-soft),
      var(--gold-soft) 12px, #EDE2C4 12px, #EDE2C4 24px); border:2px dashed var(--gold);
      display:grid; place-items:center; min-height:0;">
        <span style="font-size:0.85em; color:var(--gold-deep); font-weight:bold; max-width:75%;
        text-align:center; background:var(--paper); padding:0.4em 0.9em;
        border:1px dashed var(--gold);">IMAGE &mdash; rebuilt on many pillars</span>
      </div>
      <p style="font-size:0.72em; color:var(--muted);">One pillar &middot; linear growth</p>
      <p style="font-size:0.72em; color:var(--muted);">Power Parthenon &middot; geometric growth</p>
    </div>
""" + foot('<span class="src">Replace both frames with composed photography &mdash; credit each photo here</span>'),
    ),
    # -------------------------------------------- hard slides (BEE deck) ----
    dict(
        id="17-tenx-compounding",
        group="Diagram Slides",
        name="10 x 10 x 10 (felt math)",
        subtitle="Jay's compounding arithmetic — three small numbers multiply into one big one",
        slide_class="slide--band",
        strategies=[25],
        body="""
    <div class="band"><span class="band-title">Only 3 Ways To Grow Your Business</span>
    <span class="band-tag">The Arithmetic</span></div>
    <h1 class="headline" style="font-size:1.75em;">Three small improvements never add.
    They&nbsp;multiply.</h1>
    <div style="display:flex; align-items:center; gap:0.5em; margin:0.45em 0;">
      <div style="background:var(--gold-soft); border:2px solid var(--gold); padding:0.5em 0.7em;
      text-align:center; flex:1;"><b style="font-size:1.3em;">+10%</b><br>
      <span style="font-size:0.72em;">more clients</span></div>
      <span style="font-size:1.6em; color:var(--gold-deep); font-weight:bold;">&times;</span>
      <div style="background:var(--gold-soft); border:2px solid var(--gold); padding:0.5em 0.7em;
      text-align:center; flex:1;"><b style="font-size:1.3em;">+10%</b><br>
      <span style="font-size:0.72em;">bigger transactions</span></div>
      <span style="font-size:1.6em; color:var(--gold-deep); font-weight:bold;">&times;</span>
      <div style="background:var(--gold-soft); border:2px solid var(--gold); padding:0.5em 0.7em;
      text-align:center; flex:1;"><b style="font-size:1.3em;">+10%</b><br>
      <span style="font-size:0.72em;">more often</span></div>
      <span style="font-size:1.6em; color:var(--gold-deep); font-weight:bold;">=</span>
      <div style="background:var(--ink); color:var(--paper); padding:0.5em 0.9em;
      text-align:center; flex:1.3;"><b style="font-size:1.5em; color:var(--gold);">+33.1%</b><br>
      <span style="font-size:0.72em;">total growth</span></div>
    </div>
    <p class="sub" style="font-weight:bold;">At 25% each, the same three moves nearly double
    the business: <span style="color:var(--gold-deep);">+95.3%</span>. Not four ways.
    Not twelve. <span class="caps">Three.</span></p>
""" + foot('<span class="src">Arithmetic: Jay Abraham, Three Ways to Grow &mdash; 1.1&sup3; = 1.331 &middot; 1.25&sup3; = 1.953</span>'),
    ),
    dict(
        id="18-staircase-reveal",
        group="Diagram Slides",
        name="Staircase reveal (ONE BIG IDEA)",
        subtitle="Jay's signature descending reveal, rebuilt on the grid — one line per click",
        slide_class="",
        body="""
    <p class="kicker">The whole ask</p>
    <div style="flex:1; display:flex; flex-direction:column; justify-content:center; gap:0.12em;">
      <p style="font-size:1.25em;">All it takes is</p>
      <p style="font-size:2.2em; font-weight:bold; margin-left:1.8em; line-height:1.05;">ONE</p>
      <p style="font-size:2.6em; font-weight:bold; margin-left:3.6em; line-height:1.05;
      color:var(--gold-deep);">BIG</p>
      <p style="font-size:3em; font-weight:bold; margin-left:5.6em; line-height:1.05;">IDEA</p>
      <p style="font-size:1.125em; margin-left:9em; margin-top:0.5em; font-weight:bold;">Which
      one will you pick?</p>
    </div>
""" + foot("Reveal one line per click &mdash; the room finishes the sentence"),
    ),
    dict(
        id="19-exponential-curve",
        group="Diagram Slides",
        name="Incremental vs exponential (felt curve)",
        subtitle="The book's core picture — same effort, different geometry, CSS-only bars",
        slide_class="",
        body="""
    <p class="kicker">The Incremental Zone vs the exponential path</p>
    <h1 class="headline" style="font-size:1.6em;">Same effort, seven years apart: addition
    flattens. Multiplication&nbsp;bends.</h1>
    <div style="flex:1; display:flex; align-items:flex-end; gap:0.55em; max-width:88%;
    margin:0.3em auto 0; width:100%; min-height:0;">
      <div style="flex:1; display:flex; align-items:flex-end; gap:0.3em; height:92%;">
        <div style="flex:1; background:#D8CFB8; height:22%;"></div>
        <div style="flex:1; background:#D8CFB8; height:26%;"></div>
        <div style="flex:1; background:#D8CFB8; height:30%;"></div>
        <div style="flex:1; background:#D8CFB8; height:34%;"></div>
        <div style="flex:1; background:#D8CFB8; height:38%;"></div>
        <div style="flex:1; background:#D8CFB8; height:42%;"></div>
        <div style="flex:1; background:#D8CFB8; height:46%;"></div>
      </div>
      <div style="width:2px; background:var(--rule); height:88%;"></div>
      <div style="flex:1; display:flex; align-items:flex-end; gap:0.3em; height:92%;">
        <div style="flex:1; background:var(--gold); height:22%;"></div>
        <div style="flex:1; background:var(--gold); height:29%;"></div>
        <div style="flex:1; background:var(--gold); height:39%;"></div>
        <div style="flex:1; background:var(--gold); height:52%;"></div>
        <div style="flex:1; background:var(--gold); height:69%;"></div>
        <div style="flex:1; background:var(--gold); height:88%;"></div>
        <div style="flex:1; background:var(--ink); height:100%; position:relative;">
          <span style="position:absolute; top:-1.4em; left:50%; transform:translateX(-50%);
          font-weight:bold; color:var(--gold-deep); font-size:0.85em; white-space:nowrap;">4.8&times;</span>
        </div>
      </div>
    </div>
    <div style="display:flex; max-width:88%; margin:0.3em auto 0; width:100%; font-size:0.72em;
    color:var(--muted);">
      <span style="flex:1;">+10% a year, added &mdash; the Incremental Zone</span>
      <span style="flex:1; text-align:right; font-weight:bold; color:var(--gold-deep);">&times;1.3
      compounding &mdash; the exponential path</span>
    </div>
""" + foot('<span class="src">Illustrative: 10%/yr added vs 30%/yr compounded</span>'),
    ),
    dict(
        id="20-interaction-write",
        group="Engagement Slides",
        name="Write your number (prediction)",
        subtitle="The slow-down slide — the room commits a guess in writing before every reveal",
        slide_class="slide--band",
        body="""
    <div class="band"><span class="band-title">Your Life-Time Value</span>
    <span class="band-tag">Working Session</span></div>
    <p class="kicker">Before the next slide &mdash; write, don't say</p>
    <p class="body-xl" style="font-size:1.35em;">What is one loyal client worth to your
    business &mdash; over <b>ten years?</b></p>
    <div style="margin-top:0.9em; border-bottom:3px solid var(--gold);
    max-width:11em;"><span style="font-size:2em; color:var(--gold-deep);
    font-weight:bold;">$</span><span style="display:inline-block; min-width:8em;">&nbsp;</span></div>
    <p class="presenter-note">Presenter note &mdash; 30 seconds of silence. No volunteers yet.
    The gap between their number and the real one is the lesson.</p>
""" + foot("Keep the number &mdash; you'll use it twice more today"),
    ),
    dict(
        id="21-generous-wrong",
        group="Engagement Slides",
        name="The generous wrong (honor, then reveal)",
        subtitle="Invite the room's likely answer, honor it, then open the gap — never wound the guesser",
        slide_class="slide--band",
        body="""
    <div class="band"><span class="band-title">Only 3 Ways To Grow Your Business</span>
    <span class="band-tag">Working Session</span></div>
    <p class="kicker">Most of this room just guessed &ldquo;more clients&rdquo;</p>
    <p class="body-xl" style="font-size:1.2em; max-width:24em;">Of course you did &mdash;
    it's the lever every operator reaches for.</p>
    <p class="body-xl" style="font-size:1.2em; margin-top:0.45em; max-width:24em;"><b>And it
    is the most expensive of the three.</b> The other two cost less and
    <span style="color:var(--gold-deep); font-weight:bold;">compound through every client
    you already&nbsp;have.</span></p>
    <p class="presenter-note">Presenter note &mdash; honor the guess before the turn. Never
    &ldquo;that's wrong&rdquo; &mdash; always &ldquo;that's the one everyone reaches for.&rdquo;</p>
""" + foot("The gap between the obvious lever and the cheap one is today's profit"),
    ),
    dict(
        id="22-quote-plainspoken",
        group="Proof Slides",
        name="Quote, plainspoken (fatigue breaker)",
        subtitle="The alternate quote treatment — paper, thin gold bar, no giant marks; rotate with the ink quote",
        slide_class="",
        body="""
    <div style="flex:1; display:flex; flex-direction:column; justify-content:center;
    border-left:0.28em solid var(--gold); padding-left:1.2em; max-width:88%;">
      <p style="font-size:1.9em; line-height:1.3; font-weight:bold;">&ldquo;When you reach
      for the moon &amp; stars: you won't end up with a handful of&nbsp;mud.&rdquo;</p>
      <p style="font-size:1em; color:var(--gold-deep); font-weight:bold;
      margin-top:0.7em;">&mdash; Jay Abraham</p>
    </div>
""" + foot('<span class="src">Source: Unstoppable Business Growth Playbook &mdash; TRBMII Sept 2024</span>'),
    ),
    dict(
        id="23-divider-numeral",
        group="Core Slides",
        name="Divider, giant numeral (fatigue breaker)",
        subtitle="The alternate section divider — paper field, chapter numeral at full Ogilvy scale",
        slide_class="",
        body="""
    <div style="flex:1; display:flex; align-items:center; gap:0.4em;">
      <p aria-hidden="true" style="font-size:9em; font-weight:bold; line-height:0.9;
      color:var(--gold); letter-spacing:-0.04em;">2</p>
      <div style="border-left:2px solid var(--rule); padding-left:0.9em;">
        <p class="kicker" style="margin-bottom:0.3em;">Chapter Two</p>
        <h1 class="display" style="font-size:2.2em;">The Incremental Zone</h1>
        <p class="sub" style="font-size:1em; margin-top:0.4em;">Same product. Same price.
        Same market. Opposite&nbsp;minds.</p>
      </div>
    </div>
    <div class="foot"><span>The Incremental Zone</span><span>The Abraham Group</span></div>
""",
    ),
    # ------------------------------------------------------------ close ----
    dict(
        id="15-next-action",
        group="Close Slides",
        name="Next action (the last-slide law)",
        subtitle="The final content slide makes the next move obvious — one action, one deadline",
        slide_class="",
        body="""
    <p class="kicker">Your move</p>
    <h1 class="display" style="max-width:14em; font-size:2.5em;">Pick the
    <span style="color:var(--gold-deep);">one pillar</span> you will add this quarter.</h1>
    <div class="gold-rule" style="margin:0.55em 0 0.7em;"></div>
    <ul class="bullets">
      <li>Name it before you leave the room today.</li>
      <li>Give it an owner and a 90-day first result.</li>
      <li>Bring the result to the next session &mdash; we build pillar two from&nbsp;it.</li>
    </ul>
""" + foot("Next action"),
    ),
    dict(
        id="16-thank-you",
        group="Close Slides",
        name="Thank you (bookend close)",
        subtitle="Mirrors the title slide — the deck ends where it began, one degree warmer",
        slide_class="slide--ink",
        body="""
    <p class="kicker">Thank you</p>
    <h1 class="titan">Three Ways to Grow<br>Any Business</h1>
    <div class="gold-rule"></div>
    <p class="sub">Everything shared today makes success probable &mdash;
    <b>when</b> you apply&nbsp;it.</p>
    <div class="foot"><span>Jay Abraham &mdash; The Abraham Group</span>
    <span>abraham.com</span></div>
""",
    ),
]

# ---------------------------------------------------------------------------
# Foundations cards (not slides — reference cards for the Design System pane)
# ---------------------------------------------------------------------------

DOC_CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
body { background: var(--paper); color: var(--ink); font-family: Georgia, 'Times New Roman', serif;
  padding: 40px; line-height: 1.5; max-width: 1080px; margin: 0 auto; }
h1 { font-size: 34px; margin-bottom: 6px; letter-spacing: -0.01em; }
.lede { color: var(--ink-soft); font-size: 17px; margin-bottom: 26px; max-width: 70ch; }
h2 { font-size: 15px; text-transform: uppercase; letter-spacing: 0.16em; color: var(--gold-deep);
  margin: 26px 0 12px; }
table { border-collapse: collapse; width: 100%; }
.two-col { columns: 2; column-gap: 44px; }
.two-col li { break-inside: avoid; }
@media (max-width: 760px) { .two-col { columns: 1; } }
"""

FOUNDATIONS = [
    dict(
        id="00-colors",
        group="Foundations",
        name="Color — three families",
        subtitle="Paper · ink · gold. Color is emphasis, never decoration.",
        body="""
  <h1>Three color families. Never more.</h1>
  <p class="lede">Ink on paper for everything that carries meaning. Gold for structure and
  emphasis. Dark surfaces are earned &mdash; title, divider, quote &mdash; and every dark
  surface converts to light paper in print mode.</p>
  <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:14px;">
    <div><div style="height:86px; background:#FAF8F3; border:1px solid #DCD3BE;"></div>
      <b>paper</b> #FAF8F3<br><span style="color:#6B6355; font-size:14px;">default ground</span></div>
    <div><div style="height:86px; background:#1A1814;"></div>
      <b>ink</b> #1A1814<br><span style="color:#6B6355; font-size:14px;">all body text &middot; bands</span></div>
    <div><div style="height:86px; background:#C8901C;"></div>
      <b>gold</b> #C8901C<br><span style="color:#6B6355; font-size:14px;">dividers &middot; bullets &middot; rules</span></div>
    <div><div style="height:86px; background:#8A6410;"></div>
      <b>gold-deep</b> #8A6410<br><span style="color:#6B6355; font-size:14px;">kickers &middot; text-safe gold</span></div>
    <div><div style="height:86px; background:#F3E9CE; border:1px solid #DCD3BE;"></div>
      <b>gold-soft</b> #F3E9CE<br><span style="color:#6B6355; font-size:14px;">panels &middot; diagram fills</span></div>
    <div><div style="height:86px; background:#6B6355;"></div>
      <b>muted</b> #6B6355<br><span style="color:#6B6355; font-size:14px;">footers only &mdash; never body</span></div>
  </div>
  <h2>Contrast law</h2>
  <p style="max-width:70ch;">Dark ink on light paper, or the full reverse &mdash; no mid-tones for
  meaning-bearing text. Verified pairs: ink on paper &middot; paper on ink &middot; ink on gold
  &middot; gold-deep on paper (kickers and large bold accents only) &middot; gold on ink
  (band tags and dark-slide accents &mdash; measured &asymp;6:1).</p>
""",
    ),
    dict(
        id="00-type",
        group="Foundations",
        name="Type scale — Georgia, Ogilvy-sized",
        subtitle="One serif. Sizes in Google Slides pt. Start large and crop to fit.",
        body="""
  <h1 style="font-size:56px;">Big type is the argument.</h1>
  <p class="lede">Georgia everywhere &mdash; it ships with Google Slides, PowerPoint, and every
  browser. The floor exists so an 86-year-old reads every word from eight feet away. Never
  start small and work up &mdash; start large and crop to fit.</p>
  <h2>The scale &mdash; slide sizes in points</h2>
  <table>
    <tr><td style="padding:10px 14px 10px 0; border-bottom:1px solid #DCD3BE;">
      <span style="font-size:56px; font-weight:bold; line-height:1;">Titan &middot; 60&ndash;63pt</span></td>
      <td style="border-bottom:1px solid #DCD3BE; color:#6B6355;">title slide only</td></tr>
    <tr><td style="padding:10px 14px 10px 0; border-bottom:1px solid #DCD3BE;">
      <span style="font-size:48px; font-weight:bold; line-height:1;">Display &middot; 52&ndash;54pt</span></td>
      <td style="border-bottom:1px solid #DCD3BE; color:#6B6355;">section dividers &middot; big claims</td></tr>
    <tr><td style="padding:10px 14px 10px 0; border-bottom:1px solid #DCD3BE;">
      <span style="font-size:36px; font-weight:bold; line-height:1.1;">Headline &middot; 40pt</span></td>
      <td style="border-bottom:1px solid #DCD3BE; color:#6B6355;">every content slide &mdash; written as a conclusion</td></tr>
    <tr><td style="padding:10px 14px 10px 0; border-bottom:1px solid #DCD3BE;">
      <span style="font-size:25px; line-height:1.3;">Body &amp; bullets &middot; 24pt</span></td>
      <td style="border-bottom:1px solid #DCD3BE; color:#6B6355;">hard floor 18pt &mdash; below that, it does not ship</td></tr>
    <tr><td style="padding:10px 14px 10px 0; border-bottom:1px solid #DCD3BE;">
      <span style="font-size:20px; line-height:1.35;">Support &middot; 20pt</span></td>
      <td style="border-bottom:1px solid #DCD3BE; color:#6B6355;">subtitles &middot; evidence lines</td></tr>
    <tr><td style="padding:10px 14px 10px 0;">
      <span style="font-size:14px; text-transform:uppercase; letter-spacing:0.16em; font-weight:bold;
      color:#8A6410;">Kicker 13&ndash;14pt &middot; footer 13pt</span></td>
      <td style="color:#6B6355;">chrome floor &mdash; nothing on a slide is ever smaller</td></tr>
  </table>
  <h2>Emphasis &mdash; one channel</h2>
  <p style="max-width:62ch;"><b>Bold ink</b> is the only in-sentence emphasis. ALL CAPS is
  reserved for one to three load-bearing pivot words per slide (<b>ONLY</b> three ways &middot;
  <b>FOR LIFE</b>). Never stack caps + italic + underline + color &mdash; that is the old
  deck's failure mode.</p>
""",
    ),
    dict(
        id="00-rules",
        group="Foundations",
        name="The readability law",
        subtitle="The gate every slide passes before it ships — from COOK.md + meliorism2 lessons",
        body="""
  <h1>Readable by an 86-year-old, from eight feet away.</h1>
  <p class="lede">Every rule below came from a named failure in a real deck or a real site.
  The gate is the floor &mdash; content and imagery still get their creative pass on top.</p>
  <h2>The gate</h2>
  <ul class="two-col" style="list-style:none; font-size:17px;">
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      One idea per slide &mdash; no exceptions. If it needs two ideas, it is two slides.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      Headers are conclusions, not topics &mdash; &ldquo;Preeminence outsells the market,&rdquo; never &ldquo;Preeminence.&rdquo;</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      Claim &rarr; evidence &rarr; implication &mdash; that is the slide structure.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      Six bullets maximum. Body &ge;18pt (24pt default). Claims &ge;24pt. Titles 48&ndash;72pt.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      Maximum contrast &mdash; ink on paper or full reverse. Mid-tone gray body text is forbidden.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      Text never sits on top of an image. Images are content &mdash; composed, credited, never wallpaper.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      Every figure is sourced on the slide, in the footer rail.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      The band header is a master element &mdash; identical wording across a section, never retyped.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      First slide states the stakes. Last slide makes the next action obvious. Every slide between earns its place.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      The 8-foot test before shipping: shrink the deck to thumbnails &mdash; any text that disappears, fails.</li>
    <li style="margin:9px 0; padding-left:22px; position:relative;"><span style="position:absolute; left:0; color:#C8901C;">&#9679;</span>
      Voice: clients, never customers &middot; bullets, never numbered lists &middot; verified Jay canon only &middot; one credibility figure set ($75B &middot; 10,000+ companies), never mixed eras.</li>
  </ul>
""",
    ),
]

# ---------------------------------------------------------------------------
# DEMO DECK — real content: "Becoming An Exponential Entrepreneur",
# The Mind Layer (Chapters 1-3 + Back Matter), Brian's Edits June 2026.
# Every figure, story beat, and quote is verbatim-faithful to the manuscript.
# ---------------------------------------------------------------------------

DEMO_SLIDES = [
    dict(slide_class="slide--ink", body="""
    <p class="kicker">Jay Abraham &middot; The Mind Layer &mdash; Chapters 1&ndash;3</p>
    <h1 class="titan">Becoming An<br>Exponential Entrepreneur</h1>
    <div class="gold-rule"></div>
    <p class="sub">You will not end up with a better marketing plan.
    You will end up a different caliber of&nbsp;entrepreneur.</p>
    <div class="foot"><span>Jay Abraham &mdash; The $75 Billion Advisor of Advisors</span>
    <span>abraham.com</span></div>
"""),
    dict(slide_class="", body="""
    <p class="kicker">The premise</p>
    <h1 class="display" style="max-width:13em; font-size:2.75em;">A tactic is the smallest,
    most perishable, most easily <span style="color:var(--gold-deep);">copied</span> thing
    in all of&nbsp;business.</h1>
    <div class="gold-rule"></div>
    <p class="sub">This book changes the way you see &mdash; because a way of seeing
    cannot be&nbsp;copied.</p>
""" + foot('<span class="src">Source: Becoming An Exponential Entrepreneur, Ch. 1</span>')),
    dict(slide_class="slide--gold", body="""
    <p class="kicker">Chapter One</p>
    <h1 class="display">The Transformed You</h1>
    <div class="gold-rule"></div>
    <p class="sub" style="color:inherit; opacity:.85; font-weight:bold;">Before your business
    can change, the mind that runs it has to change&nbsp;first.</p>
    <div class="foot"><span>The Transformed You</span><span>The Abraham Group</span></div>
"""),
    dict(slide_class="slide--band", cases=["icy-hot"], strategies=[14, 40], body="""
    <div class="band"><span class="band-title">The Transformed You</span>
    <span class="band-tag">Case in Point &middot; Icy Hot</span></div>
    <p class="kicker">The same facts &mdash; two different businesses</p>
    <p class="body-xl">One man looked at a fading $3-a-jar mail-order rub.
    We looked at the same facts and saw a <b>half-billion-dollar enterprise</b>
    hiding inside&nbsp;them.</p>
""" + foot('<span class="src">Source: Becoming An Exponential Entrepreneur, Ch. 1</span>')),
    dict(slide_class="", cases=["icy-hot"], strategies=[14], body="""
    <p class="kicker">The move nobody had ever offered</p>
    <p style="font-size:5em; font-weight:bold; line-height:1; letter-spacing:-0.02em;
    color:var(--gold-deep);">115%</p>
    <p class="body-xl" style="margin-top:0.25em;">of the <b>entire first sale</b>, paid to every
    media outlet that ran the ad &mdash; because the money was never in the first sale.
    It was in the years of repeat purchases that&nbsp;followed.</p>
""" + foot('<span class="src">Source: Becoming An Exponential Entrepreneur, Ch. 1 &middot; Icy Hot</span>')),
    dict(slide_class="slide--band", cases=["icy-hot"], strategies=[14, 15], body="""
    <div class="band"><span class="band-title">The Transformed You</span>
    <span class="band-tag">Case in Point &middot; Icy Hot</span></div>
    <h1 class="headline">Fifteen months later, everyone could see
    the&nbsp;machine.</h1>
    <ul class="bullets">
      <li><b>500,000+ active buyers</b> &mdash; up from almost none.</li>
      <li><b>$150 million</b> in exposure &mdash; no out-of-pocket cost.</li>
      <li><b>1,000+ media outlets</b> running the ads.</li>
      <li>Sold for <b>$60 million</b> &mdash; half a billion&nbsp;today.</li>
    </ul>
""" + foot('<span class="src">Source: Becoming An Exponential Entrepreneur, Ch. 1</span>')),
    dict(slide_class="slide--ink", body="""
    <div aria-hidden="true" style="position:absolute; top:-0.1em; left:3%; font-size:8em;
    line-height:1; color:var(--gold); opacity:0.92; font-family:Georgia,serif;">&ldquo;</div>
    <blockquote style="font-size:1.6em; line-height:1.4; font-style:italic;
    margin:1.2em 0 0.3em 1.1em; max-width:16em; z-index:1;">The asset was always there.
    The difference was the eye trained on&nbsp;it.</blockquote>
    <p style="font-size:1em; color:var(--gold); font-weight:bold; margin:0.5em 0 0 1.8em;">&mdash; Jay Abraham</p>
    <div class="foot" style="z-index:1;"><span class="src">Source: Becoming An Exponential
    Entrepreneur, Ch. 1</span><span>The Abraham Group</span></div>
"""),
    dict(slide_class="slide--gold", body="""
    <p class="kicker">Chapter Two</p>
    <h1 class="display">The Incremental Zone</h1>
    <div class="gold-rule"></div>
    <p class="sub" style="color:inherit; opacity:.85; font-weight:bold;">Same product. Same price.
    Same market. Opposite&nbsp;minds.</p>
    <div class="foot"><span>The Incremental Zone</span><span>The Abraham Group</span></div>
"""),
    dict(slide_class="slide--band", cases=["beverly-hills-diamond"], strategies=[26, 38], body="""
    <div class="band"><span class="band-title">The Incremental Zone</span>
    <span class="band-tag">A Tale of Two Diamond Companies</span></div>
    <h1 class="headline">The brilliant copywriter won every sale &mdash;
    and shut&nbsp;down.</h1>
    <ul class="bullets">
      <li>His superb ad earned <b>$7,000 per insertion</b>.</li>
      <li>His rival's inferior ad <b>lost $5,000</b> every run.</li>
      <li>Behind it: <b>$250,000 in upgrades</b> per ad.</li>
      <li>First-year net: <b>$25+&nbsp;million.</b></li>
    </ul>
""" + foot('<span class="src">Source: Becoming An Exponential Entrepreneur, Ch. 2</span>')),
    dict(slide_class="slide--band", cases=["beverly-hills-diamond"], strategies=[26, 38], body="""
    <div class="band"><span class="band-title">The Incremental Zone</span>
    <span class="band-tag">The Distinction</span></div>
    <p class="kicker">What that means</p>
    <p class="body-xl"><b>Expansion</b> adds inputs and adds cost.
    <b>Amplification</b> multiplies the output of the inputs you
    already&nbsp;have.</p>
    <p class="sub" style="margin-top:0.6em; font-style:italic;">The single most important
    distinction in this&nbsp;book.</p>
""" + foot('<span class="src">Source: Becoming An Exponential Entrepreneur, Ch. 2</span>')),
    dict(slide_class="slide--band", cases=["beverly-hills-diamond"], strategies=[26, 38], body="""
    <div class="band"><span class="band-title">The Incremental Zone</span>
    <span class="band-tag">The Distinction</span></div>
    <div style="display:flex; flex-direction:column; gap:0.55em; margin-top:0.2em;">
      <div>
        <p class="kicker" style="margin-bottom:0.15em;">The claim</p>
        <p style="font-size:1.5em; font-weight:bold; line-height:1.25;">Amplification beats expansion.</p>
      </div>
      <div>
        <p class="kicker" style="margin-bottom:0.15em;">The evidence</p>
        <p style="font-size:1.125em; line-height:1.4; color:var(--ink-soft); max-width:26em;">The
        diamond strategist added no budget and no product &mdash; he amplified the <b>$39 buyer
        he had already paid to acquire</b>. Net: $25 million in year one.</p>
      </div>
      <div>
        <p class="kicker" style="margin-bottom:0.15em;">The implication</p>
        <p style="font-size:1.125em; line-height:1.4; max-width:26em;">Expansion should be the
        <b>last lever</b> you reach for &mdash; not the first.</p>
      </div>
    </div>
""" + foot('<span class="src">Source: Becoming An Exponential Entrepreneur, Ch. 2</span>')),
    dict(slide_class="slide--gold", body="""
    <p class="kicker">Chapter Three</p>
    <h1 class="display">The Knowledge Asymmetry</h1>
    <div class="gold-rule"></div>
    <p class="sub" style="color:inherit; opacity:.85; font-weight:bold;">The deepest edge is not
    knowing more. It is reading what everyone can see better than anyone
    else&nbsp;does.</p>
    <div class="foot"><span>The Knowledge Asymmetry</span><span>The Abraham Group</span></div>
"""),
    dict(slide_class="slide--band",
         cases=["enterprise-rent-a-car", "cirque-du-soleil", "costco-membership", "dyson-vacuum", "hermes-scarcity"],
         strategies=[39], body="""
    <div class="band"><span class="band-title">The Knowledge Asymmetry</span>
    <span class="band-tag">Case in Point &times; 5</span></div>
    <h1 class="headline" style="font-size:1.75em;">Five industries. Five fixed assumptions.
    Five&nbsp;fortunes.</h1>
    <ul class="bullets bullets--wide" style="font-size:0.8em;">
      <li><b>Enterprise</b> &mdash; the money was never only at the airport.</li>
      <li><b>Cirque du Soleil</b> &mdash; the category boundary was never a law.</li>
      <li><b>Costco</b> &mdash; the profit engine was membership, not markup.</li>
      <li><b>Dyson</b> &mdash; the industry stopped seeing what buyers hated.</li>
      <li><b>Herm&egrave;s</b> &mdash; scarcity created the desire others chased with volume.</li>
    </ul>
""" + foot('<span class="src">Source: Becoming An Exponential Entrepreneur, Ch. 3</span>')),
    dict(slide_class="slide--band", body="""
    <div class="band"><span class="band-title">The Knowledge Asymmetry</span>
    <span class="band-tag">Working Session</span></div>
    <p class="kicker">Show of hands</p>
    <ul class="bullets">
      <li>Who can name their <b>allowable acquisition cost?</b></li>
      <li>Who knows what ten buyers are worth over a <b>year?</b></li>
      <li>Who pays for leads as if <b>every source were equal?</b></li>
    </ul>
    <p class="presenter-note">Presenter note &mdash; pause. Jay comments, then:
    &ldquo;Yell out more!&rdquo;</p>
""" + foot('<span class="src">Concepts: allowable acquisition cost (Ch. 1) &middot; the correlation that prints money (Ch. 3)</span>')),
    dict(slide_class="", body="""
    <p class="kicker">The whole book, one machine</p>
    <h1 class="headline" style="font-size:1.6em;">Sixteen chapters. Seven layers.
    Built bottom to&nbsp;top.</h1>
    <div style="display:flex; flex-direction:column-reverse; gap:0.14em; max-width:78%;
    margin:0.3em auto 0; width:100%;">
      <div class="roof" style="background:var(--ink); color:var(--paper); display:flex;
      justify-content:space-between; padding:0.26em 1em; font-weight:bold; font-size:0.78em;">
        <span>MIND &mdash; adopt the exponential mindset</span><span>Ch. 1&ndash;5</span></div>
      <div style="background:var(--gold-soft); border:2px solid var(--gold); display:flex;
      justify-content:space-between; padding:0.24em 1em; font-weight:bold; font-size:0.72em;">
        <span>SEE &mdash; the business as multiplying variables</span><span>Ch. 6&ndash;9</span></div>
      <div style="background:var(--gold-soft); border:2px solid var(--gold); display:flex;
      justify-content:space-between; padding:0.24em 1em; font-weight:bold; font-size:0.72em;">
        <span>HARVEST &mdash; take the free yield already present</span><span>Ch. 10</span></div>
      <div style="background:var(--gold-soft); border:2px solid var(--gold); display:flex;
      justify-content:space-between; padding:0.24em 1em; font-weight:bold; font-size:0.72em;">
        <span>LEAD &mdash; preeminence: the only viable choice</span><span>Ch. 11&ndash;12</span></div>
      <div style="background:var(--gold-soft); border:2px solid var(--gold); display:flex;
      justify-content:space-between; padding:0.24em 1em; font-weight:bold; font-size:0.72em;">
        <span>LEAP &mdash; breakthroughs that void old limits</span><span>Ch. 13</span></div>
      <div style="background:var(--gold-soft); border:2px solid var(--gold); display:flex;
      justify-content:space-between; padding:0.24em 1em; font-weight:bold; font-size:0.72em;">
        <span>EXTEND &mdash; partner and acquire beyond your walls</span><span>Ch. 14&ndash;15</span></div>
      <div style="background:var(--gold-soft); border:2px solid var(--gold); display:flex;
      justify-content:space-between; padding:0.24em 1em; font-weight:bold; font-size:0.72em;">
        <span>MULTIPLY &mdash; apply AI to the excellence you built</span><span>Ch. 16</span></div>
    </div>
    <p class="sub" style="text-align:center; margin:0.4em auto 0;">Mind governs all &mdash;
    each layer is funded by the ones below&nbsp;it.</p>
""" + foot('<span class="src">Source: Back Matter &mdash; Why It Comes Here (the seven layers)</span>')),
    dict(slide_class="", body="""
    <p class="kicker">Your move</p>
    <h1 class="display" style="max-width:14em; font-size:2.5em;">Run the <span
    style="color:var(--gold-deep);">Icy Hot arithmetic</span> on your own buyers.</h1>
    <div class="gold-rule" style="margin:0.55em 0 0.7em;"></div>
    <ul class="bullets">
      <li>Pull ten first-time buyers &mdash; follow a year of purchases.</li>
      <li>Name your <b>allowable acquisition cost</b>.</li>
      <li>Bring the number to the next&nbsp;session.</li>
    </ul>
""" + foot("Next action")),
    dict(slide_class="slide--ink", body="""
    <p class="kicker">Thank you</p>
    <h1 class="titan">Becoming An<br>Exponential Entrepreneur</h1>
    <div class="gold-rule"></div>
    <p class="sub">Chapters 1&ndash;3 install the mind. The other thirteen build
    the&nbsp;machine.</p>
    <div class="foot"><span>Jay Abraham &mdash; The Abraham Group</span>
    <span>abraham.com</span></div>
"""),
]


def render_demo():
    sections = []
    total = len(DEMO_SLIDES)
    for n, s in enumerate(DEMO_SLIDES, start=1):
        body = s["body"].replace("Slide N of NN", f"Slide {n} of {total}")
        sections.append(f'  <section class="slide {s["slide_class"]}">\n{body}\n  </section>')
    joined = "\n\n".join(sections)
    return f"""<!-- @dsCard group="Demo Deck" name="Becoming An Exponential Entrepreneur (Ch. 1-3)" subtitle="Real manuscript content in the system - 17 slides, display + print" -->
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Becoming An Exponential Entrepreneur &mdash; The Mind Layer</title>
<style>
{TOKENS_CSS}
{SLIDE_CSS}
/* JS-off fallback: all slides render as a vertical linear stack */
body {{ display: block; }}
.slide {{ margin: 2.5vmin auto; }}
</style>
</head>
<body>
{joined}
{DECK_NAV}
</body>
</html>
"""


# ---------------------------------------------------------------------------
# STRATEGY-PROOF DEMO — five strategies from the 97, each proven by a real
# documented case (registry-enforced, no repeats) and closed with an
# application slide: stupid easy to start · silly not to sustain · geometric
# weave. Grammar per STRATEGY-PROOF-SYSTEM.md. Jay's strategy names verbatim.
# ---------------------------------------------------------------------------

def proof_band(no, name, tag):
    return (f'<div class="band"><span class="band-title">&#8470;{no} &middot; {name}</span>'
            f'<span class="band-tag">{tag}</span></div>')


STRATEGY_PROOF_SLIDES = [
    dict(slide_class="slide--ink", body="""
    <p class="kicker">The Abraham Group &middot; Working Session</p>
    <h1 class="titan">Five Strategies,<br>Proven</h1>
    <div class="gold-rule"></div>
    <p class="sub" style="font-size:1em;">Real businesses. Documented numbers. One case per strategy,
    never repeated &mdash; and one move you can start before&nbsp;Monday.</p>
    <div class="foot"><span>Jay Abraham &mdash; The $75 Billion Advisor of Advisors</span>
    <span>abraham.com</span></div>
"""),
    dict(slide_class="", body="""
    <p class="kicker">How this session works</p>
    <h1 class="headline">Before every proof, you will write down
    a&nbsp;guess.</h1>
    <ul class="bullets bullets--wide" style="font-size:0.9em;">
      <li>The question comes <b>before</b> the number &mdash; write your guess.</li>
      <li>The gap between guess and figure is where the learning lives.</li>
      <li>Every strategy ends with <b>one move</b> &mdash; startable this week.</li>
    </ul>
""" + foot("Keep the card &mdash; it leaves the room with you")),

    # --- №4 Preeminence · river-pools -------------------------------------
    dict(strategies=[4], body=proof_band(4, "Preeminence", "The Strategy") + """
    <p class="kicker">The want, named</p>
    <h1 class="headline">You are not a vendor. You are the most trusted
    advisor your clients&nbsp;have.</h1>
    <p class="sub" style="font-size:1em;">Tell them what they need to hear &mdash; even when it costs you
    the sale. The position compounds; the pitch&nbsp;erodes.</p>
    <p class="sub" style="font-size:1em; margin-top:0.5em; font-weight:bold; color:var(--gold-deep);">Write
    your guess: what happens to a contractor who publishes the one price
    everyone else&nbsp;hides?</p>
""" + foot("&#8470;4 &middot; Preeminence"), slide_class="slide--band"),
    dict(strategies=[4, 62], cases=["river-pools-answers"], slide_class="slide--band",
         body=proof_band(4, "Preeminence", "Proof &middot; River Pools & Spas") + """
    <h1 class="headline" style="font-size:1.55em;">The pool builder who told buyers the
    price everyone hid became the best-selling installer in&nbsp;America.</h1>
    <p style="font-size:2.2em; font-weight:bold; color:var(--gold-deep); line-height:1.05;
    margin:0.15em 0;">80%</p>
    <p class="body-xl" style="font-size:1.05em; max-width:24em;">of prospects who read 30+ of his honest answers bought on the call.
    One priced-question article alone brought <b>$2M+ in tracked sales</b>
    to a 20-person Virginia contractor.</p>
""" + foot('<span class="src">Source: NYT 2013 &middot; They Ask, You Answer (Sheridan)<!-- registry: river-pools-answers --></span>')),
    dict(strategies=[4], slide_class="slide--band",
         body=proof_band(4, "Preeminence", "Your Move") + """
    <p class="kicker">Your move</p>
    <ul class="bullets bullets--wide" style="font-size:0.9em;">
      <li><b>Stupid easy to start:</b> this week, answer in writing the one question
      prospects ask that your industry refuses to answer.</li>
      <li><b>Silly not to sustain:</b> one honest answer per week is 52 trust assets
      a year &mdash; each one sells while you sleep.</li>
      <li><b>The geometry:</b> trust multiplies every transaction the other 96
      strategies produce &mdash; &#8470;14 &middot; &#8470;33 &middot; &#8470;62 all compound through it.</li>
    </ul>
""" + foot("When a prospect asks my price this week, I will answer &mdash; fully")),

    # --- №14 Your Life-Time Value · sewell --------------------------------
    dict(strategies=[14], slide_class="slide--band",
         body=proof_band(14, "Your Life-Time Value", "The Strategy") + """
    <p class="kicker">The want, named</p>
    <h1 class="headline">Until you know what a client is worth,
    every decision is a&nbsp;guess.</h1>
    <p class="sub" style="font-size:1em;">The first sale is not the business. It is the doorway to
    the business.</p>
    <p class="sub" style="font-size:1em; margin-top:0.5em; font-weight:bold; color:var(--gold-deep);">Write
    your guess: what is one loyal client worth to a car dealership &mdash;
    over a&nbsp;lifetime?</p>
""" + foot("&#8470;14 &middot; Your Life-Time Value")),
    dict(strategies=[14, 40], cases=["sewell-cadillac-332k"], slide_class="slide--band",
         body=proof_band(14, "Your Life-Time Value", "Proof &middot; Sewell Cadillac, Dallas") + """
    <h1 class="headline" style="font-size:1.55em;">A Dallas dealer priced one handshake
    at $332,000 &mdash; and built a dynasty on not losing&nbsp;it.</h1>
    <p style="font-size:2.2em; font-weight:bold; color:var(--gold-deep); line-height:1.05;
    margin:0.15em 0;">$332,000</p>
    <p class="body-xl" style="font-size:1.05em; max-width:24em;">One loyal client: ~10 cars plus parts and service over a lifetime.
    Loaner cars and Saturday service became <b>insurance on a third of
    a million dollars</b>.</p>
""" + foot('<span class="src">Source: Customers for Life, Sewell &amp; Brown (1990)<!-- registry: sewell-cadillac-332k --></span>')),
    dict(strategies=[14], slide_class="slide--band",
         body=proof_band(14, "Your Life-Time Value", "Your Move") + """
    <p class="kicker">Your move</p>
    <ul class="bullets bullets--wide" style="font-size:0.9em;">
      <li><b>Stupid easy to start:</b> Monday, 9:00am &mdash; pull ten first-time clients
      and follow twelve months of their purchases. Name your number.</li>
      <li><b>Silly not to sustain:</b> the number re-prices everything &mdash; every ad,
      every guarantee, every hire gets a budget the day you know it.</li>
      <li><b>The geometry:</b> &#8470;14 is the fuel gauge for &#8470;25 &mdash; all three
      ways to grow run on knowing what a client is&nbsp;worth.</li>
    </ul>
""" + foot("Monday 9:00am: ten clients, twelve months, one number")),

    # --- №28 De-Risking Risk Factors · bugs burger -------------------------
    dict(strategies=[28], slide_class="slide--band",
         body=proof_band(28, "De-Risking Risk Factors", "The Strategy") + """
    <p class="kicker">The want, named</p>
    <h1 class="headline">Whoever carries the risk owns the&nbsp;sale.</h1>
    <p class="sub" style="font-size:1em;">Your client hesitates because saying yes costs them something
    if you're wrong. Move that cost to your side of the table &mdash; and price
    accordingly.</p>
    <p class="sub" style="font-size:1em; margin-top:0.5em; font-weight:bold; color:var(--gold-deep);">Write your guess: how much more can you charge when you guarantee
    the <span class="caps">outcome</span>?</p>
""" + foot("&#8470;28 &middot; De-Risking Risk Factors")),
    dict(strategies=[28, 15], cases=["bugs-burger-guarantee"], slide_class="slide--band",
         body=proof_band(28, "De-Risking Risk Factors", "Proof &middot; 'Bugs' Burger Bug Killers, Miami") + """
    <h1 class="headline" style="font-size:1.55em;">The exterminator who guaranteed the
    outcome charged ten times the market&nbsp;price.</h1>
    <p style="font-size:2.2em; font-weight:bold; color:var(--gold-deep); line-height:1.05;
    margin:0.15em 0;">10&times;</p>
    <p class="body-xl" style="font-size:1.05em; max-width:24em;">A Miami family firm sold pest <b>elimination</b>: no pay until they're
    gone; fail, and 12 months come back plus a year of a competitor.
    Hotels lined up to pay it.</p>
""" + foot('<span class="src">Source: Inc. 1984 &middot; Hart, HBR 1988<!-- registry: bugs-burger-guarantee --></span>')),
    dict(strategies=[28], slide_class="slide--band",
         body=proof_band(28, "De-Risking Risk Factors", "Your Move") + """
    <p class="kicker">Your move</p>
    <ul class="bullets bullets--wide" style="font-size:0.9em;">
      <li><b>Stupid easy to start:</b> in your next proposal, move one risk from
      their side of the table to yours &mdash; and say so in one plain sentence.</li>
      <li><b>Silly not to sustain:</b> the guarantee costs you the rare failure;
      it earns you every hesitant yes you're losing today.</li>
      <li><b>The geometry:</b> &#8470;28 multiplies conversion on traffic you already
      paid for &mdash; it compounds &#8470;25 and funds &#8470;15's premium&nbsp;pricing.</li>
    </ul>
""" + foot("Next proposal: one risk crosses the table, in writing")),

    # --- №44 Barter · pepsi -------------------------------------------------
    dict(strategies=[44], slide_class="slide--band",
         body=proof_band(44, "Barter: Becoming a Barter Baron", "The Strategy") + """
    <p class="kicker">The want, named</p>
    <h1 class="headline">You can buy almost anything with what your business
    already wastes.</h1>
    <p class="sub" style="font-size:1em;">Idle hours, empty seats, unsold space &mdash; perishable capacity
    priced in trade is money that was evaporating&nbsp;anyway.</p>
    <p class="sub" style="font-size:1em; margin-top:0.5em; font-weight:bold; color:var(--gold-deep);">Write
    your guess: what is the largest barter deal ever documented?</p>
""" + foot("&#8470;44 &middot; Barter: Becoming a Barter Baron")),
    dict(strategies=[44], cases=["pepsi-soviet-barter"], slide_class="slide--band",
         body=proof_band(44, "Barter: Becoming a Barter Baron", "Proof &middot; PepsiCo–USSR") + """
    <h1 class="headline" style="font-size:1.55em;">Pepsi sold $3 billion of soda to a
    country with no&nbsp;money.</h1>
    <p style="font-size:2.2em; font-weight:bold; color:var(--gold-deep); line-height:1.05;
    margin:0.15em 0;">$3B</p>
    <p class="body-xl" style="font-size:1.05em; max-width:24em;">Rubles couldn't leave the USSR &mdash; so Pepsi took <b>Stolichnaya
    rights, seventeen submarines, and oil tankers</b> instead of cash.
    No money ever crossed the border.</p>
""" + foot('<span class="src">Source: UPI &middot; NYT, April 1990<!-- registry: pepsi-soviet-barter --></span>')),
    dict(strategies=[44], slide_class="slide--band",
         body=proof_band(44, "Barter: Becoming a Barter Baron", "Your Move") + """
    <p class="kicker">Your move</p>
    <ul class="bullets bullets--wide" style="font-size:0.9em;">
      <li><b>Stupid easy to start:</b> list your three most perishable capacities
      &mdash; hours, seats, space &mdash; and what they'd buy at full trade value.</li>
      <li><b>Silly not to sustain:</b> capacity spoils daily; every unlisted idle
      hour is inventory you paid for and threw away.</li>
      <li><b>The geometry:</b> &#8470;44 runs on &#8470;27 &mdash; other people's resources
      &mdash; and turns &#8470;7's sunk costs into a second&nbsp;currency.</li>
    </ul>
""" + foot("Before Friday: three perishable capacities, priced in trade")),

    # --- №5 Power Parthenon · zingermans -----------------------------------
    dict(strategies=[5], slide_class="slide--band",
         body=proof_band(5, "Power Parthenon Strategy", "The Strategy") + """
    <p class="kicker">The want, named</p>
    <h1 class="headline">Most businesses are built on one column.
    The Parthenon has&nbsp;nine.</h1>
    <p class="sub" style="font-size:1em;">A single revenue source is a single point of failure. Each new
    pillar is its own profit center &mdash; and steadies all the&nbsp;others.</p>
    <p class="sub" style="font-size:1em; margin-top:0.5em; font-weight:bold; color:var(--gold-deep);">Write
    your guess: how many revenue pillars can one delicatessen&nbsp;hold?</p>
""" + foot("&#8470;5 &middot; Power Parthenon Strategy")),
    dict(strategies=[5], cases=["zingermans-parthenon"], slide_class="slide--band",
         body=proof_band(5, "Power Parthenon Strategy", "Proof &middot; Zingerman's, Ann Arbor") + """
    <h1 class="headline" style="font-size:1.55em;">One deli that refused to franchise built
    eleven pillars in one town &mdash; and out-earned the chain it never&nbsp;became.</h1>
    <p style="font-size:2.2em; font-weight:bold; color:var(--gold-deep); line-height:1.05;
    margin:0.15em 0;">11 pillars &middot; $80M+</p>
    <p class="body-xl" style="font-size:1.05em; max-width:24em;">Bakehouse, creamery, coffee, roadhouse, mail order, even a training
    company selling their methods &mdash; every pillar feeds the others,
    in one&nbsp;zip&nbsp;code.</p>
""" + foot('<span class="src">Source: zingermanscommunity.com &middot; Forbes/Burlingham 2016<!-- registry: zingermans-parthenon --></span>')),
    dict(strategies=[5], slide_class="slide--band",
         body=proof_band(5, "Power Parthenon Strategy", "Your Move") + """
    <p class="kicker">Your move</p>
    <ul class="bullets bullets--wide" style="font-size:0.9em;">
      <li><b>Stupid easy to start:</b> name your second pillar and give it an owner
      before Friday. Not build it &mdash; name it.</li>
      <li><b>Silly not to sustain:</b> each pillar you add multiplies through every
      pillar you have &mdash; that is geometric growth, not addition.</li>
      <li><b>The geometry:</b> every pillar runs its own &#8470;25 &mdash; and every
      partner (&#8470;6) is a pillar someone else already&nbsp;built.</li>
    </ul>
""" + foot("Before Friday: the second pillar has a name and an owner")),

    # --- close ---------------------------------------------------------------
    dict(slide_class="", body="""
    <p class="kicker">Your move &mdash; before you stand up</p>
    <h1 class="display" style="font-size:2.5em; max-width:14em;">Write one if&ndash;then.
    Then tell the person next to&nbsp;you.</h1>
    <div class="gold-rule" style="margin:0.55em 0 0.7em;"></div>
    <p class="body-xl">&ldquo;Monday at 9:00am, when I open my calendar,
    I will <span style="color:var(--gold-deep); font-weight:bold;">_____________</span>.&rdquo;</p>
    <p class="sub" style="margin-top:0.6em;">One move, one trigger, one witness.
    That is the whole assignment.</p>
""" + foot("Written, spoken, scheduled &mdash; before the room empties")),
    dict(slide_class="slide--ink", body="""
    <p class="kicker">Thank you</p>
    <h1 class="titan">Five Strategies,<br>Proven</h1>
    <div class="gold-rule"></div>
    <p class="sub" style="font-size:1em;">Five of ninety-seven. Every one of them is documented,
    real, and already working in a business smaller than&nbsp;yours.</p>
    <div class="foot"><span>Jay Abraham &mdash; The Abraham Group</span>
    <span>abraham.com</span></div>
"""),
]


def render_strategy_proofs():
    sections = []
    total = len(STRATEGY_PROOF_SLIDES)
    for n, s in enumerate(STRATEGY_PROOF_SLIDES, start=1):
        body = s["body"].replace("Slide N of NN", f"Slide {n} of {total}")
        sections.append(f'  <section class="slide {s.get("slide_class", "")}">\n{body}\n  </section>')
    joined = "\n\n".join(sections)
    return f"""<!-- @dsCard group="Demo Deck" name="Five Strategies, Proven (strategy-proof grammar)" subtitle="Real documented cases, registry-enforced no repeats, start/sustain/weave moves" -->
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Five Strategies, Proven &mdash; Jay Abraham strategy-proof demo</title>
<style>
{TOKENS_CSS}
{SLIDE_CSS}
/* JS-off fallback: all slides render as a vertical linear stack */
body {{ display: block; }}
.slide {{ margin: 2.5vmin auto; }}
</style>
</head>
<body>
{joined}
{DECK_NAV}
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Renderers
# ---------------------------------------------------------------------------

def ds_card(group, name, subtitle):
    return ('<!-- @dsCard group="%s" name="%s" subtitle="%s" -->'
            % (group, name.replace('"', "'"), subtitle.replace('"', "'")))


def render_slide_page(s):
    title = re.sub(r"<[^>]+>", "", s["name"])
    return f"""{ds_card(s['group'], title, s['subtitle'])}
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Jay Abraham deck &mdash; {title}</title>
<style>
{TOKENS_CSS}
{SLIDE_CSS}
</style>
</head>
<body>
  <section class="slide {s['slide_class']}">
{s['body']}
  </section>
</body>
</html>
"""


def render_doc_page(d):
    title = re.sub(r"<[^>]+>", "", d["name"])
    return f"""{ds_card(d['group'], title, d['subtitle'])}
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Jay Abraham deck &mdash; {title}</title>
<style>
{TOKENS_CSS}
{DOC_CSS}
</style>
</head>
<body>
{d['body']}
</body>
</html>
"""


DECK_ORDER = ["01-title", "05-big-claim", "08-big-number", "02-section-divider",
              "03-header-bullets", "04-header-statement", "06-what-that-means",
              "07-claim-evidence-implication", "09-exemplar-grid", "11-case-study",
              "12-parthenon", "13-show-of-hands", "14-photo-pair", "10-quote",
              "15-next-action", "16-thank-you"]

DECK_NAV = """
<div class="nav no-print" aria-hidden="false">
  <button id="prev" aria-label="Previous slide">&larr;</button>
  <span id="counter">1 / 1</span>
  <button id="next" aria-label="Next slide">&rarr;</button>
  <button id="printall" title="Print / save as PDF (converts dark slides to light paper)">Print</button>
</div>
<style>
.nav { position: fixed; bottom: 18px; right: 22px; display: flex; gap: 10px; align-items: center;
  font-family: Georgia, serif; color: #cfc6b4; font-size: 15px; z-index: 50; }
.nav button { font: inherit; background: #38332A; color: #F3E9CE; border: 1px solid #57503F;
  border-radius: 6px; padding: 7px 14px; cursor: pointer; min-width: 44px; min-height: 40px; }
.nav button:hover { background: #57503F; }
.nav button:focus-visible { outline: 2px solid #C8901C; outline-offset: 2px; }
@media screen { body.deck .slide { display: none; } body.deck .slide.active { display: flex; } }
@media print { body.deck .slide { display: flex !important; } }
</style>
<script>
(function () {
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var i = 0, counter = document.getElementById('counter');
  document.body.classList.add('deck');
  function show(n) {
    i = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach(function (s, k) { s.classList.toggle('active', k === i); });
    counter.textContent = (i + 1) + ' / ' + slides.length;
  }
  document.getElementById('prev').onclick = function () { show(i - 1); };
  document.getElementById('next').onclick = function () { show(i + 1); };
  document.getElementById('printall').onclick = function () { window.print(); };
  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { show(i + 1); e.preventDefault(); }
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') { show(i - 1); e.preventDefault(); }
  });
  show(0);
})();
</script>
"""


def render_deck():
    by_id = {s["id"]: s for s in SLIDES}
    sections = []
    total = len(DECK_ORDER)
    for n, sid in enumerate(DECK_ORDER, start=1):
        s = by_id[sid]
        body = s["body"].replace("Slide N of NN", f"Slide {n} of {total}")
        body = re.sub(r"Slide \d+ of \d+", f"Slide {n} of {total}", body)
        sections.append(f'  <section class="slide {s["slide_class"]}">\n{body}\n  </section>')
    joined = "\n\n".join(sections)
    return f"""<!-- @dsCard group="Deck Starter" name="Deck starter (all slides)" subtitle="Copy this file to start any Jay deck - arrows to present, Print for handouts" -->
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Jay Abraham &mdash; Deck Starter</title>
<style>
{TOKENS_CSS}
{SLIDE_CSS}
/* JS-off fallback: all slides render as a vertical linear stack */
body {{ display: block; }}
.slide {{ margin: 2.5vmin auto; }}
</style>
</head>
<body>
{joined}
{DECK_NAV}
</body>
</html>
"""


def main():
    strategies, registry = load_canon()
    if len(sys.argv) > 1 and sys.argv[1] == "coverage":
        print(coverage_report(strategies, registry))
        return
    by_id = {s["id"]: s for s in SLIDES}
    validate_deck("deck-starter", [by_id[sid] for sid in DECK_ORDER], strategies, registry)
    validate_deck("demo-exponential-entrepreneur", DEMO_SLIDES, strategies, registry)
    validate_deck("demo-strategy-proofs", STRATEGY_PROOF_SLIDES, strategies, registry)
    os.makedirs(PREVIEW, exist_ok=True)
    written = []
    for d in FOUNDATIONS:
        path = os.path.join(PREVIEW, d["id"] + ".html")
        with open(path, "w") as f:
            f.write(render_doc_page(d))
        written.append(path)
    for s in SLIDES:
        path = os.path.join(PREVIEW, s["id"] + ".html")
        with open(path, "w") as f:
            f.write(render_slide_page(s))
        written.append(path)
    deck_path = os.path.join(OUT, "deck-starter.html")
    with open(deck_path, "w") as f:
        f.write(render_deck())
    written.append(deck_path)
    demo_path = os.path.join(OUT, "demo-exponential-entrepreneur.html")
    with open(demo_path, "w") as f:
        f.write(render_demo())
    written.append(demo_path)
    proofs_path = os.path.join(OUT, "demo-strategy-proofs.html")
    with open(proofs_path, "w") as f:
        f.write(render_strategy_proofs())
    written.append(proofs_path)
    # self-maintaining registry: record which decks use each case
    reg_path = os.path.join(DATA, "case-registry.json")
    reg = json.load(open(reg_path))
    deck_usage = {
        "deck-starter.html": [by_id[sid] for sid in DECK_ORDER],
        "demo-exponential-entrepreneur.html": DEMO_SLIDES,
        "demo-strategy-proofs.html": STRATEGY_PROOF_SLIDES,
    }
    for c in reg["cases"]:
        for deck, slides in deck_usage.items():
            used = any(c["id"] in s.get("cases", []) for s in slides)
            if used and deck not in c["used_in"]:
                c["used_in"].append(deck)
    json.dump(reg, open(reg_path, "w"), indent=1)
    for p in written:
        print("wrote", os.path.relpath(p, OUT))


if __name__ == "__main__":
    main()
