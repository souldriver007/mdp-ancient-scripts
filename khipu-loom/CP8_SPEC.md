# CP-8 SPEC — WRITE THE FULL DOCUMENT + DE-GUESS THE LOOM
### Khipu Loom, build phase 2 · for Opus bulk build · Fable retains final polish
### Vision node: kg_mr7sdlaq_d0c63dfa · Build spec v1.0 and CP-1..CP-7 remain binding
### New research basis (all banked, cite in code comments): Redundant Channel Principle (kg_mr2r2qad_2912bb59, 0.95), colour-matrix formatting (kg_mr2ynu6h_0892e725), Santa/canuto audit F25 (kg_mr36u2nw_2cfe1941), first-cord header taxonomy (kg_mr2r3bzh_42df8702)

---

## WHY (one paragraph for orientation)

The Loom currently proves numbers. Paper IV validated an entire *document grammar*: signature (canuto), document type (fibre), header convention (per system), paragraph punctuation (colour channel OR twist channel — the Redundant Channel Principle), content (decimal values), arithmetic (sum cords), checksum (round-trip). CP-8 makes the Weave tab compose ALL of it, and wraps the whole app in a guidance layer so a first-time visitor is never guessing. Positioning line for all copy: **"You can't write a love letter on a khipu. You can write an annual report a Cusco warehouse would have accepted."**

---

## PART A — WRITE THE FULL DOCUMENT (Weave tab becomes a document composer)

### A1. Sections (the headline feature — teaches the Redundant Channel Principle)
- User can add named sections (max 5), each holding 1–6 value cords. Section names are the USER'S labels.
- On render, the app inserts real punctuation between sections, in the channel the chosen medium dictates:
  - **Polychrome cotton (System A):** a zero-value divider cord in a reserved marker colour (use HB-style contrast colour) between sections — per the Ica/Pisco/Pachacamac colour-matrix convention.
  - **Monochrome camelid (System B):** an S-twist divider cord (visually distinct twist striping) between sections — per the twist-punctuation convention.
- **The teaching moment (must-have):** a "media switch" control. When the user flips cotton↔camelid, the SAME document re-renders and the punctuation visibly migrates channels (colour cords disappear, twist dividers appear). One-line explainer fires: *"Same document, different medium — the formatting moved channels. The Inca built fault-tolerant encoding 500 years before Shannon."*
- Receipt: sections print as annotated blocks: `── SECTION: <user label> ──` with a footnote `labels are YOUR key — the khipu encodes the structure; the words were always in the keeper's head`.

### A2. Sum cords & totals (arithmetic architecture)
- Per-section toggle: "add subtotal cord" → appends a cord whose value = section sum. Convention selector: FIRST-CORD or LAST-CORD sum (default LAST; both attested in the 62 verified groups).
- Document-level toggle: "grand total cord".
- Receipt runs the live audit exactly like Hold mode: `cluster n: a + b + c = S ✓` lines; stamp only says VERIFIED when every declared sum checks.
- Tying sheet includes the sum cords with a marginal note "(this cord is your checksum — a reader can audit you)".

### A3. Header convention (per system)
- System A document: offer "add header cord" — a macro-summary first cord carrying the grand total in a distinct colour (the 5.7× header effect). Explainer: *"State copies open with a summary — the filing label."*
- System B document: header control is ABSENT, replaced by a line: *"No header needed — on camelid fibre, the material itself is the institutional signature. The medium authenticates; the first cord records."*

### A4. SIGN IT — the canuto seal
- Toggle on any woven document: renders a canuto — a short wrapped band of contrasting camelid-coloured thread around a doubled-cord bundle adjacent to the primary cord (visual: 4–6 thin stacked tori or a striped cylinder segment; keep geometry cheap).
- Receipt line: `AUTHENTICATION: canuto seal present`. Explainer: *"Canutos are wrapped-thread seals — the validated authentication mark found on documents that travelled between sites. This is you signing your work."*
- Tying sheet gains a final step: wrap instructions (length of thread, 8–12 wraps, position).

### A5. YOUR COLOUR KEY (personal legend — the honest answer to "colour alphabet")
- In Weave: each cord/section colour gets an optional user label (text input, e.g. "red = family"). 
- Legend block prints on receipt AND tying sheet: `YOUR KEY (yours alone): …`
- Mandatory explainer, verbatim or close: *"Colour meanings were each keeper's own convention — never standardised, never written down. You've just done what every khipukamayuq did. When you put this down, your key goes with you — which is exactly why, five hundred years later, nobody can read theirs."*
- HARD RULE: the app never suggests, autofills, or implies any historical colour meaning. User labels are visually tagged "your key" everywhere they appear.

---

## PART B — DE-GUESS THE LOOM (guidance layer)

### B1. First-run guided tour
- 5 dismissable steps anchored to real elements: (1) gallery card → "these are real objects", (2) the 3D cord hover → "hover to decode", (3) VALUES toggle, (4) receipt → "the printout is the reading", (5) WEAVE tab → "now write your own".
- Plain JS positioning; store `loom_tour_done` in localStorage (this is a standalone site, allowed) with try/catch fallback to always-show.
- "?" button in header replays the tour.

### B2. HOW TO READ A KHIPU — the knot legend (must-have)
- Persistent button on the viewer ("HOW TO READ"). Opens a panel with three small inline SVG diagrams + one line each:
  - single overhand knots, upper bands = tens / hundreds / thousands (count them)
  - long knot, lower band = units 2–9 (count the TURNS)
  - figure-eight = exactly one
  - plus: "read top→bottom on each cord, then cords left→right; gaps and colour-blocks are paragraph breaks; a sum cord audits its cluster"
- Same three SVGs are reused in the Act 3 tying sheet (already spec'd) — build once.

### B3. Tooltips everywhere (title + tap-friendly)
- System A/B badges → one-line definitions. VERIFIED badge → "its internal sums check out". Fibre selector → the schema rule. Twist mention → redundant channel one-liner. Canuto → seal definition. Museum id → "catalogue number in the Open Khipu Repository".
- Implementation: a single `tip(el, text)` helper adding both `title` and a tap-toggled bubble (mobile has no hover).

### B4. Story cards (per showcase khipu)
- Exporter (build_loom_data.py) adds a `story` field per showcase khipu: 1–2 sentences, generated from data (provenance, system, cord count, verified sums, anything notable like canutos or a 5-colour cycle). Template-based, no hand-written claims beyond banked findings.
- Gallery card gains the story line; receipt header quotes it.

### B5. Per-cord band guide on hover
- When a cord is hovered/selected, draw four faint tick lines with tiny labels (1000s/100s/10s/units) at THAT cord's band fractions. Per-cord only — global guides would lie, because band position is relative to each cord's length. Remove on unhover.

### B6. READING DRILL (stretch, classroom gold)
- Button: "TEST ME". App hides value sprites, picks 3 random valued cords one at a time, user types the value reading the knots, instant ✓/✗ with the correct decode shown on the receipt. Score line at the end: "you read 3/3 cords — you are now literate in the only script on Earth read by touch."
- Keep it 60 lines; it reuses decodeCord and the sprite toggle.

### B7. Copy pass on all three explainer surfaces
- WHAT-AM-I-LOOKING-AT: split into HOLD / WEAVE / TIE contextual versions (the details block content swaps with the active tab).
- Every empty state instructs the next click. No panel may render with zero guidance text.

---

## GUARDRAILS (restated, binding)
1. Structure and numbers, not words — unchanged. Section names and colour labels are USER keys, visually marked as such, never presented as decipherment.
2. Twist and colour are encodable as PUNCTUATION (validated formatting channels), never as phonetics.
3. All new claims in explainers must trace to a banked finding; cite node ids in HTML comments beside the copy.
4. No new dependencies. Single-file index.html stays single-file. localStorage only for tour state, with fallback.
5. Parity harness must still pass untouched; if A2 adds encode paths, extend parity_check.py to cover sum-cord composition (round-trip the whole document).

## ACCEPTANCE (CP-8 done means)
- [ ] A polychrome 3-section document with subtotals, grand total, header, canuto and colour key renders, prints a fully annotated receipt, and produces a complete tying sheet
- [ ] Flipping media migrates punctuation channels live, with explainer
- [ ] Tour runs once, replays via "?", never traps the user
- [ ] HOW TO READ panel opens from both tabs; drill mode decodes correctly (if built)
- [ ] Every badge/control has a tooltip; no zero-guidance surfaces
- [ ] parity_check.py extended and green; existing 923/923 untouched
- [ ] BUILD_CHECKPOINTS.md session row added; changelog node banked → connect to kg_mr7sdlaq_d0c63dfa

## DIVISION
**Opus:** everything above. Ship functional, leave TODO(polish) comments rather than half-polishing copy.
**Fable (after):** microcopy voice pass, tour pacing, drill difficulty, a11y (keyboard cord navigation, aria, focus order), any 3D beauty passes.
