# MDP Paper V — The Indus Operating System
### A Functional Decipherment of the Indus Valley Administrative Protocol
**Adrian Sharman / SoulDriver Research** — souldriver.com.au
*Metrological Domain Profiling series, Paper V*

---

## What this is

The complete Glass Box release for MDP Paper V: the paper, the database, all 36 analysis scripts and the figure generator, their expected outputs, and the full 161-finding ledger with its 34-entry falsification registry.

**Headline result:** a four-rule record grammar derived from the Indus corpus parses **78.8% ± 1.9%** of held-out inscriptions against a shuffled-order null of **27.1% ± 2.2%** — and, frozen, parses **80.3% vs 38.2%** on 959 inscriptions from an independently compiled corpus it never saw. Measured against a graded ladder of null models (v2.0, §5.1a), those four rules prove to be a compact and legible specification of the protocol's **end-conditioned first-order structure** — a bigram chain that also knows how documents terminate reproduces the corpus's grammaticality in full. That is the expected profile of a rigid administrative form and not of prose, and it is evidence for the paper's thesis rather than against it. The Indus script is a two-channel administrative protocol: icon = WHO, signs = WHAT/HOW MUCH. Table 2 of the paper is a one-page specification from which a reader can compose a well-formed Indus document.

## v2.0 — what changed and why

Version 2.0 (9 August 2026) is a corrective revision, not a rewrite. Version 1.0 remains retrievable in the versioned deposit and is not silently superseded.

**What changed.** v1.0 reported the record-grammar validation against a single null: a within-document order shuffle. That null cannot distinguish real grammatical structure from the corpus's own low-order statistics, because the sign classes are *defined* by positional marginals and shuffling destroys exactly those marginals. Re-measured against a ladder of progressively better-informed nulls, an end-conditioned first-order chain parses **82.9%** against the corpus's own 79.2% in-corpus, and **88.0%** against 80.3% out-of-corpus. The claim that R1–R4 encode structure beyond first-order transition statistics is therefore **killed**, and is entered in the falsification registry as entry 32. The +51.6 gap is demoted to the weakest rung of the ladder and the sigma framing is withdrawn.

**What did not change.** The parse rates themselves, the out-of-corpus replication, the derivation controls, and the entire non-grammar half of the paper — entropy signatures, the G2 covariance result, batch production, the Harappa trench geography — are untouched.

**What was added.** A new positive result: the class sequences carry demonstrable **second-order dependence** (G² = 710.8) that survives site stratification and that the four rules do not capture. Two new limitations are also stated: rule selection was not blind to the corpus (§6.3(v)), and a suggestive but unestablished long-document effect is registered rather than claimed (§6.3(vi)).

We publish the counter-result because finding your own strongest objection before a reviewer does is what the Glass Box protocol is for. The same pattern occurred at v1.0 with the IF66 peripheral-entropy correction: one leg died, a different and more interesting effect survived on separate evidence.

## Reproduce everything (one command)

```
python run_all.py
```

Requirements: Python 3.8+. **Standard library only — no pip installs.** Runtime: minutes on a laptop. Every script is deterministic (seed 42) and read-only against `data/indus.db`; `run_all.py` re-runs each one and verifies its output byte-for-byte against the committed reference in `reference_reports/`. ALL PASS means every number in the paper just reproduced on your machine.

The out-of-corpus validation scripts fetch the *lipi* expansion corpus on first run via `data/fetch_lipi_corpus.py` (hash-verified; see Data provenance).

The same command regenerates every figure in the paper into `figures/`. The figures are plain SVG written by stdlib Python — no plotting library — so the no-dependencies guarantee covers them too, and no figure in the paper is a hand-made artefact that could drift from the data behind it.

## Contents

| Path | What |
|---|---|
| `PAPER_V_Sharman_2026.md` | The paper (v2.0; PDF: `MDP_Paper_V_Sharman_2026.pdf`) |
| `SUPPLEMENTARY_S1_Findings_Audit.md` | **The findings ledger**: all 161 findings, the corrections table, the falsification registry, graph node cross-references |
| `run_all.py` | One-command reproduction + verification |
| `decoder/` | **The Indus Decoder** — interactive web app: all 2,543 documents decoded live by the paper's grammar, plus a "write your own" mode. Live at https://souldriver007.github.io/mdp-ancient-scripts/paper-v-indus/decoder/ |
| `data/indus.db` | 2,543 inscribed objects, 11,280 sign tokens (ICIT lineage) |
| `data/fetch_lipi_corpus.py` | Hash-verified downloader for the expansion corpus (not committed; see provenance) |
| `scripts/` | All analysis scripts, stdlib-only, seeded |
| `figures/` | Figures 1–5 as SVG, regenerated by `scripts/make_figures.py`. Figures 4 and 5 are computed from `indus.db` and the expansion corpus, not transcribed from the text — they reproduce or fail with everything else |
| `reference_reports/` | Expected output of every script (the verification targets) |

## Where the findings are

Not here — in `SUPPLEMENTARY_S1_Findings_Audit.md`. The paper's Appendix A maps every claim in the text to its finding ID and script; S1 holds the full ledger. Appendix B of the paper summarises the falsification registry — the 34 hypotheses this project killed, including four of its own earlier headline figures, retained in full per the Glass Box commitment.

## Data provenance

`indus.db` derives from the ICIT lineage (Wells & Fuls), CISI-concordant. The expansion corpus derives from the yajnadevam/lipi compilation and is fetched, not committed, pending licence confirmation; the fetch script pins content hashes so every user gets the identical bytes analysed in the paper. Sign identifiers are ICIT numeric IDs with a G-prefix.

## Series

Paper I (proto-cuneiform, Proto-Elamite, Indus first pass): DOI 10.17613/mmjdt-ba806. Paper II (Aegean trilogy + khipu): DOI 10.17613/q536f-0wa13. Paper III (khipu 3D grammar): DOI 10.17613/c97d4-pgs78. Paper IV (khipu dual systems): DOI 10.17613/2d7r8-26m93.

## Citation

Sharman, A. (2026). *The Indus Operating System: A Functional Decipherment of the Indus Valley Administrative Protocol.* MDP Paper V, version 2.0. SoulDriver Research. DOI: [10.17613/fjpny-00670](https://doi.org/10.17613/fjpny-00670).

Version 1.0 (4 July 2026) is separately deposited and remains permanently retrievable at DOI [10.17613/3ez9b-r6a76](https://doi.org/10.17613/3ez9b-r6a76). Cite v2.0 unless you specifically mean the superseded validation framing; see "v2.0 — what changed and why" above.

Plain-language companion: DOI [10.17613/72c1s-qjs80](https://doi.org/10.17613/72c1s-qjs80). **Note:** the companion currently reflects Paper V v1.0 and still leads with the shuffle-null headline; it will be revised to match v2.0.

## Licence

Code: MIT (repository root LICENSE). Data: see Data provenance; database and corpus files carry their upstream terms.
