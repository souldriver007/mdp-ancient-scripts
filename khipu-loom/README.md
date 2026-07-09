# The Khipu Loom

**Hold, weave, and tie Inca knotted-string records — in your browser, then with your hands.**

**Live:** https://souldriver007.github.io/mdp-ancient-scripts/khipu-loom/
Deep-link any khipu by museum id, e.g. `…/khipu-loom/#UR035`

Companion app to MDP Papers III & IV:
- Paper III — *Reconstructing the 3D Tactile Grammar of the Inca Khipu*. DOI: [10.17613/c97d4-pgs78](https://doi.org/10.17613/c97d4-pgs78)
- Paper IV — *Dual Systems, Redundant Channels, and the Imperial Data Network of the Inca Khipu*. DOI: [10.17613/2d7r8-26m93](https://doi.org/10.17613/2d7r8-26m93)

Sister app: [The Indus Decoder](../paper-v-indus/decoder/) (Paper V).

## Three acts

1. **HOLD A REAL ONE** — rotate real museum khipu in 3D from cord-level data: colours, knot clusters, decimal values decoded live, summation audits, System A/B classification. Every cord carries a persistent value tag; hover for the full reading; the receipt printer prints the document.
2. **WEAVE YOUR OWN** — compose a complete, valid administrative document: named sections, subtotal and grand-total cords (both attested conventions), a header cord where System A demands one, and paragraph punctuation inserted automatically in the channel your medium dictates — colour cords on polychrome cotton, S-twist dividers on monochrome camelid. Flip the medium and watch your formatting migrate channels: the **Redundant Channel Principle**, fault-tolerant encoding five hundred years before Shannon. Sign it with a canuto seal.
3. **TIE IT FOR REAL** — print the knot-by-knot pattern sheet and tie your document with real cord. The khipu is the only script on Earth that is read by touch and fully reproducible by hand — a blind reader engages it exactly as its original keepers did.

## What is decoded, honestly

**Structure and numbers, not words.** Decimal knot values are established scholarship, verified here against the corpus (923/923 cords). The Dual-System fibre rule, summation architecture, header conventions, canuto authentication seals, and the twin punctuation channels are validated findings of Papers III–IV. **Colour semantics are not decoded** — colour meanings were each keeper's own convention and died with them. Any colour labels you attach in Weave mode are *your* key, marked as such everywhere they appear.

## Build & verify

```
python build_loom_data.py     # regenerates loom_data.js from the khipu database (path documented in the script)
python parity_check.py        # 5 test batteries: round-trip 0–9999, corpus ground truth 923/923,
                              # optional Node cross-check, fibre rule, full document-composition round-trip
```

Then open `index.html` in any browser — works from `file://`, no server, no build step. Three.js is vendored in `lib/`.

## Files

| File | What |
|---|---|
| `index.html` | The whole app — single file, no build tooling |
| `loom_data.js` | Generated corpus export (committed so GitHub Pages can serve the app; derives from the Open Khipu Repository, DOI 10.5281/zenodo.18025748) |
| `build_loom_data.py` | Glass Box exporter — stdlib only, deterministic, read-only |
| `knot_engine.js` | Standalone knot engine (the same logic is inlined in the app; this copy is the Node cross-check target) |
| `parity_check.py` | Five-battery verification harness |
| `BUILD_CHECKPOINTS.md`, `CP8_SPEC.md` | Build provenance — checkpointed sessions and the full CP-8 specification |

## Data provenance

Cord-level data derives from the **Open Khipu Repository** (Harvard Khipu Field Guide lineage), DOI: 10.5281/zenodo.18025748, used with attribution under its open terms. Analysis layer (system classification, summation verification, punctuation channels, canuto identification): SoulDriver Research, reproducible from the released code.

## Citation

Sharman, A. (2026). *Metrological Domain Profiling IV: Dual Systems, Redundant Channels, and the Imperial Data Network of the Inca Khipu.* SoulDriver Research. DOI: [10.17613/2d7r8-26m93](https://doi.org/10.17613/2d7r8-26m93).

## Licence

Code: MIT (repository root LICENSE). Data: see Data provenance; corpus files carry their upstream terms.
