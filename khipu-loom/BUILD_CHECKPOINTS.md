# KHIPU LOOM — Build Checkpoints
### Working directory: `Latest_MDP_research/khipu_interactive/`
### Spec: `KHIPU_LOOM_Build_Spec.md` + `CP8_SPEC.md`
### Vision node: `kg_mr7sdlaq_d0c63dfa`

---

## CP-0 through CP-7: COMPLETE (see session log)

## CP-8: WRITE THE FULL DOCUMENT + DE-GUESS THE LOOM — ✅ COMPLETE (S03 Opus build + S04 Fable verification/graft)

All Part A (A1–A5) and Part B (B1–B7) features verified present in index.html by marker audit.
CP-8d parity extension written in S04 — test [5] document composition round-trip, 200 random docs, PASS.
Outstanding for Adrian's browser pass: visual acceptance items (tour flow, media-switch explainer, drill).

### CP-8a: Exporter update (B4 story cards)
- [ ] Add template-based `story` field per showcase khipu in build_loom_data.py
- [ ] Rebuild loom_data.js

### CP-8b: Part A — Document Composer
- [ ] A1: Sections (1-5 named, 1-6 cords each) with punctuation
  - [ ] Polychrome cotton: zero-value HB divider cord between sections
  - [ ] Monochrome camelid: S-twist divider cord between sections
  - [ ] Media switch control with live channel migration + explainer
- [ ] A2: Sum cords & totals
  - [ ] Per-section subtotal toggle (FIRST or LAST convention)
  - [ ] Grand total cord toggle
  - [ ] Live audit in receipt matching Hold mode format
- [ ] A3: Header convention
  - [ ] System A: header cord option (grand total, distinct colour)
  - [ ] System B: no header, material-is-signature explainer
- [ ] A4: Canuto seal
  - [ ] Toggle on any document, receipt line, tying instructions
  - [ ] 3D geometry (stacked tori or striped cylinder, cheap)
- [ ] A5: User colour key
  - [ ] Per-cord/section colour label inputs
  - [ ] Legend block on receipt + tying sheet
  - [ ] Mandatory "your key goes with you" explainer
  - [ ] HARD RULE: never suggest historical colour meanings

### CP-8c: Part B — Guidance Layer
- [ ] B1: First-run tour (5 steps, localStorage with fallback, ? replay)
- [ ] B2: HOW TO READ panel (3 SVG knot diagrams, reusable in tying sheet)
- [ ] B3: Tooltips (tip() helper, title + tap bubble)
- [ ] B4: Story cards on gallery + receipt (requires exporter update)
- [ ] B5: Per-cord band guide on hover (4 tick lines at band fractions)
- [ ] B6: Reading drill — stretch (TEST ME button, 3 random cords)
- [ ] B7: Copy pass (contextual WHAT-AM-I-LOOKING-AT, no zero-guidance surfaces)

### CP-8d: Parity extension
- [ ] Extend parity_check.py for document composition round-trip
- [ ] Existing 923/923 untouched

### Acceptance
- [ ] 3-section polychrome doc with subtotals, grand total, header, canuto, colour key renders + prints
- [ ] Media switch migrates punctuation live with explainer
- [ ] Tour runs once, replays via ?, never traps
- [ ] HOW TO READ opens from both tabs
- [ ] Every badge/control has tooltip; no zero-guidance surfaces
- [ ] parity_check.py extended and green

### Research nodes (cite in HTML comments)
- Redundant Channel Principle: kg_mr2r2qad_2912bb59 (0.95)
- Colour-matrix formatting: kg_mr2ynu6h_0892e725
- Santa/canuto audit F25: kg_mr36u2nw_2cfe1941
- First-cord header taxonomy: kg_mr2r3bzh_42df8702

---

## Session Log

| Session | Date | Checkpoint | Notes |
|---------|------|------------|-------|
| S01 | 2026-07-06 | CP-0 → CP-2 | Scaffold, exporter, knot engine, parity. All green. |
| S02 | 2026-07-06 | CP-3–CP-6 | index.html (632 lines), Three.js r128 vendored, Acts 1-3 functional |
| S03 | 2026-07-07 | CP-8 | Full document composer + guidance layer (Opus). All A/B features in. |
| S04 | 2026-07-07 | CP-8 close + readability re-graft (Fable) | Opus's CP-8 rebuilt the render layer from the pre-polish base, silently dropping the S03 readability fixes — re-grafted: fitCamera auto-fit, thick cords/contrast knots, persistent value sprites (¶ dividers, Σ sum cords, ▣ header) with VALUES toggle, receipt↔​3D flash/scroll sync, null-safe rows. NEW: weave→​3D bridge — composed documents now RENDER on the loom (previously receipt-only), incl. 3D canuto seal (6 wrapped tori). CP-8d parity extension written and green (5/5, 923/923 untouched). Stubs archived to _archive/. Syntax node-verified. |
