# MDP Paper V — Indus Script Findings Audit
## KARP MDP Research Programme | Adrian Sharman / SoulDriver Research
### 161 Findings (WF1–WF10 + IF1–IF161, plus b-series validations) | 4 July 2026 rev. 2; revised 9 August 2026 rev. 3 for Paper V v2.0 — Cross-checked against KARP Indus Graph
### STATUS: adversarially audited (8/10), kill-tested, out-of-corpus validated, null-ladder characterised (IF162–IF164) — one v1.0 claim killed at v2.0, see registry entry 32. Open items: IF155b (Mahadevan M77 cross-check), which Paper V §6.3(v) now identifies as the fix for rule-selection leakage

> **Document structure note (rev. 2).** This ledger is layered by design. Sections 1–8 are the original audit, compiled at the 150-finding mark and preserved verbatim per the Glass Box commitment — including figures that were subsequently corrected. Sections 9–15 record everything after: the adversarial audit and its corrections (§9.1 **supersedes** any conflicting figure in §§1–8), the kill-test and integrity batteries (IF151–IF160), and the expansion-corpus validation series (IF161 + b-series). When in doubt, later sections override earlier ones, and §15's assembly rules are binding for Paper V.

---

## 1. CORPUS PROFILE

| Metric | Value |
|--------|-------|
| Total objects | 2,543 |
| Inscribed objects | 2,543 |
| Total sign tokens | 11,280 |
| Unique signs used | 592 |
| Sign definitions | 700 |
| Sites | 52 (12 with inscriptions) |
| Mean inscription length | ~4.4 signs |
| Max inscription length | 19 signs |
| Objects with dimensions | 835 |
| Objects with iconography | 1,622 |
| Objects without iconography | 921 |
| Glyph similarity pairs | 69 (51 attested in corpus) |
| Unknown-provenance seals | 514 (verified IF130 — absent from `seal` table entirely, not NULL site_name) |

---

## 2. FINDINGS LEDGER

### A. WONDER SESSION (WF1–WF10)

| ID | Category | Summary | Status |
|----|----------|---------|--------|
| WF1 | Matched pair | G740→G48→G2→G817 spans Mohenjo-daro seal + 10 Lothal clay tags | Candidate |
| WF2 | Docket template | G740→[X]→G2→G817 is a form with one variable field; 8-member commodity class | Confirmed |
| WF3 | Monte Carlo | 274 cross-site 3-grams (2.99x), 78 cross-site 4-grams (26x), p=0.001 | Confirmed |
| WF4 | Frame mining | 52 productive frames; biggest G400→G740→[X] with 14 fillers, 41 seals | Confirmed |
| WF5 | Entropy preservation | Steatite H=6.781 vs Clay H=6.149, ratio 0.907 | Confirmed |
| WF6 | Directional topology | Mohenjo-daro net +28 sender; G741→G60→G920 spans 5 sites, 26 seals | Confirmed |
| WF7 | Consortium marker | G347 at 597x enrichment on Mult objects; candidate "joint/consortium" gloss | Confirmed |
| WF8 | Copper register | Copper flips to G3/G1/G5 dominant (G2 crashes to 7%); separate accounting genre | Confirmed |
| WF9 | Allograph shift | 59% site shift, 71% animal shift on tick/dot variants; G465 cleanest | Suggestive → **Promoted to Confirmed by IF84** |
| WF10 | Monster falsification | 0/35 monsters contain multi-animal bigrams | Confirmed falsification |

### B. FUNCTIONAL ONTOLOGY (IF1–IF18)

| ID | Summary | Status |
|----|---------|--------|
| IF1 | 15 animal departments mapped with distinct sign vocabularies; 108 semantic locks | Confirmed |
| IF2 | G845 bridge between Hare and Anthropomorphic departments | Confirmed |
| IF3 | Cros/Swastika closing formula G590→G645→G104 | Confirmed |
| IF4 | G400 as departmental header sign | Confirmed |
| IF11 | Fish = Harappa's livestock-class dept, not Hare equivalent | Confirmed |
| IF13 | G104 = universal closer, department-locked to Cros | Confirmed |
| IF14 | Tale of Two Cities: Harappa = livestock/G400, Mohenjo-daro = specialist | Confirmed |
| IF18 | G400 two-tier hierarchy validated; Hare 0% G400 | Confirmed |

### C. STRUCTURAL GRID & DEEP DIVE (IF46–IF54)

| ID | Summary | Status |
|----|---------|--------|
| IF46 | 34 clay co-signatures; duplicated Scene formula at Mohenjo-daro | Confirmed |
| IF47 | 95 clerk-count groups, 356 objects; copper batch production dominant | Confirmed |
| IF48 | Faience small-denomination shift: 3/8 commodities shift downward | Confirmed → **replicated on 3 individual commodities by IF141** |
| IF49 | G400 header invariance: 90.7% R/L vs 90.5% L/R | Confirmed |
| IF50 | Double falsification of summary ledger (unigram + bigram) | Confirmed falsification |
| IF51 | Elephant G1-prefix denomination is UNIQUE among 22 copper batches | Confirmed |
| IF52 | G740 tab-key model FALSIFIED; only 2/35 monsters have multi-G740 | Confirmed falsification |
| IF53 | 5 ghost-department signs (G711 26x, G777 13x, G472 10.8x); 3 exclusive | Confirmed |
| IF54 | Site-Material Matrix: Mohenjo-daro +1.01 signs vs Harappa in steatite | Confirmed |

### D. OLIGARCHY BATTERY (IF55–IF58)

| ID | Summary | Status |
|----|---------|--------|
| IF55 | Corpus H2=3.743 bits (admin range); longer texts MORE formulaic (7+: H2=2.993) | Confirmed |
| IF56 | Mohenjo-daro = the Mint (29 masters, 93 objects, 59.6% of single-site duplicates) | Confirmed |
| IF57 | 27 universal-constant trigrams at 4+ sites; G2→G817 spans 8 sites | Confirmed |
| IF58 | Batch ratios: GCD=1; Othr dominates copper with 36 objects across 5 batches | Confirmed |

### E. AUDIT BATTERY (IF59–IF63)

| ID | Summary | Status |
|----|---------|--------|
| IF59 | G711 perfectly stroke-zero (0/12); audit stamp strips quantity from chain | Confirmed |
| IF60 | Monsters H2=1.338 vs Dockets H2=3.333; delta -1.995 bits = DEEPER CODE | Confirmed |
| IF61 | 6 penny signs on 13 single-sign copper objects; 4 copper-exclusive | Confirmed → **refined by IF92/IF102** |
| IF62 | Hare = heaviest dept (weight 12.00); corpus average 1.19 | Confirmed |
| IF63 | Chanhujo-daro diversity 0.3946 (4.5x Mohenjo-daro); specialist craft site | Confirmed |

### F. PHASE 6 (IF64–IF65)

| ID | Summary | Status |
|----|---------|--------|
| IF64 | Othr = ICIT cataloguing bin, not a department; 28-copy G740→G752→G615→G503 | Confirmed → **copy count corrected to 29 by IF99; 87.5% site-concentration confirmed by IF127** |
| IF65 | G741→G60→G920 = universal terminal closer (100% terminal, 23 unique predecessors) | Confirmed |

### G. POLITICAL ECONOMY (IF66–IF69)

| ID | Summary | Status |
|----|---------|--------|
| IF66 | Peripheral H2=2.314 vs Hub H2=3.559; periphery MORE formulaic (INVERTED) | Confirmed (inverted falsification) |
| IF67 | Volumetric metrology: ρ=-0.1283; seal size independent of numerals | Confirmed falsification |
| IF68 | Sacred metrology: same G2 modal for ritual (66.7%) and trade (67.0%) | Confirmed falsification |
| IF69 | Othr geometric bank: 4.01x enrichment in G600-G700 range | Confirmed |

### H. COMBINED BATTERY (IF70–IF74)

| ID | Summary | Status |
|----|---------|--------|
| IF70 | Token script exclusivity FALSIFIED; G752/G615/G503 appear on steatite+icon | Confirmed falsification |
| IF71 | Monster glue FALSIFIED; 19% 3-gram overlap BUT 60% head-match = header+extension | Confirmed falsification |
| IF72 | Imperial closer peaks at Chanhujo-daro (1.88x); depleted at Harappa (0.45x) | Confirmed → **extended by IF116** |
| IF73 | Nausharo: 17 unique inscriptions, 49-sign vocabulary, restricted-alphabet outpost | Confirmed → **explained by IF118** |
| IF74 | G2 = settlement unit; 55.9% precede a closer; G2→G817 = "quantity 2, TOTAL" | Confirmed |

### I. PUSH-90 BATTERY (IF75–IF80)

| ID | Summary | Status |
|----|---------|--------|
| IF75 | Three closers NOT interchangeable: G817=Elephant closer (67%), G820=Rhinoceros-favouring, G861=general. Three document classes | Confirmed → **NOT a physical-medium distinction (IF133): all three show near-identical object-type profiles** |
| IF76 | Rhinoceros 11-gram: 11 copies of the longest duplicate formula, all Rhinoceros, Harappa 8 + Unknown 3, mostly clay | Confirmed |
| IF77 | G700 vs G740: two parallel header systems, 0.2% co-occurrence. G700=Harappa audit header, G740=Mohenjo-daro commerce header | Confirmed |
| IF78 | Unicorn Default: 29 copies of G520→G240→G2→G405→G501, second complete template system, zero overlap with G740 system | Confirmed |
| IF79 | Completeness validated: all 2,543 inscriptions marked complete; entropy calcs free of fragment noise | Confirmed |
| IF80 | Positional grammar: three-zone architecture (20 first-dominant, 23 last-dominant, 53 medial-dominant signs) | Confirmed |

### J. CENTENARY BATTERY (IF81–IF90) — 100 FINDINGS

| ID | Summary | Status |
|----|---------|--------|
| IF81 | Checksum FALSIFIED: only 1/45 inscriptions (2.2%) show stroke-sum balance before closer; below chance | Confirmed falsification |
| IF82 | Header-medial locking: G711 389x enriched under G700 vs G740; 98 signs G740-exclusive. Two header vocabularies confirmed | Confirmed |
| IF83 | G347 consortium locked: 8/9 occurrences are one identical Harappa formula (G90→G740→G176→G741→G347), all Mult | Confirmed |
| IF84 | Allograph shift CONFIRMED (N-weighted): 72.2% animal shift across 51 pairs. WF9 promoted from suggestive to confirmed | Confirmed |
| IF85 | Formula drift = 21.1%: peripheral scribes substitute locally-available signs into hub templates (not chaos, systematic drift) | Confirmed |
| IF86 | Two template systems, ZERO overlap: System 1 (G520...G501, 29 Unicorn) vs System 2 (G740...closer, 159 mixed) | Confirmed |
| IF87 | Duplicate flow: Harappa originates MORE unique formulas (17/43) than Mohenjo-daro (9/43) — Harappa innovates, Mohenjo-daro mass-produces | Confirmed → **reinforced by IF116, weakly qualified by IF136** |
| IF88 | G845 bridge grammar: dominant trigram G407→G845→G33; grammatical relay between Hare and Anthropomorphic vocabularies | Confirmed |
| IF89 | Kalibangan terracotta batch: 8 copies of G892→G890→G417→G2→G56→G91, only batch-produced terracotta formula in corpus | Confirmed → **G417→G2 shown non-temporal by IF121** |
| IF90 | Sign functional census: 227 signs classified (n≥5). Document template formally established: [HEADER]→[CONTENT]→[NUMERAL]→[TERMINAL] | Confirmed — THE CENTENARY FINDING → **extended by IF150's discovery of the fixed structural compound G636→G240** |

### K. DICTIONARY BATTERY (IF91–IF94)

| ID | Summary | Status |
|----|---------|--------|
| IF91 | Suffix entropy audit: base→modifier pairs show directional but modest domain-narrowing (N-weighted IG=+0.112 bits at floor=5) | Suggestive — effect size well below khipu's 27% benchmark → **independently reconfirmed by IF144's 0.42% formula-collapse test** |
| IF92 | Copper-penny signs are genuinely copper-exclusive; IF61's "non-copper" reading was a metadata-NULL artefact | Correction to IF61 |
| IF93 | Volumetric entropy: larger seals carry MORE varied vocabulary (H2 rises Q1→Q4: 2.235→2.653) | Confirmed falsification (of "high-status restriction") |
| IF94 | PMI header-to-content licensing: G700→G711 PMI=+6.35 independently confirms audit-stamp lock; maps commodity-class content for all 4 headers | Confirmed — cross-validates IF53/IF59/IF82 |

### L. FUNCTIONAL DICTIONARY BATTERY (IF95–IF99)

| ID | Summary | Status |
|----|---------|--------|
| IF95 | G158 enriched 28x for plant/vegetal icons, G154 enriched 15x for fish — candidate commodity sub-categories under G400; G156 is the generic default | Confirmed |
| IF96 | Penny signs never co-occur with numerals, never in inscriptions >2 signs — falsifies currency-denomination reading | Confirmed falsification |
| IF97 | G48 (53.8x enriched, 9/9 Elephant icon at Lothal) and G500 (27.9x, fixed 8-sign formula) — Lothal export markers; G48/Elephant = strongest ivory candidate | Confirmed — **refined by IF100; directional trade signature confirmed by IF146** |
| IF98 | Exactly-3-stroke checksum test (n=6) reconfirms IF81's null result | Confirmed (replication) |
| IF99 | The 29-copy copper "mint" batch shows 5-7% dimensional CV — hand-engraved to a shared spec, not mold-cast | Confirmed falsification (of pure mold-casting) → **reconfirmed by IF147's aspect-ratio finding** |

### M. THREAD-PULL BATTERY (IF100–IF104)

| ID | Summary | Status |
|----|---------|--------|
| IF100 | **THE DECOUPLING DISCOVERY.** G48's "Elephant lock" is Lothal-specific, not universal — identical formula recurs at Mohenjo-daro under Unicorn icon. Icon=WHO (office/owner), script=WHAT (transaction) | Confirmed — pivotal finding → **confirmed systemic by IF125 (zero true icon-locks corpus-wide)** |
| IF101 | G500's full Lothal formula is 100% port-exclusive, but its G500→G705 tail is a portable "consignment-closer" reused at Mohenjo-daro under a different prefix | Confirmed |
| IF102 | 5/6 penny signs (93% of occurrences) share the identical "TAB:C" feature classification — reinforces material/alloy-grade-stamp reading | Confirmed |
| IF103 | G176 is a common, broadly-distributed commodity sign (146 occurrences, never header position), not a specialized partnership title | Confirmed falsification (of "title" reading) |
| IF104 | Aspect-ratio CV (7.7%) exceeds individual W/H CVs — falsifies the proportional master-template hypothesis for the mint batch | Confirmed falsification |

### N. ADMINISTRATIVE PROTOCOL BATTERY (IF105–IF109)

| ID | Summary | Status |
|----|---------|--------|
| IF105 | 21 sign-formulas (length≥3) cross icon boundaries corpus-wide — confirms IF100's decoupling as a general "Standard Invoice" pattern, not a one-off | Confirmed |
| IF106 | Icon-diversity ranking of 185 signs produces a functional hierarchy: 36 universal signs (G740 diversity=30) vs 51 specialist signs | Confirmed — reusable reference table |
| IF107 | Steatite vs Faience mean stroke-sum nearly identical (2.53 vs 2.48), same modal value — no value-tier gradient found | Null result — **RESOLVED by IF141: commodity-specific effects wash out in aggregate** |
| IF108 | G700 audit records average 37% shorter than G740 commerce records (mean 3.08 vs 4.85 signs, median 2 vs 5) | Confirmed |
| IF109 | 59% of within-group CISI pairs across 79 duplicate formula groups are near-consecutive, ~2.4 tight physical batches each | Confirmed — archaeological findspot evidence → **qualified by IF147: not all high-copy groups are single batches** |

### O. SEED & INSTRUCTION BATTERY (IF110–IF114) — **BRANCH FALSIFIED / ABANDONED**

*Tested the "Botanical Data Network" hypothesis (Indus script as seed-distribution/farming-instruction system). Every sub-mechanism failed. Retained in full for Glass Box transparency — this is what a properly falsified speculative branch looks like.*

| ID | Summary | Status |
|----|---------|--------|
| IF110 | G158/G465 show no Base-4 or quantity-numeral clustering — but a fixed G158→G806→G465 compound formula repeats 5 times exactly | Null (metrology); genuine compound-code sub-finding retained |
| IF111 | Only 14% (5/35) of Monster inscriptions show any multi-numeral itemised pattern — downgrades "Instruction Manifest" to an unconfirmed minority sub-pattern | Null / downgrade |
| IF112 | No distinct calendar/seasonal-marker sign category found — all candidates already classified as numerals or generic content signs | Null |
| IF113 | G171/G172/G173 "germination allograph" hypothesis is untestable — G172/G173 have 1 occurrence each; none appear in glyph_similarity | Untestable / unresolved |
| IF114 | G158 (plant sign) never co-occurs with G711 anywhere in the corpus — falsifies the "Seed Audit Office" hypothesis | Confirmed falsification |

### P. PROTOCOL RESOLUTION BATTERY (IF115–IF119)

| ID | Summary | Status |
|----|---------|--------|
| IF115 | Stripping the hypothesised "fixed fee" (G2-before-closer) does NOT resolve IF107 — stripped-sums remain nearly identical (2.64 vs 2.54) | Null result — superseded by IF141's resolution |
| IF116 | No 80%+ dominant Harappan terminal exists — 183 distinct last-signs across 749 inscriptions, top sign only 5.1% | Confirmed falsification — reinforces Harappa-as-innovation-centre (IF87) |
| IF117 | The specific animals composing the "Mult" consortium icon are untestable (corpus records only the category); but all 8 docket seals share an identical feature tag (TAB:B) | Untestable; positive secondary finding |
| IF118 | Nausharo's 49-sign vocabulary is 3.1x enriched for universal/administrative signs vs corpus baseline (47% meet the Universal threshold) | Confirmed — "Management Terminal" hypothesis |
| IF119 | Zebu seals carry LOWER mean stroke-sums than Unicorn seals (1.95 vs 2.47, max 3 vs 8) | Confirmed falsification (of "Zebu = Big Money") |

### Q. CHRONOMETRIC & SEASONAL BATTERY (IF120–IF124) — **BRANCH FALSIFIED / ABANDONED**

*Tested for calendar/season/dating signals (months, regnal years, harvest cycles, batch-serial IDs, tick-as-time). All five tests returned null or falsifying results. No evidence anywhere in the corpus that the script encodes WHEN, only WHAT/WHO/HOW MUCH.*

| ID | Summary | Status |
|----|---------|--------|
| IF120 | No closed "calendar sign" set found in the G740-successor slot — 142 distinct signs, smooth continuous distribution, no natural break | Null |
| IF121 | No "Regnal Year" marker found — the one candidate (G417) has its adjacent numeral fixed to G2 across all 8 occurrences (zero variation) | Null |
| IF122 | Harvest-cycle metrology is data-insufficient (n=20 agricultural, n=4 mint/copper strokes) — no 6/12 cycle evidence either way | Data-insufficient |
| IF123 | The two CISI batches of the mint formula are sign-for-sign identical across 29 copies — falsifies "differing sign = batch ID" | Confirmed falsification |
| IF124 | No material correlation for base/modifier tick pairs (12 vs 8 split) — falsifies "tick = end-of-cycle status marker" | Confirmed falsification |

### R. DECOUPLING INDEX & TRUE-LOCK SEARCH (IF125–IF129, plus IF142–IF143 overrun)

*Direct extension of the Two-Channel Architecture (IF100/105). Establishes the metric (SMCI) used for all subsequent coupling tests.*

| ID | Summary | Status |
|----|---------|--------|
| IF125 | Corpus-wide `semantic_lock_scan`: ZERO signs are truly icon-exclusive at any meaningful sample size (n≥5) — even the strongest apparent locks (G321/Hare 195.6x, G465/Phyt 78.5x, G48/Elephant 35.6x) all have exceptions | Confirmed — corpus-wide reconfirmation of IF100's decoupling |
| IF126 | Raw Coupling Score (exclusive/total signs) computed for Unicorn/Elephant/Rhinoceros — Unicorn's 84% score is a **sample-size artefact**, not real closure; Elephant vs Rhinoceros (comparable N) gives the valid reading at ~45-49% each | Methodology correction — motivates the SMCI metric fix |
| IF127 | The Mint (Othr) is 87.5% concentrated at Mohenjo-daro (49/56 seals) — strongly SITE-coupled, a distinct axis from icon/script decoupling | Confirmed |
| IF128 | **SMCI (Size-Matched Coupling Index) introduced.** Lothal (0.394±0.033) is MORE isolated than Hub Cities (0.284±0.009) — falsifies "maritime trade forces open-protocol" | Confirmed falsification |
| IF129 | SMCI shows no meaningful difference between G48 (0.606±0.078) and G347 (0.629±0.126) — inconclusive on "high-value vs domestic" coupling; sample sizes too small | Inconclusive |
| IF142 | Top 3 "leakiest" specialist signs (icon_diversity<3, exactly 2 icons): G97 (36.4%), G605 (33.3%), G645 (30.0%). G48 ranks 5th at 23.1%, giving IF100's finding a first quantitative benchmark | Confirmed — candidate inter-departmental messengers |
| IF143 | Re-cut excluding Unicorn entirely: only 2 genuine Specialist-to-Specialist candidates survive (G503: Rhino/Gaur; G806: Anthropomorphic/Phyt) out of 100 naive hits — both are shared GENERIC closing vocabulary independently embedded in each department's own template, not bilateral "trade alliances" | Confirmed — refines IF142 |

### S. PREDICTIVE ARCHAEOLOGY (IF130–IF131)

| ID | Summary | Status |
|----|---------|--------|
| IF130 | Naive-Bayes site classifier for the 514 Unknown seals, cross-validated at 62.9% overall accuracy (vs 52.0% majority baseline) — reliable ONLY for Mohenjo-daro (69.9%) and Harappa (61.3%); fails on all 4 minority sites (0-30%) | Confirmed — 475/514 (92.4%) predictions carry real evidentiary weight, 39 do not |
| IF131 | Balanced (down-sampled) binary re-test: Lothal (61.7%±6.5%) and Chanhujo-daro (59.2%±9.5%) ARE genuinely separable from hub cities once class imbalance is fixed; Kalibangan (55.0%±9.1%) remains marginal | Confirmed — resolves IF130's class-imbalance problem for 2 of 3 minority sites |

### T. OBJECT-TYPE & PHYSICAL TAXONOMY (IF133–IF134)

| ID | Summary | Status |
|----|---------|--------|
| IF133 | All three closers (G817/G820/G861) show near-identical object-type distributions (~68-71% SEAL:S each) — falsifies a differentiated physical-action-per-closer hypothesis | Confirmed falsification |
| IF134 | Departments cleanly stratify: Mobile-media Production/Transit (Hare 100%, Othr 87.5%, Anthropomorphic 71.4%) vs Fixed-media Storage/Registry (Unicorn 92.1%, Zebu 88.6%, Gaur 86.4%, Tiger 85.0%) | Confirmed — genuine physical-taxonomy distinction |

### U. FORMULA PHYLOGENY (IF136–IF139)

| ID | Summary | Status |
|----|---------|--------|
| IF136 | Mutation Map: only 13.2% (7/53) of singleton↔batch mutation pairs match the hypothesised Harappa-singleton→Mohenjo-daro-batch pipeline; same-site self-standardisation is more common | Weak null |
| IF137 | Seed Formula: the most mutation-connected ("hub") formulas are singletons/near-singletons, NOT the mass-duplicated batches — degree and duplication count are uncorrelated | Reframe of "Master Template" |
| IF138 | Departmental Divergence: Elephant mean internal edit distance = 4.25 (n=43) vs Rhinoceros = 6.36 (n=53) — Elephant measurably more rigid/standardised | Confirmed |
| IF139 | Allograph Mutation: only 0.3% (1/327) of substitution mutations match a known tick/allograph pair — decisively falsifies "ticks are a v2.0 formula update" | Confirmed falsification |

### V. VALUE-TIER REPLICATION (IF141)

| ID | Summary | Status |
|----|---------|--------|
| IF141 | Re-ran IF48's exact methodology on G31, G140, G900 — all 3 replicate the downward Steatite→Faience modal-numeral shift. **RESOLVES the IF48-vs-IF107/115 tension**: commodity-specific tiers are real, but wash out in the corpus-wide aggregate because G2's dominant settlement-unit role (IF74) swamps the smaller signal | Confirmed — resolution |

### W. HEADLINE FIGURE BATTERY (IF144–IF145)

| ID | Summary | Status |
|----|---------|--------|
| IF144 | Allograph collapse (base↔variant merge via glyph_similarity) loses only 0.42% of unique length≥3 formulas (7/1,654) — the "27% Khipu Equivalent" does not exist; ~64x smaller than khipu's colour-suffix information load | Confirmed falsification — independently reconfirms IF91 |
| IF145 | Redundant Channel Load, corrected for the IF126-style size confound via 100-iteration bootstrap: Unicorn's vocabulary entropy is genuinely higher than every specialist department's, even size-matched (Anthropomorphic gap ~7.5 std devs) — confirms the redundant-channel hypothesis on the ENTROPY axis; mean length runs the opposite way (compensation via richness, not extra signs) | Confirmed (nuanced) |

### X. PHYSICAL LOGISTICS & IMPERIAL TRADE BALANCE (IF146–IF147)

| ID | Summary | Status |
|----|---------|--------|
| IF146 | G48 shows a clean directional trade signature: Mohenjo-daro holds Steatite originals (originator), Lothal holds Clay impressions (recipient) — consistent with ivory shipments authorised at Mohenjo-daro, received at the port | Confirmed |
| IF147 | Scribe-Hand CV: only genuinely single-site batches (Mint 5.5%/6.6%; G700→G33 4.6%/12.0%) give a valid scribal-hand reading. Two "high CV" batches (G156→G3, G400→G740→G176) turned out to span MULTIPLE sites/materials — not single production batches at all. **"Duplicate formula" ≠ "single batch"** | Confirmed + methodology correction |

### Y. INFORMATION DENSITY BATTERY (IF148–IF150) — 150th FINDING

| ID | Summary | Status |
|----|---------|--------|
| IF148 | Registry Precision: mixed evidence. Aggregate Fixed (5.89%) vs Mobile (4.24%) tick rate looked supportive, but Hare (0.00%) and Othr/Mint (5.69%, matching Fixed almost exactly) pull opposite directions — effect may be specific to Hare's production line, not a general category difference | Mixed evidence |
| IF149 | Northern Artery: no rare, specific commodity marker analogous to G48 found showing Harappa-Steatite→Mohenjo-daro-Clay. All candidates were ubiquitous Universal-tier signs or the already-flagged non-batch formula G156→G3 | Confirmed null |
| IF150 | **THE UNIVERSAL ZERO SIGN.** `G636` is followed by `G240` in 19/19 occurrences — perfectly deterministic, H=0.000 bits. Always medial, spans 4 sites and 4 icon categories (including NO_ICON). A fixed structural compound bound to the header slot (`G740→G636→G240...`), not a free content word — the clearest sub-header structural element found beyond IF90's template itself | Confirmed — **150th banked finding** |

---

## 3. FALSIFICATION REGISTRY

| # | Hypothesis | Finding | Method |
|---|-----------|---------|--------|
| 1 | Monsters = multi-department summaries (bigram) | WF10 | 0/35 contain multi-animal bigrams |
| 2 | Monsters = multi-department summaries (unigram) | IF50 | 0/10 longest carry 2+ animal identifiers |
| 3 | Monsters = G740-delimited ledgers | IF52 | Only 2/35 have multi-G740 |
| 4 | Monsters = concatenated dockets | IF71 | Only 19% 3-gram overlap |
| 5 | Sacred metrology (different base for ritual) | IF68 | Same G2 modal: 66.7% vs 67.0% |
| 6 | Volumetric metrology (seal size = value) | IF67 | ρ = -0.1283 |
| 7 | Administrative decay at periphery | IF66 | Periphery MORE formulaic (inverted) |
| 8 | Tiered literacy / private token script | IF70 | All "bank signs" appear on steatite+icon |
| 9 | G923 as animal identifier | IF50 | Enrichment 1.0x (baseline) |
| 10 | Denomination as general copper pattern | IF51 | Only 1 pair (Elephant G1-prefix) |
| 11 | Metrological summation checksum | IF81, reconfirmed IF98 | 2.2% match rate (n=45); 2/6 any-order (n=6) — at/below chance both times |
| 12 | Larger seals = restricted "high-status" vocabulary | IF93 | H2 RISES with size (2.235→2.653 across quartiles) |
| 13 | Penny signs = currency denominations | IF96 | 0/15 ever adjacent to a numeral; 0 in inscriptions >2 signs |
| 14 | Copper mint batch = single-mold mass production | IF99, IF104, reconfirmed IF147 | Dimensional CV 5-7%; aspect-ratio CV (7.7%) exceeds individual W/H CVs |
| 15 | G176 = specialised consortium/partnership title | IF103 | 146 occurrences, 7 sites, 8+ icon categories — too broad for a title |
| 16 | Steatite/Faience = Wholesale/Retail value tiers (corpus-wide aggregate) | IF107, reconfirmed IF115 | Mean stroke-sum 2.53 vs 2.48 raw; 2.64 vs 2.54 fee-stripped — **RESOLVED, not contradicted, by IF141**: real at commodity level, washed out in aggregate |
| 17 | Harappa mirrors Mohenjo-daro's universal terminal closer | IF116 | Top last-sign covers only 5.1% of 749 inscriptions; 183 distinct last-signs |
| 18 | Zebu seals = "Big Money"/wholesale transactions | IF119 | Zebu mean sum 1.95 (max 3) vs Unicorn mean 2.47 (max 8) — opposite direction |
| 19 | Indus script encodes seed/plant metrology (Base-4 grain unit) | IF110 | G158/G465 numeral-adjacency near zero; only observed value is G3 |
| 20 | Long "Monster" texts are step-by-step instruction manifests | IF111 | Only 14% (5/35) show even a 2-numeral itemised pattern |
| 21 | G158 (plant sign) routes through the G700/G711 audit chain ("Seed Audit Office") | IF114 | Zero co-occurrence of G158 and G711 anywhere in the corpus |
| 22 | A closed set of "calendar/season" signs exists in Indus syntax | IF120, IF112 | No natural break in icon-diversity distribution; all candidates already classified as numerals/generic content |
| 23 | A "Regnal Year" (sign+variable-numeral) dating marker exists | IF121 | Only candidate (G417) has its numeral FIXED (100% G2), not variable |
| 24 | Duplicate-batch groups conceal a differing "serial number" sign | IF123 | 29/29 mint-batch copies are sign-for-sign identical |
| 25 | Tick/dot modifiers encode a material-linked "closed/end-of-cycle" status | IF124 | 12 vs 8 split, no dominant direction across 20 pairs |
| 26 | Maritime trade environments force sign-decoupling ("open-protocol" ports) | IF128 | Lothal SMCI (0.394) is HIGHER (more isolated) than Hub Cities (0.284), opposite direction |
| 27 | The three closers (G817/G820/G861) mark differentiated physical actions ("Shipped" vs "Filed") | IF133 | All three show near-identical object-type profiles (~68-71% SEAL:S) |
| 28 | Single-mutation-step Innovation-to-Standardisation pipeline (Harappa→Mohenjo-daro) | IF136 | Only 13.2% (7/53) of qualifying mutation pairs match the hypothesised direction |
| 29 | Ticks are a "v2.0 update" applied to existing formulas (allograph mutation) | IF139 | Only 0.3% (1/327) of formula-mutation substitutions match a known allograph pair |
| 30 | "Duplicate formula" implies "single production batch" (assumed basis for scribal-CV work) | IF147 | 2 of the top 5 highest-copy-count groups span multiple sites/materials — not single batches at all |
| 31 | A "Northern Artery" trade marker analogous to G48 exists (Harappa→Mohenjo-daro) | IF149 | Zero specific commodity candidates found; only ubiquitous Universal-tier signs or an already-flagged non-batch formula |
| 32 | **The R1–R4 record grammar encodes structure beyond first-order transition statistics** (implied by the v1.0 shuffle-only headline of +51.6 points) | IF162/IF163 | **Killed at v2.0.** A Markov-1 chain fitted on training bigrams plus an absorbing END state, length-matched by rejection, parses 82.9% of held-out documents against the corpus's own 79.2% in-corpus, and 88.0% against 80.3% on the strict n=959 out-of-corpus holdout. The end-conditioned null therefore satisfies R1–R4 *better than the Indus corpus does*. The v1.0 gap was measured against an order-shuffle null, which destroys the positional marginals the sign classes are defined by, and is the weakest rung of a five-rung ladder. Ablation localises what discriminative content remains: R2 alone retains 104% of the full-rule gap against Markov-1, while R1's failure counts are statistically identical for real and generated documents (966 vs 944). Controls confirm the derivation is not vacuous: a grammar derived from order-scrambled training classifies 10 header/terminal signs against the real 59 and its gap collapses to +7.1, and a size-matched random class partition retains 10% of the real assignment's gap. Scripts: `indus_if162_null_battery.py`, `deepcheck.py`, `deepcheck2.py`, `deepcheck3.py` |

**Two entire speculative branches (Seed & Instruction; Chronometric & Seasonal) were run to exhaustion and comprehensively falsified.** Counting those two branches alongside the 32 itemised hypotheses above gives the 34-entry registry cited in the paper. This is treated as a positive result: the corpus supports a WHAT/WHO/HOW-MUCH administrative reading extremely well (see §4.7) and has now been tested against and shown NOT to support WHEN (calendar/season/date) or a specific WHY-agricultural (seed/harvest) reading. A third pattern has now emerged across the IF125-150 batteries: **several intuitively appealing "clean" hypotheses (differentiated closers, a Harappa→Mohenjo-daro pipeline, ticks-as-formula-updates, a symmetric Northern trade route) also failed**, alongside genuine confirmations (Two-Channel Architecture, physical taxonomy, departmental rigidity, the G48 trade direction, the G636 structural compound). Per Glass Box methodology, negative branches and individual falsified hypotheses are retained in the ledger rather than deleted.

---

## 4. CROSS-REFERENCE MATRIX

### 4.1 The Four-Tier Administrative Technology Stack

| Tier | Medium | Function | Key Findings |
|------|--------|----------|-------------|
| Authority | Steatite seals | Unique identity instruments; longest inscriptions at Mohenjo-daro (4.98) | IF54, WF5 |
| Transit | Clay tags/impressions | Consignment records; entropy preserved (0.907 ratio); Lothal holds recipient-side Clay for the G48 trade signature | WF1, WF5, IF46, IF146 |
| Small denomination | Faience tokens | Smaller quantities — REAL at the commodity-specific level (IF48, replicated IF141), washed out in the corpus-wide aggregate (IF107/115) | IF48, IF54, IF107, IF115, IF141 |
| Batch tokens | Copper tablets | Mass-produced by FORMULA (identical sign sequence), but HAND-ENGRAVED not mold-cast (5-7% dimensional CV; aspect-ratio CV falsifies proportional template); 87.5% site-concentrated at Mohenjo-daro | WF8, IF47, IF51, IF58, IF64, IF99, IF104, IF127, IF147 |

**Revision note:** the "batch tokens" tier description is corrected from "mass-produced" (implying mechanical mold-casting) to "standardised by formula, individually hand-engraved to a shared size specification" — IF99/IF104/IF147 are the operative evidence. The Faience/Steatite tension flagged in the previous audit revision is now **resolved** (IF141): both IF48 and IF107/115 were correct, measuring different scopes.

### 4.2 The Two Capitals

| Feature | Mohenjo-daro | Harappa |
|---------|-------------|---------|
| Role | The Mint / document sender / mass-producer / trade originator | The Bazaar / formula-INNOVATION centre (qualified, IF136) |
| Net sender/receiver (WF6) | +28 sender | -5 receiver |
| Header system (IF77, IF82) | G740 commerce header (67% icon-bearing); 98 exclusive medial signs | G700 audit header (68% icon-less); own exclusive medial vocabulary |
| Closing convention (IF72, IF116) | G741→G60→G920 imperial closer (1.50x) | NO dominant terminal — 183 distinct last-signs, top sign only 5.1% |
| Header convention (IF4, IF14) | Specialist departments | G400-header livestock system |
| Copper production (IF56, IF127) | 29 masters, 93 objects; Mint 87.5% site-concentrated here | 16 masters, 43 objects |
| Formula origination (IF87, qualified IF136) | 9/43 multi-site masters originate here | 17/43 multi-site masters originate here — but the specific single-mutation-step Harappa→Mohenjo-daro pipeline is only 13.2% supported |
| Inscription length (IF54) | 4.98 (steatite) | 3.97 (steatite) |
| Audit-record length (IF108) | — | G700 audit records average 37% shorter than G740 commerce records |
| Sign diversity (IF63) | 0.0871 | 0.1072 |
| Duplicate batch physical clustering (IF109, qualified IF147) | ~2.4 tight CISI sub-clusters per SINGLE-SITE duplicate group | — |
| Trade direction (IF146) | Steatite originator for the G48/ivory formula | No symmetric "Northern Artery" counterpart found (IF149) |

**Revised synthesis:** Mohenjo-daro standardises (one universal closer, mass-production by volume, dominant trade originator); Harappa innovates in formula variety but the specific geographic single-mutation pipeline connecting the two cities is weaker than expected (IF136). No reverse (Harappa→Mohenjo-daro) trade signature was found (IF149) — the G48/Lothal directional pattern may be specific to that trade good and port rather than a general bilateral mechanism.

### 4.3 Monster Characterisation (Cumulative)

| Finding | Test | Result |
|---------|------|--------|
| WF10 | Multi-animal bigrams | 0/35 — NOT multi-dept summaries |
| IF50 | Multi-animal identifiers | 0/10 — double falsification |
| IF52 | G740 periodicity | 2/35 — NOT field-delimited |
| IF60 | Entropy comparison | H2=1.338 (DEEPER CODE than dockets) |
| IF71 | Docket n-gram overlap | 19% (NOT modular composites) |
| IF71 | Head match | 60% — standard opening, unique continuation |
| IF111 | Multi-numeral itemised pattern | Only 14% (5/35) — NOT general instruction manifests |
| — | Composite verdict | Header-plus-extension architecture; deep administrative code; NOT itemised instructions, NOT multi-department summaries |

### 4.4 The Numeral System

| Feature | Finding | Key number |
|---------|---------|-----------|
| Modal stroke | IF68 | G2 at 67% across ALL departments |
| G2 as settlement unit | IF74 | 55.9% precede closers |
| G2→G817 bigram | IF74 | 118 occurrences, always adjacent |
| Copper register different | WF8 | G2 crashes to 7%; G3 at 43% |
| Faience smaller denominations (commodity-specific, REAL) | IF48, IF141 | 3/3 re-tested commodities (G31, G140, G900) replicate the downward shift |
| Corpus-wide material value-tier | IF107, IF115 | NO gradient found (raw or fee-stripped) — **resolved by IF141**: commodity effect washed out by G2's dominance |
| No volumetric correlation | IF67 | ρ = -0.1283 |
| No summation checksum | IF81, IF98 | 2.2% (n=45); 2/6 any-order (n=6) |
| No Regnal-Year (variable numeral) marker | IF121 | Only candidate (G417) fixed to G2, zero variation |
| No 6/12 harvest-cycle | IF122 | Data-insufficient (n=20 / n=4) |
| Zebu ≠ higher-value icon | IF119 | Zebu mean 1.95 (max 3) vs Unicorn mean 2.47 (max 8) |

### 4.5 The Entropy Hierarchy

| Level | H2 (bits) | Interpretation |
|-------|-----------|---------------|
| Nausharo (peripheral) | 0.876 | Restricted-alphabet outpost; 47% Universal-sign vocabulary (IF118) |
| Monsters (len >10) | 1.338 | Deep administrative code |
| Peripheral aggregate | 2.314 | Reduced template set |
| Seal-size Q1 (smallest) | 2.235 | Rises monotonically with size (IF93) |
| Short dockets (len 2-3) | 3.152 | Most variable short forms |
| Dockets (len 3-5) | 3.333 | Standard admin cuneiform range |
| Seal-size Q4 (largest) | 2.653 | Larger = MORE varied, not restricted (IF93) |
| Full corpus | 3.743 | Between admin and language |
| Hub cities | 3.559 | Maximum administrative flexibility |
| English prose (benchmark) | ~3.0-3.5 | Natural language reference |
| Unicorn H1 (unigram, size-matched vs specialists) | 6.01–6.35 | Confirmed genuinely higher than every specialist department (IF145) |
| Elephant / Rhinoceros / Anthropomorphic H1 (actual) | 5.25 / 5.40 / 3.69 | All measurably BELOW size-matched Unicorn — redundant-channel confirmation (IF145) |

### 4.6 Key Sign Functional Glossary

| Sign | Function | Evidence |
|------|----------|---------|
| G740 | Universal header / document opener / commerce header | IF49 (90.7% initial), WF2, WF4, IF77, IF82 |
| G700 | Audit header (Harappa-associated), parallel to G740 | IF77, IF82, IF94, IF108 |
| G711 | Audit stamp (stroke-zero); 389x enriched under G700 | IF53, IF59, IF82, IF94, IF114 |
| G400 | Departmental header (livestock tier) | IF4, IF14, IF18, IF49, IF95 |
| G158 | Plant/vegetal commodity sub-class under G400 (28x enriched) | IF95, IF110, IF114 |
| G154 | Fish/aquatic commodity sub-class under G400 (15x enriched) | IF95 |
| G156 | Generic/default G400 marker (near-baseline enrichment) | IF95 |
| G2 | Settlement/quantity unit ("2") | IF74 (55.9% before closers) |
| G817/G820/G861 | Three distinct document-class closers by CONTENT (NOT interchangeable, NOT differentiated by physical medium — IF133) | IF48, IF57, IF74, IF75, IF133 |
| G741→G60→G920 | Universal terminal closer ("full stop"), Mohenjo-daro/hub-associated | IF65 (100% terminal), IF72, IF116 (no Harappan equivalent) |
| **G636→G240** | **Fixed structural compound, perfectly deterministic (P=1.000, n=19/19), bound to the header slot — site- and department-agnostic** | **IF150 — the 150th finding** |
| G347 | Consortium/joint marker — locked to ONE invariant Harappa formula | WF7 (597x on Mult objects), IF83 |
| G176 | Common, broadly-distributed commodity content sign (NOT a title) — the "good" inside the consortium docket | IF83, IF103 |
| G48 | High-value commodity marker (candidate: ivory/tusk); Elephant-icon co-occurrence is Lothal-specific, NOT universal. Mohenjo-daro=originator (Steatite), Lothal=recipient (Clay) | WF1, IF97, IF100, IF105, IF146 |
| G500 | Lothal port-formula sign; full formula 100% port-exclusive, but G500→G705 tail is a portable consignment-closer | IF97, IF101 |
| G503 | Shared generic closing-vocabulary sign appearing independently in Rhinoceros (Harappa) and Gaur (Mohenjo-daro) formulas — not a bilateral alliance | IF143 |
| G806 | Shared generic closing-vocabulary sign closing two unrelated fixed templates: Harappa/Phyt's G158→G806→[X] chain and a 10-copy Mohenjo-daro/Anthropomorphic batch (G740→G900→G850→G407→G61→G845→G806) | IF110, IF143 |
| 6 "Penny" signs (G777, G341, G749, G753, G781, G909) | Copper-exclusive material/alloy-grade stamps (NOT currency denominations) — 93% share feature tag TAB:C | IF61, IF92, IF96, IF102 |
| G845 | Hare-Anthropomorphic bridge; grammatical relay via G407/G33 | IF2, IF88 |
| G97 / G605 / G645 | Top 3 "leakiest" specialist signs — cross into a second icon at 30-36% rate (mostly bleeding to/from Unicorn, the baseline icon) | IF142 |

### 4.7 The Two-Channel Information Architecture (IF100/IF105/IF125) — Pivotal Finding

The single most important interpretive result of this project. Prior assumption in Indus studies (and in earlier phases of this project) was that icon and script are semantically welded. **IF100 falsified this directly**: the identical 4-sign formula `G740→G48→G2→G817` appears at Lothal under the Elephant icon (9/9 cases) and at Mohenjo-daro under the Unicorn icon. **IF105 confirmed this is systemic**: 21 distinct sign-formulas cross icon boundaries corpus-wide. **IF125 closed the loop with a corpus-wide negative-space test**: running `semantic_lock_scan` across the entire sign inventory, ZERO signs are truly icon-exclusive at any meaningful sample size — even the strongest apparent semantic locks in the corpus leak. The decoupling is not a local exception; it is the default state of the sign system.

**Working model, now with a validated metric:**
- **The icon** (animal/shape) marks the **WHO** — the authorised office, department, or issuing identity.
- **The sign string** (script) marks the **WHAT** — the transaction, commodity, and quantity.
- **SMCI (Size-Matched Coupling Index)**, introduced in IF126/128/129 and reused in IF145, is the standard metric for testing how strongly any given group's vocabulary is genuinely distinctive versus the corpus baseline (Unicorn), controlling for the sample-size confound that a naive comparison would introduce.

This reframes the four-tier stack and the two-capitals asymmetry as a single coherent picture: a **Universal Accounting Code** that operates independently of which office/badge (icon) is using it. Genuine cross-departmental "leaks" that bypass the Unicorn baseline entirely (IF143) are rare (2 candidates out of 100 naive hits) and turn out to be shared generic vocabulary, not covert trade alliances — reinforcing that the architecture is a shared *protocol*, not a network of bilateral departmental relationships.

### 4.8 Sign Icon-Diversity Hierarchy (IF106) — Reference Table

| Tier | Definition | Examples | Count |
|------|-----------|----------|-------|
| Universal | icon_diversity ≥ 10 (n≥5) | G740 (30), G220 (21), G2 (19), G400/G32 (18), G520/G390/G90 (17) | 36 signs |
| Mid-range | icon_diversity 3-9 | G176 (14), G3/G60/G861 (14), G33 (13) | ~98 signs |
| Specialist | icon_diversity < 3 (n≥5) | G500 (1, Lothal-exclusive), G111 (1), G417 (1) | 51 signs |

Used diagnostically in IF118 (Nausharo = 3.1x enriched for Universal signs → "Management Terminal"), cross-validated G500's Lothal-exclusivity independently of IF97/IF101, and provided the base population (38 signs with exactly 2 icons) for the IF142/IF143 leak analysis.

### 4.9 Physical Taxonomy — Mobile vs. Fixed Media (IF133/IF134) — New Section

| Tier | Definition | Departments | Key Findings |
|------|-----------|-------------|--------------|
| Production/Transit (Mobile media) | Predominantly TAG:*/TAB:C feature tags | Hare (100%), Othr/Mint (87.5%), Anthropomorphic (71.4%), Composite animal (63.6%), Elephant (43%/55% split) | IF134 |
| Storage/Registry (Fixed media) | Predominantly SEAL:* feature tags | Unicorn (92.1%), Zebu (88.6%), Gaur (86.4%), Water buffalo (86.7%), Tiger (85.0%), Composite bull (85.7%) | IF134 |

This is a genuinely new axis of departmental classification, independent of the icon/script decoupling (IF100) and the SMCI coupling metric (IF126+) — it stratifies departments by their physical production/storage role rather than their sign-vocabulary exclusivity. Notably, the three terminal closers (G817/G820/G861) do NOT track this axis (IF133) — closer choice is a content/document-class signal, not a physical-medium signal.

---

## 5. OPEN QUESTIONS & NEXT TARGETS (Revised)

### 5.1 Resolved since last audit (moved out of open questions)

- ~~G817 vs G820 vs G861 interchangeability~~ → **Resolved by IF75, further clarified by IF133**: three distinct document classes by content, NOT by physical medium.
- ~~G700 vs G740 header competition~~ → **Resolved by IF77, IF82, IF94, IF108**.
- ~~Positional grammar / full sign census~~ → **Resolved by IF80, IF90**, extended by **IF150**'s discovery of the G636→G240 fixed compound.
- ~~The Steatite/Faience value-tier tension (IF48 vs IF107/115)~~ → **RESOLVED by IF141**: both were correct at their respective scopes.
- ~~Icon/script decoupling — is it a one-off or systemic?~~ → **Resolved by IF105 (21 formulas) and IF125 (zero true locks corpus-wide)**: fully systemic.
- ~~Class-imbalance problem in the Predictive Archaeology classifier~~ → **Resolved (partially) by IF131**: Lothal and Chanhujo-daro are genuinely separable once balanced; Kalibangan remains marginal; Nausharo still open (IF132).
- ~~Are there genuine cross-departmental "trade alliance" formulas bypassing Unicorn?~~ → **Resolved (negative) by IF143**: only 2 candidates, both generic shared vocabulary, not alliances.
- ~~Is there a Harappa→Mohenjo-daro trade signature symmetric to G48/Lothal?~~ → **Resolved (negative) by IF149**: no analog found.

### 5.2 High-Priority (data exists, testable now)

1. **IF132 — Nausharo predictive fingerprint.** Only 17 seals; pure sign-frequency classification is underpowered. Combine with IF118's "Management Terminal" universal-sign-enrichment signature as an alternative, non-frequency-based fingerprint for this one site.

2. **IF148's mixed result on Registry Precision.** The Mobile-vs-Fixed tick-rate hypothesis held for Hare (0.00%) but not Othr/Mint (5.69%, matching Fixed departments). Worth testing whether tick usage correlates with something more specific than the Mobile/Fixed axis — e.g. object age, findspot cluster, or a production-line-specific convention unique to Hare.

3. **The 21 multi-office formulas (IF105) — commodity clustering.** Still open: do the "Standard Invoice" formulas cluster around specific commodity classes, or is the invoice library commodity-agnostic?

4. **G500→G705 as a general closer class.** IF101 found ONE non-Lothal instance. Still open: systematically search for other `→G705`-style consignment-closer tails.

5. **Physical-batch / findspot dictionary (IF109) — full mapping, now with the IF147 caveat applied.** Extend CISI-clustering to ALL 79 duplicate groups, but first filter for single-site/material homogeneity (per IF147) before treating any group as a genuine production batch.

### 5.3 Lower-Priority / Speculative branches — CLOSED

6. ~~Seed & Instruction hypothesis (Botanical Data Network)~~ — **Comprehensively falsified, IF110-114.**
7. ~~Chronometric & Seasonal hypothesis (calendar/season/dating)~~ — **Comprehensively falsified/null, IF120-124.**
8. ~~Northern Artery / symmetric Harappa-Mohenjo-daro trade marker~~ — **Null result, IF149. Do not re-open without new external evidence.**

### 5.4 Synthesis Questions (for Paper V narrative)

9. Is the Indus script "cracked"? We can now read document structure, identify departments, distinguish document types, characterise the administrative network, separate the icon (WHO) channel from the script (WHAT) channel with a validated metric (SMCI), map a directional trade signature for at least one commodity (G48/ivory), and have isolated the clearest known sub-header structural element (G636→G240, IF150). What remains is content-field semantics for individual commodity signs beyond the handful identified.

10. The $1M prize reframing stands, strengthened: entropy evidence, the Two-Channel Architecture, and now the Physical Taxonomy (§4.9) and the Trade Balance (IF146) all converge on a **ledger / administrative protocol** reading. Two full falsification branches plus roughly a dozen additional falsified sub-hypotheses across IF125-150 were tested specifically to find a richer alternative reading, and none survived. The ledger interpretation is the surviving hypothesis after extensive adversarial testing, not the default assumption.

11. The Harappan "collapse" reframing: IF66 (periphery MORE standardised) plus IF116 (no Harappan universal closer) plus IF136 (weak single-mutation pipeline to Mohenjo-daro) together suggest Harappa was a decentralised, innovation-driving hub with its own internal logic, rather than either a declining periphery or a simple feeder system into Mohenjo-daro's standardisation.

---

## 6. SCRIPTS INVENTORY

| Script | Targets | Location |
|--------|---------|----------|
| indus_structural_grid.py | WF3–WF6 | Latest_MDP_research\ |
| indus_deep_dive.py | WF7–WF10 | Latest_MDP_research\ |
| indus_phase4.py | IF46–IF50 | Latest_MDP_research\ |
| indus_batch_monster.py | IF51–IF54 | Latest_MDP_research\ |
| indus_oligarchy.py | IF55–IF58 | Latest_MDP_research\ |
| indus_audit.py | IF59–IF63 | Latest_MDP_research\ |
| indus_phase6.py | IF64–IF65 | Latest_MDP_research\ |
| indus_political_economy.py | IF66–IF69 | Latest_MDP_research\ |
| indus_combined.py | IF70–IF74 | Latest_MDP_research\ |
| indus_push90.py | IF75–IF80 | Latest_MDP_research\ |
| indus_centenary.py | IF81–IF90 | Latest_MDP_research\ |
| indus_dictionary.py | IF91–IF94 | Latest_MDP_research\ |
| indus_functional_dict.py | IF95–IF99 | Latest_MDP_research\ |
| indus_thread_pull.py | IF100–IF104 | Latest_MDP_research\ |
| indus_admin_protocol.py | IF105–IF109 | Latest_MDP_research\ |
| indus_seed_instruction.py | IF110–IF114 (falsified branch) | Latest_MDP_research\ |
| indus_protocol_resolution.py | IF115–IF119 | Latest_MDP_research\ |
| indus_chronometric.py | IF120–IF124 (falsified branch) | Latest_MDP_research\ |
| indus_formula_phylogeny.py | IF136–IF139 | Latest_MDP_research\ |
| indus_headline_battery.py | IF144, IF141, IF145, IF131 | Latest_MDP_research\ |
| indus_physical_logistics.py | IF133, IF134, IF146, IF147 | Latest_MDP_research\ |
| indus_information_density.py | IF148–IF150 | Latest_MDP_research\ |

Note: IF125/127/128/129/130/142/143 were produced via native KARP Indus Graph MCP tools (`semantic_lock_scan`, `cross_domain_compare`, `animal_profile`) plus small inline bootstrap scripts rather than standalone `indus_*.py` files — see `MDP_Paper_V_Roadmap.md` §1 for the native-tool mapping.

All scripts: stdlib only, read-only on indus.db, run with `python scriptname.py` from `Latest_MDP_research\`, auto-detect db at `Karp_Indus_Graph\data\indus.db`. Each writes its own `*_report.txt`.

---

## 7. AUDIT METHODOLOGY NOTE

This document was cross-checked against the live KARP Indus Graph. Sections 1–8 were compiled when the graph held 150 `paper-v`-tagged findings from WF1–WF10 and IF46–IF150 (IF1–IF45 predate the tagging convention and are retained from the original audit); the graph now holds 161 findings plus the b-series validations, cross-referenced in §14. Every finding ID from IF125 through IF161 in this revision was pulled directly from graph node summaries and details, not re-derived from memory. See `MDP_Paper_V_Findings_Master_Node_List.md` (or §8 below) for the complete node-ID cross-reference. Two full falsification branches (§2.O, §2.Q) plus a growing list of individually falsified sub-hypotheses (§3, now 31 entries) are retained in full rather than trimmed, per the project's Glass Box commitment.

---

## 8. MASTER NODE ID CROSS-REFERENCE (IF125–IF150)

The KARP Indus Graph node ID for every finding banked since the last full audit revision, for direct lookup/sharing:

| Finding | Graph Node ID |
|---|---|
| IF125 | kg_mr5swzdn_d84bbc7e |
| IF126 | kg_mr5t8fli_38bcbc2a |
| IF127 | kg_mr5t8prm_84047fea |
| IF128 | kg_mr5tijho_e7bfafaf |
| IF129 | kg_mr5titt2_e7f15ba9 |
| IF130 | kg_mr5tvmjz_7c277229 |
| IF131 | kg_mr5v31ih_2cd954e0 |
| IF133 | kg_mr5vc7nr_5a8f9ac2 |
| IF134 | kg_mr5vcfwp_0bb11dd0 |
| IF136 | kg_mr5ulgsz_93db3160 |
| IF137 | kg_mr5umr3h_861e9918 |
| IF138 | kg_mr5uo1e8_b814de39 |
| IF139 | kg_mr5upboz_1b0edc81 |
| IF141 | kg_mr5v2jjo_0d175acb |
| IF142 | kg_mr5tj493_6e6f3111 |
| IF143 | kg_mr5trq9w_762ad355 |
| IF144 | kg_mr5v2c16_fc64fcfd |
| IF145 | kg_mr5v2t18_b4c46563 |
| IF146 | kg_mr5vco2s_867e756f |
| IF147 | kg_mr5vcxzy_4548f442 |
| IF148 | kg_mr5vjhbz_5df6d52d |
| IF149 | kg_mr5vjqlc_95875535 |
| IF150 | kg_mr5vk0mn_ccc737ae |

(23 findings; IF132, IF135, IF140 remain reserved-but-unbanked per the Roadmap's ID Block Log.)

---

## 9. ADVERSARIAL AUDIT & CORRECTIONS — 2026-07-04 ("Black Hat" session)

A zero-trust audit was run against all 150 findings: every headline statistic independently recomputed from indus.db (all replicated exactly — Glass Box integrity confirmed), then attacked. Internal consistency score: **8/10**. Methodology node banked: `kg_mr5wodo5_564af7b8` (**Hub-Internal Subsample Null + mandatory size-matching rule** — no entropy comparison between groups of unequal sample size is admissible without size-matched bootstrap).

### 9.1 Corrections table (THESE FIGURES SUPERSEDE ALL EARLIER VALUES IN THIS DOCUMENT)

| Finding | Old figure | Corrected figure | Status |
|---|---|---|---|
| IF60 (monster entropy) | −1.995 bits | **−0.714 bits, −9.6σ** | SURVIVES; magnitude was 2.8× inflated |
| IF55 (length gradient) | −0.340 bits | **−0.150 bits, −6.2σ** | SURVIVES (2.3× inflated); core anti-linguistic signature real |
| WF5 (clay vs steatite) | −1.546 bits | **−0.355 bits, −6.3σ** | SURVIVES (4.4× inflated) |
| IF66 (periphery entropy leg) | −1.244 bits | −0.101 bits, −1.7σ, p=0.048–0.054 | **KILLED** (12.4× inflated) |
| IF66 (4-gram fidelity leg) | 9.1% vs 21–22% hub-internal null | **4.5σ below null** | SURVIVES — reframed as **"template divergence / protocol dialects"**, not lower entropy (node `kg_mr5mwo57_b7e712ab` updated) |
| IF73 (Nausharo "most formulaic", H2=0.876) | headline entropy leg | **+0.0σ vs size-matched hub** | Entropy leg is pure n=17 artefact; restricted-vocabulary and IF118 enrichment legs stand |
| IF63 (Chanhujo-daro diversity) | suggestive | **+2.2σ MORE diverse, size-matched** | Independently vindicated by EA6 |
| Lothal / Kalibangan formulaicity | raw deltas | **−3.7σ / −3.4σ size-matched** | Genuinely formulaic peripheral sites |
| IF89 (Kalibangan terracotta batch) | "batch" | CISI accession p=0.188 | Batch-*written* formula, **not accession-clustered** — qualified by IF154 |
| IF109 (59% near-consecutive, ~2.4 clusters) | no null, no homogeneity filter | — | **SUPERSEDED by IF154** (proper per-site null + IF147 filter; ~1.8 clusters) |
| IF144 (allograph loss 0.42%, "64× below khipu") | single scheme | **bracket: 0.42–5.74%, scheme-dependent** | Order-of-magnitude-below-khipu conclusion robust (IF144b) |
| IF150 (G636→G240 uniqueness) | "only fixed compound" | G321→G407 also deterministic (12/12–12/13) | Two bound compounds; ligature/diacritic reading opened (IF155) |

Other audit outcomes: IF150’s chain to IF146 flagged as resting on single seal 3300 (1 Mohenjo-daro steatite vs 10 Lothal clay); IF141 faience metrology direction replicates but n=3–5 underpowered. Three kill tests were commissioned and all three were survived (§10).

---

## 10. LOCK METRIC & KILL-TEST BATTERY (IF151–IF154)

| ID | Category | Summary | Status |
|----|----------|---------|--------|
| IF151 | **THE LOCK METRIC** | 4-rule record grammar (H/T/M classes, R1 no M→H, R2 no T→M, R3 compounds P=1.0, R4 numerals never initial) from 80/20 splits: holdout parse **78.8%±1.9% vs shuffled null 27.1%±2.2% — gap +51.6 = 17.8σ**. First out-of-sample parseability figure for the Indus script. Formalises DOCUMENT=RECORD+ multi-record model. v4 variant rejected (raised raw rate by letting noise parse): the GAP is the honest metric. | Confirmed — headline |
| IF152 | Entropy correction battery | Size-matched EA1–EA6 audit — source of every corrected figure in §9.1. Rule: only size-matched deltas admissible in Paper V. | Confirmed — governs all H2 claims |
| IF153 | **Kill Test 2: G2 variance** | Grammatical-default hypothesis REJECTED: G2 covaries on 4/5 axes — dept p=0.001 (Elephant 92% vs NO_ICON 43%), material p<0.0005, closer p=0.019, header p=0.0065 (**G700 audit 27.3% vs G740 commerce 68.0%** — mechanistically explains the Harappa/Mohenjo-daro gap). G2 = **the standard consignment unit**; the HOW-MUCH channel is real; "ledger" keeps its title. IF68’s ritual/trade flatness = the one axis that does not modulate quantity. | Confirmed — kill test survived |
| IF154 | **CISI findspot clustering** | 153 duplicate groups → IF147 filter → 81 homogeneous batch candidates: **34/81 (42%) significantly tighter in accession space than per-site random-draw null (p<0.05)**; several at literally consecutive catalogue numbers (obs gap 1.0 vs nulls 440–900); Mint 25-copy batch p<0.001; Lothal port formula p=0.010. 38 multi-site "distributed formulas" identified as shared protocol vocabulary, not batches. Supersedes IF109; qualifies IF89. | Confirmed — physical batch production |

---

## 11. FINAL INTEGRITY BATTERY (IF155–IF160)

| ID | Category | Summary | Status |
|----|----------|---------|--------|
| IF155 | Compound atomicity | G636+G240 fully atomic inside ICIT (19/19 paired, never split, never final; fused profile = one ordinary medial sign); G321+G407 nearly atomic (12/13). **Asymmetric binding** (left element bound, right free) = diacritic/determinative signature — stands regardless of M77. Full M77 check = **IF155b, OPEN**: six sign shapes (G636, G240, G321, G407, G740, G700) vs Mahadevan plates (archive.org scan). | Confirmed (internal); IF155b pending |
| IF156 | Room of Requirements | Departments occupy CISI accession blocks at both hubs: Mohenjo-daro 40.2% mean max-block concentration p<0.0005; Harappa 29.8% p<0.0005. Hare 67% in M-500..549; **Mint (47%) and Anthropomorphic (50%) share block M-550..599**. MANDATORY CAVEAT: accession order proxies findspot; curatorial ordering was the rival — resolved by IF156b. | Confirmed with caveat → see IF156b |
| IF157 | Complex manifests | Of 35 monsters, exactly 5 carry ≥2 numerals; **4/5 itemise across different functional classes — seals 111, 1020, 2757, 3047 are the civilisation’s only multi-line invoices** (seal 111: three line-items across three classes). Extracts the genuine minority sub-class IF111 left open. | Confirmed |
| IF158 | No Mint logogram | **Null with teeth**: zero Othr signs at n≥5 are department-free; even G752 (28/44 Othr) leaks to Unicorn/Phyt/Gaur. NO office owns even one sign — strongest single confirmation of the Universal Accounting Code (IF100/105/125). Falsifies the "Abstract Logogram of the Mint". | Confirmed falsification |
| IF159 | Export variance | Lothal Elephant Clay G2 100% (9/9) vs Mohenjo-daro Elephant Steatite 81.8%: p=0.476 — no export shift; protocol travels the ivory route unchanged. Small-n (9 vs 11 tokens); report as consistent-with. | Confirmed null (low power) |
| IF160 | **THE IOS SPEC** | Complete document architecture on one page: DOCUMENT=RECORD+; HEADER slot 35 signs (G740 1267, G400 328, G520 233…), TERMINAL slot 59 signs (G861 169, G3 160, G820 157, G817 145, G920 114…), numeral slot (modal G2; copper register flip WF8), two bound compounds, two forbidden transitions, R4; hub conventions (Mohenjo-daro commerce/G740/imperial closer G741→G60→G920 vs Harappa audit/G700/183 last-signs); three document classes (G817/G820/G861). With the IF151 grammar, a stranger could COMPOSE a valid Indus document. **Paper V centrepiece. 160th finding.** | Confirmed — synthesis |

---

## 12. EXPANSION-CORPUS VALIDATION SERIES (IF161 + b-series) — lipi corpus

Data acquired 2026-07-04 (`fetch_lipi_corpus.py`, hash-verified): yajnadevam/lipi — 5,680 ICIT-numbered CISI-keyed inscriptions (2,028/2,029 CISI overlap; ~3,100 objects not in indus.db; real excavation findspot columns on 4,299 rows; independent 716-sign allograph table). Caveats: no LICENSE in repo (verify attribution before publication); semi-independent (same ICIT lineage, different compiler). All three findings below were run by a second model instance (Sonnet), then **independently verified figure-for-figure by a third (Opus zero-trust recomputation)**; Glass Box scripts rebuilt to disk where the original run failed to save them.

| ID | Category | Summary | Status |
|----|----------|---------|--------|
| IF161 | **Frozen-grammar out-of-corpus validation** | IF151 grammar derived once from full indus.db (27 H / 44 T / 2 compounds), FROZEN, applied to lipi inscriptions never in indus.db. **PRIMARY (leak-proof strict subset, 959 new-CISI inscriptions): REAL 80.3% vs SHUFFLED 38.2%, gap +42.1.** Full holdout (1,181): 78.7%/35.7%/+43.0. Leakage audit (`indus_if161_leakage_check.py`): 222 unlinked rows carried possible object overlap with indus.db’s 514 CISI-less seals — excluding them IMPROVED the figure (unlinked material parses at 72.1%). Real rate matches IF151’s in-corpus 78.8% almost exactly: **the grammar is not overfit; the overfitting objection is dead.** | Confirmed — headline; triple-verified |
| IF156b | Real-room re-test | IF156 statistic re-run on REAL excavation area-sections (not accession blocks). **Harappa: 31.1%, p=0.0000 — curatorial artefact RULED OUT at that hub; departments occupy real trenches** (Mult 37% ETrench 11, Rhinoceros 37% F-Granary, Humped bull 37% F-Trench I). Mohenjo-daro: magnitude replicates (41.3% vs 40.2%) but p=0.1745 — binning/power issue (24 broad areas vs 11 depts; Hare 70% DK-, Tiger 57%/Zebu 50% DKG.(S)), not evidence of curatorial origin. Verdict: mixed, leans ancient; claim curatorial-ruled-out at Harappa only. | Confirmed (mixed, leans ancient) |
| IF144b | Independent allograph replication | IF144 collapse test under lipi’s independently-compiled canonical merge (412 single-sign merges, 343/592 signs touched vs glyph_similarity’s 69): loss **95/1,654 = 5.74%** vs IF144’s 0.42%. Still ~5× below khipu’s 27%: core thesis independently confirmed; exact percentage scheme-dependent — report the bracket. 214 multi-sign expansion rows excluded as segmentation claims (bearing on IF155, not allography). | Confirmed — precision revised |

---

## 13. SCRIPTS INVENTORY — 2026-07-04 ADDITIONS

| Script | Targets | Notes |
|--------|---------|-------|
| indus_entropy_sizematch.py | IF152 / EA1–EA6 | Source of all corrected H2 figures (§9.1) |
| indus_holdout_parse.py | IF151 (v3 final) | v1–v4 arc documented in node; v4 rejected |
| indus_g2_variance.py | IF153 | Kill Test 2 |
| indus_cisi_findspot.py | IF154 | Per-site null + IF147 filter |
| indus_final_integrity.py | IF155–IF160 | Six-section battery; accepts optional icit_to_m77.csv for IF155b |
| fetch_lipi_corpus.py | data acquisition | Hash-verified lipi downloader |
| indus_if161_frozen_grammar_lipi.py | IF161 | Frozen-grammar expansion validation |
| indus_if161_leakage_check.py | IF161 audit | Strict-subset primary figure |
| indus_if156b_real_room.py | IF156b | Glass Box rebuild (verified vs banked node) |
| indus_if144b_xlits_allograph.py | IF144b | Glass Box rebuild (verified vs banked node) |

---

## 14. MASTER NODE ID CROSS-REFERENCE (IF151–IF161 + session nodes)

| Finding | Graph Node ID |
|---|---|
| IF151 | kg_mr5xyr6n_9218f084 |
| IF152 | kg_mr5xz7f3_f0a68739 |
| IF153 | kg_mr5xznt5_a4d96e15 |
| IF154 | kg_mr5y04k3_6be1fa7e |
| IF155 | kg_mr5ynia3_3046a32d |
| IF156 | kg_mr5ynxg3_3e2a626d |
| IF157 | kg_mr5yoa3l_ea2d25b6 |
| IF158 | kg_mr5yomsf_39da3ebc |
| IF159 | kg_mr5yoxic_79f98085 |
| IF160 | kg_mr5ypejs_aef28e93 |
| IF161 | kg_mr5z1nwq_7a42c7a3 |
| IF156b | kg_mr5z438r_c65e2f59 |
| IF144b | kg_mr5z7tad_ff518ad1 |
| IF66 (revised) | kg_mr5mwo57_b7e712ab |
| Methodology (size-matching rule) | kg_mr5wodo5_564af7b8 |
| Post-160 roadmap (todo) | kg_mr5ypyh9_5a3443ff |

---

## 15. PAPER V ASSEMBLY RULES (binding)

1. Every H2 delta in the paper uses the §9.1 corrected (size-matched) figure. Raw deltas may appear only in the methods section as the "before" of the correction.
2. IF161’s primary figure is the strict subset: **80.3% / 38.2% / +42.1 (n=959)**; full-holdout figures secondary.
3. IF156 is reported with IF156b attached: curatorial explanation ruled out at Harappa, not corpus-wide.
4. IF144 is reported as the bracket 0.42–5.74% (scheme-dependent), order of magnitude below khipu.
5. Open item at freeze: **IF155b** (six-sign visual check vs Mahadevan plates). If unresolved at submission, it appears in Limitations as the tokenization caveat.
6. Phonetic-islands concession appears in Discussion: rebus proper names are compatible with, not contrary to, the protocol reading.
7. Positioning: Farmer/Sproat/Witzel 2004 (this paper supplies the positive functional model they never provided) and Rao et al. 2009 (conditional entropy debate superseded by out-of-sample parseability).

---

*Updated 4 July 2026 (rev. 2, post-audit) — KARP MDP Research Programme*
*Adrian Sharman / SoulDriver Research — souldriver.com.au*
*161 findings + 3 b-series validations | 33 falsifications/nulls (2 full branches + individual sub-hypotheses, incl. IF66 entropy leg and the Mint-logogram null) | 32 scripts + native MCP tools | 1 civilisation | 1 pivotal architectural discovery (Two-Channel Information Architecture, IF100/IF105/IF125) | 1 out-of-corpus-validated record grammar (IF151/IF161: 80.3% vs 38.2% on unseen documents) | 1 operating-system specification (IF160) | 0 unretracted inflated figures*
