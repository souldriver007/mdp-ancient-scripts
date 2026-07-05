# MDP Paper V — The Indus Operating System
### A Functional Decipherment of the Indus Valley Administrative Protocol
**Adrian Sharman / SoulDriver Research** — souldriver.com.au
*Metrological Domain Profiling series, Paper V*

---

## What this is

The complete Glass Box release for MDP Paper V: the paper, the database, all 32 analysis scripts, their expected outputs, and the full 161-finding ledger with its 33-entry falsification registry.

**Headline result:** a four-rule record grammar derived from the Indus corpus parses **78.8% ± 1.9%** of held-out inscriptions against a shuffled-order null of **27.1% ± 2.2%** (17.8σ) — and, frozen, parses **80.3% vs 38.2%** on 959 inscriptions from an independently compiled corpus it never saw. The Indus script is a two-channel administrative protocol: icon = WHO, signs = WHAT/HOW MUCH. Table 2 of the paper is a one-page specification from which a reader can compose a well-formed Indus document.

## Reproduce everything (one command)

```
python run_all.py
```

Requirements: Python 3.8+. **Standard library only — no pip installs.** Runtime: minutes on a laptop. Every script is deterministic (seed 42) and read-only against `data/indus.db`; `run_all.py` re-runs each one and verifies its output byte-for-byte against the committed reference in `reference_reports/`. ALL PASS means every number in the paper just reproduced on your machine.

The out-of-corpus validation scripts fetch the *lipi* expansion corpus on first run via `data/fetch_lipi_corpus.py` (hash-verified; see Data provenance).

## Contents

| Path | What |
|---|---|
| `PAPER_V_Sharman_2026.md` | The paper (v1.0; PDF: `MDP_Paper_V_Sharman_2026.pdf`) |
| `SUPPLEMENTARY_S1_Findings_Audit.md` | **The findings ledger**: all 161 findings, the corrections table, the falsification registry, graph node cross-references |
| `run_all.py` | One-command reproduction + verification |
| `decoder/` | **The Indus Decoder** — interactive web app: all 2,543 documents decoded live by the paper's grammar, plus a "write your own" mode. Live at https://souldriver007.github.io/mdp-ancient-scripts/paper-v-indus/decoder/ |
| `data/indus.db` | 2,543 inscribed objects, 11,280 sign tokens (ICIT lineage) |
| `data/fetch_lipi_corpus.py` | Hash-verified downloader for the expansion corpus (not committed; see provenance) |
| `scripts/` | All analysis scripts, stdlib-only, seeded |
| `reference_reports/` | Expected output of every script (the verification targets) |

## Where the findings are

Not here — in `SUPPLEMENTARY_S1_Findings_Audit.md`. The paper's Appendix A maps every claim in the text to its finding ID and script; S1 holds the full ledger. Appendix B of the paper summarises the falsification registry — the 33 hypotheses this project killed, including three of its own earlier headline figures, retained in full per the Glass Box commitment.

## Data provenance

`indus.db` derives from the ICIT lineage (Wells & Fuls), CISI-concordant. The expansion corpus derives from the yajnadevam/lipi compilation and is fetched, not committed, pending licence confirmation; the fetch script pins content hashes so every user gets the identical bytes analysed in the paper. Sign identifiers are ICIT numeric IDs with a G-prefix.

## Series

Paper I (proto-cuneiform, Proto-Elamite, Indus first pass): DOI 10.17613/mmjdt-ba806. Paper II (Aegean trilogy + khipu): DOI 10.17613/q536f-0wa13. Paper III (khipu 3D grammar): DOI 10.17613/c97d4-pgs78. Paper IV (khipu dual systems): DOI 10.17613/2d7r8-26m93.

## Citation

Sharman, A. (2026). *The Indus Operating System: A Functional Decipherment of the Indus Valley Administrative Protocol.* MDP Paper V. SoulDriver Research. DOI: [10.17613/3ez9b-r6a76](https://doi.org/10.17613/3ez9b-r6a76).

Plain-language companion: DOI [10.17613/72c1s-qjs80](https://doi.org/10.17613/72c1s-qjs80).

## Licence

Code: MIT (repository root LICENSE). Data: see Data provenance; database and corpus files carry their upstream terms.
