# THE INDUS OPERATING SYSTEM
## A Functional Decipherment of the Indus Valley Administrative Protocol

**Adrian Sharman**
SoulDriver Research, Adelaide, Australia — souldriver.com.au
*MDP Paper V — Metrological Domain Profiling series*
*Version 2.0 — 9 August 2026 — DOI: 10.17613/fjpny-00670*
*Version 1.0 (4 July 2026, DOI: 10.17613/3ez9b-r6a76) remains separately and permanently retrievable and is not silently superseded. v2.0 is a corrective revision: the record-grammar validation of §5.1 is re-measured against a graded ladder of null models, one v1.0 claim is killed and entered in the registry, the sigma framing is withdrawn, and a new positive result (order-2 class structure, §5.1b) is added. No finding outside §§5.1–5.2 is affected; §§3, 4, 5.3–5.5 stand unchanged. See §6.4 for the full changelog.*

---

## Abstract

The Indus Valley script has resisted phonetic decipherment for a century. This paper argues that phonetic decipherment was the wrong target, and demonstrates a different kind of result: a **functional decipherment** — a complete, testable model of what Indus inscriptions *do*, validated on documents the model never saw. From a 2,543-object corpus (11,280 sign tokens, ICIT-derived) we derive a four-rule record grammar: every inscription is one or more [HEADER][CONTENT][TERMINAL] records, with two forbidden class transitions, two bound sign compounds, and a prohibition on document-initial numerals. Trained on 80% of the corpus, the grammar parses **78.8% ± 1.9%** of held-out inscriptions against a shuffled-order null of **27.1% ± 2.2%**. Frozen and applied to **959 inscriptions from an independently compiled expansion corpus, entirely absent from training, it parses 80.3% against a 38.2% null.** Characterised in this revision against a graded ladder of nulls, the four rules prove to be a compact and legible specification of the protocol's **end-conditioned first-order structure**: a first-order Markov surrogate that additionally knows how documents terminate reproduces the corpus's grammaticality in full, and slightly exceeds it (§5.1). A separate length-matched test finds that the class sequences carry genuine **second-order dependence that the four rules do not capture** — real structure the present specification leaves on the table. The system it describes is a **two-channel administrative protocol**: seal iconography carries institutional identity (WHO), the sign sequence carries transaction content (WHAT and HOW MUCH), and no institution holds exclusive rights to any sign. Quantity marking is real and economically responsive: the modal numeral G2 — the standard consignment unit — covaries with commodity department, material, and document class (p ≤ 0.019 on four independent axes), collapsing from 68.0% in commerce documents to 27.3% in audit documents. Physical evidence anchors the statistics: 42% of homogeneous duplicate-formula groups cluster in museum accession space beyond a per-site random null, several at literally consecutive catalogue numbers, and commodity departments occupy named excavation trenches at Harappa (p < 0.0005). We report size-match-corrected effect sizes throughout, maintain a falsification registry of 34 killed or null hypotheses including two entire interpretive branches, and release every script, the database, and the findings ledger for one-command reproduction. The Indus script emerges not as a silenced language but as a working information system: a rigid, low-entropy, network-wide protocol for authorising and recording transactions — an operating system, four and a half millennia before the term.

**Keywords:** Indus Valley script, decipherment, administrative technology, quantitative epigraphy, proto-cuneiform, information systems, reproducible research

### Contributions

- The first out-of-sample machine-parseability result for the Indus script: 78.8% vs 27.1% shuffled null, replicated out-of-corpus at 80.3% vs 38.2% on 959 documents never seen in training (§5.1–5.2), and characterised against a graded null ladder up to an end-conditioned first-order chain (§5.1).
- A one-page formal specification of the Indus document system — slots, rules, bound compounds, hub conventions — sufficient for a reader to compose a well-formed Indus document (Table 2).
- Demonstration that quantity marking is economically responsive on four independent axes, identifying the modal numeral G2 as the standard consignment unit and the Harappa/Mohenjo-daro contrast as an audit/commerce split (§4.3–4.4).
- Archaeological anchoring of the statistics: batch-produced identical documents at consecutive accession numbers, and commodity departments occupying named excavation trenches at Harappa (§5.3–5.4).
- A fully corrected effect-size ledger under a mandatory size-matching rule, a 34-entry falsification registry — including this revision's own strongest counter-result — and a complete Glass Box reproduction release.

---

## 1. Introduction

### 1.1 The repetition problem, inverted

Sometime in the late third millennium BC, a clerk at the dockside town of Lothal pressed a small clay tag against a consignment of ivory. The tag carried four signs — a header, the commodity, a quantity, a closer — and the same four signs, in the same order, appear on a steatite seal six hundred kilometres up the river system at Mohenjo-daro. Ten such tags survive from Lothal alone. Nobody on earth can pronounce a single sign on any of them. This paper argues that this matters far less than a century of scholarship has assumed — because we can now state, and test, what those signs *did*.

Every researcher who has worked on the Indus script has met the same disappointment. The inscriptions are short — a mean of 4.4 signs, a maximum of 19. They are repetitive: the same sign sequences recur across sites separated by hundreds of kilometres. They are formulaic to the point of monotony, and the longer they get, the *more* formulaic they become. For a century this has been treated as the corpus's poverty: too little text, too little variety, too little to work with.

This paper begins from the opposite premise: **the monotony is the message.** Brevity, rigidity, and predictability are not what a literature looks like — they are what a *protocol* looks like. A verification system is boring by design. Checksums do not rhyme. A network that must authorise transactions between Mohenjo-daro and a port town six hundred kilometres away, between parties who may never meet, cannot afford expressive variety; it needs every participant to produce and recognise the same rigid forms, or the network fails. Read this way, the features that defeated a century of phonetic decipherment become the primary evidence for a different and, we will argue, more consequential result: the Indus script is a functioning administrative information system whose rules can be recovered, specified, and tested.

### 1.2 What "functional decipherment" claims — and what it does not

The word *decipherment* carries expectations we must set precisely at the outset. Three distinct claim types are in play:

- **Phonetic decipherment** — recovering the sound values of signs. *This paper claims none.* We take no position on the language, if any, underlying the system, and our model is compatible with the presence of a limited number of phonetically-spelled elements (see §6.2).
- **Semantic decipherment** — recovering the meanings of individual signs. *This paper claims it only at the functional level*: we identify signs as headers, terminals, numerals, a standard unit, document-class closers — glosses of role, not of word.
- **Functional decipherment** — recovering the rules of the system: what a well-formed document is, what its parts do, how its institutions used it, verified by predictive performance on unseen documents. *This is the claim of this paper, and it is demonstrated quantitatively.*

The precedent for reading a corpus this way is not exotic; it is the foundation of Assyriology. The archaic proto-cuneiform tablets of Uruk are read functionally to this day — as accounts, rations, and inventories whose document grammar, numerical systems, and institutional logic are understood in detail (Nissen, Damerow & Englund 1993) — although almost none of their signs can be pronounced. No one calls proto-cuneiform undeciphered in the sense that matters for history. We argue the Indus corpus has now crossed the same threshold, with one addition the Uruk corpus never received: an out-of-sample validation statistic. A stranger equipped with the specification in Table 2 of this paper could compose a well-formed Indus document, and a parser equipped with its four rules correctly accepts four out of five genuine Indus documents it has never seen while rejecting two out of three scrambled ones. That is the operational meaning of "functional decipherment," and it is a falsifiable one — §5.1a sets out precisely how far that demonstration reaches, and where it stops.

### 1.3 The challenge this paper answers

Farmer, Sproat and Witzel (2004) argued influentially that the Indus signs do not encode speech at all — pointing to the brevity of the inscriptions, the absence of long texts, and sign-frequency behaviour unlike known scripts. The ensuing debate (Rao et al. 2009; Sproat 2010; Yadav et al. 2010) fought largely over a single proxy battlefield: whether conditional-entropy measures could discriminate language from non-language. That debate was never resolvable, because both sides were arguing about what the script *is not*.

This paper accepts the strongest version of the Farmer–Sproat–Witzel observation — the corpus does not behave like transcribed speech — and supplies what their thesis always lacked: **a positive functional model of what the system is instead**, specified to the level of individual sign-classes and institutional conventions, and validated predictively. Where the 2004 paper ends ("not language"), this one begins.

### 1.4 Series context

This is the fifth paper in the Metrological Domain Profiling (MDP) programme, which applies a common falsification-first quantitative method to administrative sign systems: proto-cuneiform, Proto-Elamite, and a first-pass Indus study that discovered the animal–sign semantic locks developed here (Sharman 2026a); the Aegean trilogy of Cretan Hieroglyphic, Linear A, and Linear B, with the Inca khipu as cross-medium proof (Sharman 2026b); and two deep khipu studies establishing the 3D tactile grammar (Sharman 2026c) and the dual-system imperial data network (Sharman 2026d). The khipu work established quantitative benchmarks — notably the informational weight of physical sign variants — that serve here as calibrated comparanda (§3.3). The present study was conducted under the same Glass Box protocol: every finding reproducible from standard-library Python scripts against a released database, every killed hypothesis retained in a falsification registry.

---

## 2. Data and Methods

### 2.1 Primary corpus

The primary dataset (`indus.db`, released with this paper) derives from the Interactive Corpus of Indus Texts lineage (Wells & Fuls; CISI-concordant) and comprises **2,543 inscribed objects, 11,280 sign tokens, and 592 distinct signs in use** (700 sign definitions), from 12 inscribed sites among 52 catalogued. 2,029 objects carry CISI catalogue numbers; 1,622 carry iconography (the animal/scene "icon" field); 835 carry physical dimensions. Mean inscription length is 4.4 signs (max 19). Signs are cited by their ICIT numeric identifiers with a G-prefix (e.g. G740).

### 2.2 Expansion corpus

For out-of-corpus validation we use the *lipi* compilation (yajnadevam/lipi, retrieved 4 July 2026, hash-verified): 5,680 ICIT-numbered, CISI-keyed inscriptions, of which 2,028 overlap the primary corpus by CISI code and roughly 3,100 describe objects absent from it. 4,299 rows additionally carry real excavation findspot fields (area-section, block-house), which we use in §5.4. The expansion corpus shares the ICIT transliteration lineage but was independently compiled; we therefore describe validation against it as *semi-independent* — it answers sample-overfitting objections, not transcription-scheme objections (the latter are addressed separately in §6.3).

### 2.3 The Glass Box protocol

All analyses are standard-library Python (no external dependencies), run read-only against the released database, deterministic under a fixed seed (42), and emit self-contained reports. Every statistical claim in this paper names its script. Null models are explicit throughout: structure-preserving bootstraps for entropy comparisons, per-site random draws for catalogue-clustering, label permutations for contingency effects, and within-document order shuffles for grammar validation.

Two methodological rules were adopted after an adversarial audit of the full findings ledger (4 July 2026) and are applied retroactively to every figure in this paper; a third was added at v2.0 (9 August 2026) and is likewise applied retroactively:

1. **The size-matching rule.** Shannon-type entropy comparisons between groups of unequal sample size are inadmissible unless computed on size-matched bootstrap resamples. Raw deltas overstated effects in this corpus by factors of 2.3× to 12.4×; one previously reported effect (peripheral-site entropy depression) did not survive the correction and is retracted in its original form (§3.2, §6.4).
2. **The gap rule.** For parser validation, the optimisation target is the *gap* between real and null parse rates, never the raw parse rate — a grammar can always raise its raw acceptance by weakening itself until noise parses too. One grammar variant that gained 2.4 raw points while losing 10.3 gap points was rejected on this rule.
3. **The strongest-null rule** (adopted at v2, and the direct descendant of rule 1). A gap is only as meaningful as the null it is measured against, so the reported gap is always the gap against the *strongest* null in an explicit ladder, not the most convenient one. This is the size-matching principle applied to grammar validation: just as raw entropy deltas between unequal groups are inadmissible without a size-matched baseline, a parse-rate gap is inadmissible without a baseline that already reproduces the corpus's low-order statistics. The rule is applied retroactively in §5.1, where v1's shuffle-only headline is demoted to the weakest rung of a five-rung ladder.

### 2.4 Research process

Analyses were designed and executed in a human-directed, multi-model adversarial workflow (the KARP deliberation platform): candidate hypotheses were attacked before acceptance, independent model instances re-derived key statistics from the database, and headline results in §5 were verified figure-for-figure by a second, zero-trust recomputation. The full findings ledger — 161 confirmed findings and a falsification registry of 34 killed or null hypotheses, including two entire interpretive branches (an "instruction manual" reading and a chronometric/time-axis reading) — is released alongside the scripts. Nothing in this paper depends on any analysis that is not in the release.

---

## 3. What the Indus Script Is Not

The positive model of §4 is constrained by a set of quantitative signatures that jointly exclude the two default readings — transcribed speech, and decorative/emblematic marking. All entropy figures below are the size-matched corrected values.

### 3.1 The length–formulaicity inversion

In natural-language corpora, longer texts explore more of the combinatorial space. The Indus corpus does the opposite. Bigram entropy for inscriptions of length ≥ 7 sits **0.150 bits below** the short-docket baseline (−6.2σ, size-matched bootstrap). The extreme tail is starker: the 35 longest inscriptions ("monsters," length > 10) run **0.714 bits below** the docket baseline (−9.6σ). The longer an Indus document, the more it is built from prefabricated formulaic material — the signature of records assembled from a template inventory, and the inverse of the signature of prose.

### 3.2 Formulaicity tracks function, not geography alone

Clay documents (tags, sealings — the *applied* end of the system) are genuinely more formulaic than steatite seals even after size-matching (**−0.355 bits, −6.3σ**), consistent with clay being where standardised forms were stamped out at volume. Among peripheral sites, Lothal (−3.7σ) and Kalibangan (−3.4σ) are genuinely more formulaic than a size-matched hub baseline, while Chanhujo-daro is significantly *more diverse* (+2.2σ), consistent with its independent identification as a specialist craft-production site. We note for the record that an earlier, widely circulated version of the peripheral-entropy claim (a raw −1.244-bit "periphery is formulaic" delta) was 12.4× inflated by sample-size artefact and is retracted; what survives at 4.5σ is a different and more interesting effect — peripheral sites share only 9.1% of their four-sign formulas with the hub inventory against a 22% hub-internal expectation. The periphery is not impoverished; it runs **template dialects** of the shared protocol (§4.5).

### 3.3 Sign variants carry almost no distinct information

If Indus sign variants (ticks, dots, stroke-count elaborations) were independently meaningful — as, by calibrated comparison, khipu cord attributes demonstrably are — then merging them would destroy distinctions. It does not. Collapsing all variant signs into their base forms under two independently compiled allograph tables destroys between **0.42% and 5.74%** of unique formulas (the figure is scheme-dependent; we report the bracket). The khipu benchmark from Paper IV is 27%. Indus allography is at least an order of magnitude below the informational weight of a system that genuinely encodes in physical variants: the signs are a *conventionalised inventory*, tolerant of scribal variation — again the profile of a protocol, not of an open notation.

### 3.4 What was falsified

The falsification registry excludes, with tests documented in the release: summary-ledger readings (long inscriptions are not arithmetic totals of short ones — falsified twice, at unigram and bigram level); an "instruction manual" reading of the long texts (entire branch falsified); any recoverable chronological axis in the corpus as compiled (entire branch falsified); a "tab-key" multi-record reading of the commonest sign (falsified: only 2/35 monsters repeat G740); and — decisively for §4.1 — every form of exclusive institutional vocabulary (§4.1, IF158). The model of §4 is what remained standing after all of this, plus the kill tests of §5, were run against it.

---

## 4. The Model: A Two-Channel Administrative Protocol

### 4.1 Two channels, loosely coupled, with no private vocabulary

An Indus seal carries two information channels. The **icon** (unicorn, zebu, elephant, gaur, rhinoceros, hare, fish, composite "monster," and so on) identifies the issuing institution — in our terminology, the *department* or *office*: the WHO channel. The **sign sequence** specifies the transaction — commodity class, quantity, document class: the WHAT/HOW-MUCH channel.

The two channels are statistically associated but **loosely coupled**: departments have characteristic vocabulary *profiles*, but a systematic corpus-wide scan finds **zero true locks** — not one sign, at any usable frequency, that belongs exclusively to one department. The strongest single test is the Mohenjo-daro "Mint" (§5.3): an office defined by the corpus's largest duplicate batch and an 87.5% site concentration. Even its most concentrated sign (G752: 28 of 44 contexts) leaks to Unicorn, Gaur, and plant-icon documents, and across the entire corpus **no sign attested five or more times is absent from every named department**. No office owns a word. The sign inventory is a *universal accounting code*, shared by every institution in the network; institutional identity lives entirely in the icon channel and the physical format of the object. This is precisely the architecture of a shared protocol with per-institution credentials — and precisely not the architecture of heraldic emblem systems (where marks are identity) or of open writing (where any office could coin private terms).

### 4.2 The record grammar

Positional statistics partition the working sign inventory into three classes: **H** (header-class: ≥ 50% of occurrences document-initial), **T** (terminal-class: ≥ 50% document-final), and **M** (medial/content), with two absorption refinements (pre-header signs; record-opener signs). On the full corpus this yields **35 header-class signs** — dominated by G740 (1,267 tokens), G400 (328), G520 (233), G90, G407, G156, G700 — and **59 terminal-class signs** — dominated by G861 (169), G3 (160), G820 (157), G817 (145), G920 (114).

The document grammar is then astonishingly small:

> **DOCUMENT = RECORD⁺**  **RECORD = [HEADER-run][CONTENT-run][TERMINAL-run]**
>
> **R1.** Header may not follow content within a record (no M→H transition inside a record).
> **R2.** Content may not follow a closer (no T→M transition).
> **R3.** Bound compounds are inviolable: G636→G240 and G321→G407 occur with P = 1.0 in training data and must hold.
> **R4.** No document opens with a numeral (real corpus rate 1.3%; shuffled expectation ≈ 25%).

Long inscriptions are not long sentences; they are **compound documents** — multiple records concatenated, which is why they are *more* formulaic (§3.1), and why the grammar's residual failures concentrate in them (§5.1).

### 4.3 The quantity channel and the standard unit

Stroke signs G1–G10 function as the numeral slot, occurring medially and attaching to adjacent content signs. Their distribution is dominated by G2 at roughly 60% of numeral tokens — a dominance that invited a deflationary rival reading: perhaps "G2" is not a quantity at all but a grammatical default, a case-marker, in which case the HOW-MUCH channel is illusory. This was formally tested as a kill test (§5.2) and rejected: G2's share **covaries with economic context on four independent axes** — by department (Elephant 92% vs no-icon documents 43%, p = 0.001), by material (p < 0.0005, from faience 62% to the copper register's 7%), by document class (the three closers differ, p = 0.019), and most tellingly by header system (§4.4). The coherent reading is that **G2 is the standard consignment unit** — the default lot in which most transactions moved — with departments, materials, and document types deviating from the default in economically sensible directions (ivory almost always standard; copper batches never; audit records rarely). Two further calibrations support the quantity reading: the copper corpus flips its numeral register entirely (G3/G1/G5-dominant, G2 at 7.1% — a distinct accounting genre for batch metal production), and ritual-versus-trade context is the one axis that does *not* modulate the numeral profile (66.7% vs 67.0%) — sacredness does not change lot sizes; commodities do.

### 4.4 Hub conventions: a commerce system and an audit system

The two metropolitan hubs run recognisably different conventions over the same universal code:

- **Mohenjo-daro** is the commerce hub: G740-headed documents, a three-sign "imperial closer" G741→G60→G920 that is 100% terminal and spans five sites and 26 seals, and the network's document-duplication centre (the Mint, §5.3).
- **Harappa** is the audit hub: G700-headed documents (with a G400 livestock tier), *no* dominant terminal convention (183 distinct final signs), records 37% shorter than commerce records — and, decisively, a standard-unit rate of **27.3% inside G700-headed documents against 68.0% inside G740-headed documents (p = 0.0065)**. Audit records rarely deal in standard lots; that single contrast mechanistically explains the long-observed Harappa/Mohenjo-daro statistical differences as a *functional* split, not a cultural one.

Three terminal signs — G817, G820, G861 — define three document classes that differ in content and numeral profile but not physical medium: the system distinguished *kinds of record*, not kinds of object.

### 4.5 The periphery: protocol dialects

Peripheral sites run the same grammar with locally divergent template inventories (§3.2): Lothal's port dockets are near-invariant instantiations of a hub formula (the elephant/ivory docket family, in which a single Mohenjo-daro steatite seal and ten Lothal clay tags carry the same four-sign form), while Chanhujo-daro's craft context generates genuinely more diverse records. The network is one protocol with regional dialects — which is what a real, used, multi-site system looks like, and what a decorative convention does not.

### 4.6 The specification

Table 2 (the "IOS specification") assembles §§4.1–4.5 into a single page: slot sign-sets with frequencies, the four rules, the bound compounds, the numeral slot with its copper register flip, hub conventions, and document classes. It is the paper's central claim in its most falsifiable form: *this is how you write an Indus document.*

---

## 5. Validation

A model of this kind earns belief in only one way: prediction. This section reports the grammar's performance on documents it never saw, the kill tests it survived, and the physical evidence that anchors the statistics to archaeology.

### 5.1 In-corpus holdout: the lock metric

Across 20 random 80/20 train/test splits (2,074 inscriptions of length ≥ 3), a grammar derived from each training split parses **78.8% ± 1.9%** of held-out inscriptions. The shuffled-order null — the same held-out documents with sign order randomised — parses at **27.1% ± 2.2%**. The gap is **+51.6 points**: four positional rules recover the structure of four out of five unseen documents while rejecting nearly three out of four scrambled ones. (We drop the sigma framing carried in v1.0. The dispersion across splits is not an independent standard error — the same documents recur in every split — so it describes stability under resampling, not significance against a null distribution.) Rule-level residuals concentrate exactly where the model says they should: R1/R2 failures cluster in long compound documents (54% of length-10+ inscriptions carry at least one), the expected signature of multi-record concatenation and peripheral dialect divergence. Bound compounds (R3) break on 0.1% of unseen texts. We report, per the gap rule (§2.3), that a superficially better variant grammar (raw 81.2%) was rejected because its null rose to 39.9% — it had been weakened until noise parsed.

To our knowledge this is the **first out-of-sample machine-parseability figure ever produced for the Indus script.**

### 5.1a The null ladder: what the four rules actually encode

The shuffled null answers one question — is there order information in these documents? — and answers it decisively. It cannot answer a second and harder one: is that order information anything more than the corpus's own low-order statistics? The objection is sharp, and it is the objection this programme's own methodology demands we run: the sign classes are *defined* by positional marginals, and an order-destroying null destroys precisely those marginals. A large gap is close to guaranteed by construction.

We therefore built a graded ladder of nulls, each strictly better informed than the last, and re-measured the same grammar against every rung (IF162–IF163; `indus_if162_null_battery.py`, `deepcheck2.py`). All conditions use the identical derivation, parameters and seed as §5.1.

| Null model (in-corpus, 20 × 80/20) | Parse rate | Gap vs real (79.2%) |
|---|---|---|
| Order shuffle (v1.0 headline) | 27.3% | +51.9 |
| Unigram — signs drawn iid from train frequencies | 33.1% | +46.1 |
| Markov-1 — train first-position + bigram transitions | 68.9% | +10.3 |
| Markov-1 with END-aware final emission | 70.9% | +8.3 |
| Positional-marginal — first/middle/last distributions only | 71.8% | +7.4 |
| **Markov-1 with an absorbing END state, length-matched** | **82.9%** | **−3.7** |

Figures in this table are drawn from two scripts (`indus_if162_null_battery.py` / `deepcheck.py`, and `deepcheck2.py`) whose random streams are consumed in different orders; individual rates vary by up to ±0.4 points between them, and the real-document rate accordingly reads 78.9–79.2% depending on the script. Nothing in the interpretation turns on that spread. Every figure is reproducible under seed 42 via `run_all.py`.

The result is unambiguous and it goes against the grammar. A first-order chain that knows only which signs open documents, which signs follow which, and how documents *end* satisfies R1–R4 slightly **better than the Indus corpus does**. The earlier Markov figure (+10.3) was largely an artefact of a generator with no end state: lacking any notion of document termination, it transitioned into terminal-class signs at natural rates and then continued, manufacturing R2 violations no scribe would produce. Correcting that single omission reverses the sign of the gap.

Two controls confirm the derivation itself is sound rather than vacuous. A grammar derived from **order-scrambled training data** classifies only ~10 header/terminal signs against the real 59, and its discriminative gap collapses from +51.9 to +7.1 — real sign order is required to recover classes at all. **Permuting the H/M/T labels** across the inventory while preserving class sizes retains just 10% of the real assignment's gap — the specific assignment does the work, not the shape of the partition. The grammar is real; it is simply not deeper than first order.

Rule ablation localises where its discriminative content sits. Against the Markov-1 null, **R2 alone retains 104% of the full-rule gap**, while removing R2 leaves +0.5. R1 fails on 966 real documents and 944 Markov-generated ones — as a discriminator it carries essentially nothing, though it remains a true regularity of the corpus (about 9.5% of real documents violate it). What R1–R4 jointly detect, and what R2 detects almost single-handedly, is **terminal anticipation**: documents in this corpus are built to end, and end in a constrained way.

**The verdict, stated plainly.** The four rules are a compact, legible, falsifiable summary of the protocol's end-conditioned first-order structure. They do not encode structure beyond it. We report this in preference to the +51.6 headline because the pre-registered gap rule (§2.3) requires the strongest null, and because a result this easy for a reviewer to reproduce is better found by its author.

This is not a retreat from the paper's thesis; it is the sharpest evidence for it. A rigid administrative protocol *ought* to be statistically shallow. Natural language is not: no first-order chain over English words reproduces English grammaticality, because language carries long-range dependency by design. The Indus corpus is reproduced almost exactly by a bigram chain that knows how to stop. That is what a form looks like — a template with a fixed opening, a constrained body, and a mandatory closer — and it is not what prose looks like. The finding that the specification is *low-order* is a positive characterisation of the system, and it is the outcome the operating-system reading predicts.

We note the residual honestly: the end-conditioned chain exceeds the real corpus by 3.7 points in-corpus and 7.7 out of corpus. Real inscriptions are damaged, occasionally misread, and carry scribal variation that an idealised generator does not; the excess is a reasonable estimate of the corpus's empirical noise floor, though we have not isolated how much of it is physical damage rather than variation.

### 5.1b Structure the grammar does not capture

The ladder measures what the rules encode. A separate test asks what they miss. Reducing every inscription to its class sequence (H/M/T plus an end marker) and testing whether class at position *i* depends on class at *i*−2 given *i*−1, against length-matched Monte Carlo replicates drawn from an end-conditioned first-order class chain, gives **G² = 710.8, p ≤ 0.005** (IF164). The dependence is not a mixture artefact: it survives stratification by site (Mohenjo-daro G² = 386.7; Harappa 244.3; peripheral sites pooled 77.6; every stratum far above its own Monte Carlo maximum of ~40).

The sign-level version of this question is not answerable on 11,280 tokens — a trigram model over 592 signs backs off on 35% of contexts, so its agreement with the bigram model is a statement about estimability, not about the script. The class-level version has a four-symbol alphabet and 64 contexts, and is fully estimable.

So the corpus contains genuine second-order structure in its class sequences, and the four rules do not capture it. We flag this as the most productive open lead in the present release rather than claiming it: identifying which (c₁,c₂)→c₃ transitions carry the G², and whether they correspond to record-internal template structure or to a candidate fifth rule, is deferred to future work. A related and weaker lead is registered in §6.3.

### 5.2 Out-of-corpus validation: the frozen grammar

The decisive test removes the corpus itself from the loop. The grammar was derived once from the full primary corpus (27 header signs, 44 terminal signs, 2 compounds under the training thresholds), frozen, and applied unchanged to expansion-corpus inscriptions describing objects absent from the primary corpus. On the strict holdout — **959 inscriptions whose CISI catalogue identities guarantee zero object overlap** — the frozen grammar parses **80.3% against a shuffled null of 38.2% (gap +42.1)**. The real-document parse rate out of corpus (80.3%) is statistically indistinguishable from the in-corpus figure (78.8%): the grammar is a property of the writing system, not of our sample. A deliberate leakage audit (released with the scripts) confirmed the strict figure is conservative: the excluded, provenance-uncertain rows parse *worse* (72.1%), so any residual contamination in looser holdout definitions deflates rather than inflates the result. (The higher out-of-corpus null — 38% vs 27% — reflects the expansion holdout's shorter average documents, on which random orders collide with the grammar's permissive slots more often; the gap, per §2.3, is the honest metric.)

The null ladder of §5.1a was re-run on this same strict holdout, with the grammar frozen on the primary corpus and every null fitted on the primary corpus alone (`deepcheck3.py`). Real documents parse at 80.3%; the positional-marginal null reaches 77.7%, Markov-1 without an end state 76.2%, and **Markov-1 with an absorbing END state 88.0% — a gap of −7.7**, roughly twice the in-corpus margin. The out-of-corpus story is therefore the same story, told more emphatically: the frozen grammar generalises to unseen material exactly as v1.0 reported, and what it generalises *is* end-conditioned first-order structure. Both facts are properties of the writing system rather than of our sample, which is the substantive claim §5.2 was always making.

### 5.3 Physical anchors I: batch production

Statistics acquire archaeological weight when they predict the dirt. CISI catalogue numbers broadly track excavation accession order, so identical documents manufactured or archived together should sit at adjacent numbers. Testing all 153 duplicate-formula groups — after first separating 38 multi-site "distributed formulas" (shared protocol vocabulary, not manufacture) from 81 single-site, single-material batch candidates — **34 of the 81 candidates (42%) are significantly tighter in accession space than random draws of the same size from the same site's full catalogue pool (p < 0.05)**. Several are unanswerable: three-copy formula groups at *literally consecutive* catalogue numbers (observed mean gap 1.0 against site nulls of 440–900), and the corpus's largest batch — the 29-copy Mint formula G740→G752→G615→G503, 87.5% concentrated at Mohenjo-daro — clusters at p < 0.001. Identical documents were physically made and deposited in batches: the protocol had a print shop. (One earlier batch claim is corrected in passing: an eight-copy Kalibangan terracotta formula is batch-*written* but not accession-clustered, p = 0.188.)

### 5.4 Physical anchors II: the geography of the bureaucracy

Do the icon-defined departments occupy physical space? In catalogue-accession terms, emphatically: at both hubs, departments concentrate in accession blocks far beyond permutation chance (Mohenjo-daro 40.2%, Harappa 29.8% mean maximum-block concentration; both p < 0.0005), with individual signatures like the Hare office at 67% within one fifty-number block — and the Mint and the Anthropomorphic office sitting in the *same* block. Because accession order is only a proxy for findspot (a museum-cataloguing rival explanation exists), the test was re-run on real excavation area-sections from the expansion corpus. At **Harappa the result strengthens: 31.1%, p < 0.0005 on actual named trenches** (the Mult consortium office concentrated in E-Trench 11; Rhinoceros in the F-Granary area; Humped bull in F-Trench I) — the curatorial explanation is ruled out at that hub, and the departments of §4.1 were, physically, *offices*: people processing one commodity class in one part of the city. At Mohenjo-daro the concentration magnitude replicates almost exactly (41.3%) but does not reach significance under the coarser real-area binning available (p = 0.17); we therefore claim ancient spatial organisation as demonstrated at Harappa and consistent-but-unproven at Mohenjo-daro (§6.4).

### 5.5 Kill tests and corroborating detail

Beyond the grammatical-default kill test (§4.3) and the size-matching audit (§2.3, §3), the model survived targeted attempts on its remaining joints, several of which returned unexpected positive detail. The rare multi-numeral long documents resolve into exactly **four seals (111, 1020, 2757, 3047) that itemise quantities across different functional sign-classes** — the only multi-line invoices in the civilisation, with seal 111 carrying three quantified line-items. The export test finds the standard-unit rate statistically identical at origin and port on the ivory route (100% vs 81.8%, p = 0.48, low power): the protocol travelled unchanged. And the search for a Mint logogram (§4.1) returned the model's strongest null: no office owns a sign — a falsification that confirms the architecture more powerfully than a positive result could have.

---

## 6. Discussion

### 6.1 What has been shown

Taken together: a sign system whose entropy falls as documents lengthen; whose variants carry an order of magnitude less information than a true attribute-encoding system; whose inventory is shared by every institution with no private vocabulary; whose documents obey a four-rule record grammar that generalises out-of-sample and out-of-corpus, and which a graded null ladder characterises precisely as a specification of end-conditioned first-order structure — statistically shallow, exactly as a rigid protocol should be, and demonstrably not the profile of connected speech; whose class sequences nonetheless carry second-order dependence the present rules leave uncaptured; whose quantity marks respond to commodities, materials, and document types but not to sanctity; whose identical documents were manufactured in physical batches; and whose commodity offices occupied real trenches in at least one hub city. Every element of that sentence is a released, reproducible computation. The parsimonious description of such a system is the one in our title: an operating system — a rigid shared standard through which a distributed network of institutions authorised, recorded, and audited transactions.

### 6.2 The phonetic islands concession

Nothing in this model excludes limited phonetic content. Proper names — of persons, offices, or places — are exactly where administrative systems worldwide first admit rebus spelling, and several long-standing proposals for phonetic readings of specific Indus sign clusters are compatible with our architecture: they would live in the CONTENT slot as spelled identifiers inside a non-linguistic document frame, as they do in proto-cuneiform. The functional decipherment is agnostic about, and unthreatened by, phonetic islands; what it excludes is the reading of the corpus as transcribed connected speech.

### 6.3 Limitations

Six limitations bound the claims. **(i) Tokenization.** All results inherit the ICIT segmentation of signs. Our internal atomicity battery shows the two bound compounds behave as single graphemes with asymmetric binding (the profile of a diacritic or determinative on a free sign) — a structural finding robust to either segmentation — but a full cross-check of the six load-bearing sign identities against the Mahadevan (1977) concordance remains open at the time of writing and is registered as the release's one open item. **(ii) Semi-independence of the validation corpus.** The expansion corpus shares the ICIT transliteration lineage; §5.2 answers sample-overfitting, not scheme-dependence. **(iii) The Mohenjo-daro spatial result** is significant only in accession-proxy terms (§5.4); we do not claim curatorial explanations are excluded corpus-wide. **(iv) Small strata.** Several corroborating tests (export invariance; faience metrology) run on single-digit token counts and are reported as consistent-with, never as proof. **(v) Rule selection was not blind to the corpus.** This is the most consequential limitation and it is newly stated at v2. The 80/20 protocol of §5.1 protects the *learned classes* — thresholds and class assignments are re-derived from each training split — but it does not protect the *choice of rules*. R1–R4 were arrived at iteratively while looking at the full corpus, so the rule set itself is fitted to material the holdout was meant to exclude. This inflates every parse-rate gap we report by an unmeasured amount, and it cuts in the same direction as the null-model problem addressed in §5.1a; that the end-conditioned chain still outperforms a corpus-informed rule set is, if anything, a stronger result for the null than the figures alone convey. The clean fix is replication of the frozen rules against an independently compiled sign concordance, and the Mahadevan (1977) cross-check registered under (i) is that test. Until it is run, the parse-rate figures should be read as upper bounds. **(vi) An unestablished lead.** Broken out by document length against the end-conditioned null, real inscriptions of ten or more signs parse 21.9 points *above* it, while shorter documents parse below — and real documents hold a near-constant per-position violation hazard (p ≈ 0.064) where the null's accelerates with length. This would be the signature of genuine multi-record concatenation (§4.2). It is not established: bootstrapping over documents rather than splits gives a 95% interval of [0.0, +42.4] on 59 long documents corpus-wide. We register it as a lead, not a finding.

### 6.4 Corrections and the falsification registry

This paper reports the corrected, size-matched effect sizes throughout, and we itemise the corrections in the release: three headline entropy effects survived at honest magnitudes 2.3–4.4× smaller than first computed; one (peripheral entropy depression) died and was reframed on separate surviving evidence; one celebrated site-level result (Nausharo as "most formulaic site") proved to be a pure sample-size artefact and is withdrawn. Version 2.0 adds the largest correction in the series: the claim that the record grammar encodes structure beyond first-order transition statistics is killed by the null ladder of §5.1a, the +51.6 headline is demoted to the weakest rung, and the sigma framing is withdrawn as inapplicable. The pattern is by now familiar to this programme — the IF66 peripheral-entropy correction of v1.0 had exactly this shape, with one leg dying and a different, more interesting effect surviving on separate evidence — and we regard its recurrence as the protocol working rather than as an isolated embarrassment. The registry now holds 34 falsified or null results, including two complete interpretive branches. We regard the registry as co-equal in value with the findings: a model that has never killed anything has never been tested.

### 6.5 Relation to prior debate

To Farmer, Sproat and Witzel: we believe this paper is the constructive completion of your argument — the corpus is not transcribed speech, *and here is the tested account of what it is.* To the entropy debate (Rao et al. 2009 and responses): conditional-entropy discrimination is complemented, not settled, by out-of-sample parseability; the question "does it behave like language?" gives way to "what order of statistical structure do its rules require?", which §5.1a answers with a measurement rather than a proxy — first order plus terminal anticipation, with second-order class dependence still unaccounted for. We take that to vindicate the general instinct of the Farmer–Sproat–Witzel position while giving it a constructive form, and to caution against any reading of this corpus that requires long-range dependency. To the decipherment tradition from Mahadevan and Parpola onward: the concordances and positional analyses of that tradition are the foundation this work computes upon; the functional reading returns the favour by specifying exactly which slots any future phonetic proposal must inhabit.

---

## 7. Conclusion

For a century the Indus script has been framed as a locked door: a language with no bilingual, a literature with no long texts, a voice we cannot hear. The reframing offered here is that the door was never a door. The corpus is the working paperwork of a continental trade network — headers, quantities, closers, offices, audits, batch-printed forms — governed by rules simple enough to fit on one page and strong enough to parse four of five documents their deriver never saw. We cannot hear the Indus people speak, and this paper does not pretend to. But we can now read their system: who could issue a document, what a valid one looked like, how its quantities moved, where its offices sat, and how two great cities divided commerce from audit. In the sense that matters for history — the sense in which the Uruk tablets are read — the Indus script is no longer undeciphered.

Everything required to check that sentence — the database, thirty-seven scripts, the 161-finding ledger, and the 34-entry falsification registry — is released with this paper. The strongest claim we make is the one any reader can now test in an afternoon: run it.

---

## Data and Code Availability

The complete Glass Box release accompanies this paper: `indus.db` (SQLite), all analysis scripts (Python 3 standard library only, deterministic, seed 42), per-script reports, the expansion-corpus fetch script with content hashes, and **Supplementary Material S1: the full findings audit** (`MDP_Paper_V_Findings_Audit.md` — the complete 161-finding ledger with graph node cross-references, the corrections table, and the full 34-entry falsification registry). Repository: https://github.com/souldriver007/mdp-ancient-scripts (folder `paper-v-indus`; clone and run `python run_all.py`). The v2.0 null-model work adds four scripts to the release: `indus_if162_null_battery.py` (six-condition ladder with scrambled-train and class-permutation controls), `deepcheck.py` (sparsity audit, order-2 sign-level test, length and rule breakdown), `deepcheck2.py` (END-aware nulls, rule ablation, hazard fit, class-level trigram test) and `deepcheck3.py` (the ladder on the out-of-corpus holdout). All four are stdlib-only, run read-only, and are wired into `run_all.py`. Figures 1–5 are generated by `scripts/make_figures.py`, likewise stdlib-only, as plain SVG. Expansion-corpus data are distributed via a hash-verified fetch script rather than bundled; they derive from the yajnadevam digital ICIT extraction (acknowledged since Sharman 2026a) and the ICIT lineage of Wells & Fuls.

## Acknowledgements

This work computes upon the corpus-building labour of generations: the Corpus of Indus Seals and Inscriptions (CISI), the Interactive Corpus of Indus Texts lineage of Bryan Wells and Andreas Fuls, the concordances of Iravatham Mahadevan and Asko Parpola, and the yajnadevam *lipi* compilation used for out-of-corpus validation. Analyses were designed and executed in a human-directed, multi-model AI deliberation workflow on the author's KARP research platform, in which independent large language model instances (Anthropic Claude, Google Gemini, xAI Grok) proposed, attacked, and cross-verified hypotheses under the Glass Box protocol; every finding reported here is independently reproducible from the released standard-library scripts, and responsibility for all claims rests with the author.

## References

- Farmer, S., Sproat, R., & Witzel, M. (2004). The collapse of the Indus-script thesis: The myth of a literate Harappan civilization. *Electronic Journal of Vedic Studies*, 11(2), 19–57.
- Kenoyer, J. M. (1998). *Ancient Cities of the Indus Valley Civilization.* Oxford University Press.
- Mahadevan, I. (1977). *The Indus Script: Texts, Concordance and Tables.* Archaeological Survey of India.
- Nissen, H. J., Damerow, P., & Englund, R. K. (1993). *Archaic Bookkeeping: Early Writing and Techniques of Economic Administration in the Ancient Near East.* University of Chicago Press.
- Parpola, A. (1994). *Deciphering the Indus Script.* Cambridge University Press.
- Possehl, G. L. (2002). *The Indus Civilization: A Contemporary Perspective.* AltaMira Press.
- Rao, R. P. N., Yadav, N., Vahia, M. N., Joglekar, H., Adhikari, R., & Mahadevan, I. (2009). Entropic evidence for linguistic structure in the Indus script. *Science*, 324(5931), 1165.
- Sharman, A. (2026a). Metrological Domain Profiling: A Computational Approach to Administrative Architectures in Proto-Cuneiform, Proto-Elamite, and the Indus Valley Script. SoulDriver Research. DOI: 10.17613/mmjdt-ba806.
- Sharman, A. (2026b). Metrological Domain Profiling II: Functional Economic Ontologies from the Aegean Bronze Age to the Inca Empire. SoulDriver Research. DOI: 10.17613/q536f-0wa13.
- Sharman, A. (2026c). Metrological Domain Profiling III: Reconstructing the 3D Tactile Grammar of the Inca Khipu. SoulDriver Research. DOI: 10.17613/c97d4-pgs78.
- Sharman, A. (2026d). Metrological Domain Profiling IV: Dual Systems, Redundant Channels, and the Imperial Data Network of the Inca Khipu. SoulDriver Research. DOI: 10.17613/2d7r8-26m93.
- Sproat, R. (2010). Ancient symbols, computational linguistics, and the reviewing practices of the general science journals. *Computational Linguistics*, 36(3), 585–594.
- Wells, B. K. (2011). *Epigraphic Approaches to Indus Writing.* Oxbow Books.
- Yadav, N., Joglekar, H., Rao, R. P. N., Vahia, M. N., Adhikari, R., & Mahadevan, I. (2010). Statistical analysis of the Indus script using n-grams. *PLoS ONE*, 5(3), e9506.

---

### Table 1 — Headline validation figures (all corrected/size-matched; scripts named in release)

| Test | Real | Null | Gap / Effect | Source |
|---|---|---|---|---|
| In-corpus holdout parse (20 × 80/20) | 78.8% ± 1.9% | 27.1% ± 2.2% (shuffled — weak null, see ladder) | +51.6 | IF151 |
| In-corpus vs **end-conditioned Markov-1** (strongest null) | 79.2% | 82.9% | **−3.7** | IF163 |
| Out-of-corpus frozen grammar (strict, n = 959) | 80.3% | 38.2% (shuffled — weak null) | +42.1 | IF161 |
| Out-of-corpus vs **end-conditioned Markov-1** | 80.3% | 88.0% | **−7.7** | IF163 |
| Rule ablation: R2 alone vs full rule set (Markov-1 gap) | — | — | R2 retains 104%; no-R2 leaves +0.5 | IF162 |
| Class-sequence order-2 dependence (length-matched MC) | G² = 710.8 | order-1 class chain | p ≤ 0.005; survives site stratification | IF164 |
| Length ≥ 7 entropy vs dockets | — | — | −0.150 bits (−6.2σ) | IF152/EA2 |
| Monsters (len > 10) entropy vs dockets | — | — | −0.714 bits (−9.6σ) | IF152/EA1 |
| Clay vs steatite entropy | — | — | −0.355 bits (−6.3σ) | IF152/EA5 |
| Allograph collapse loss | 0.42–5.74% | khipu benchmark 27% | ≥ 5× below | IF144/IF144b |
| G2 covariance (dept / material / class / header) | — | — | p = 0.001 / <0.0005 / 0.019 / 0.0065 | IF153 |
| Batch accession clustering | 34/81 groups | per-site random draws | 42% at p < 0.05 | IF154 |
| Departments × real trenches (Harappa) | 31.1% | label permutation | p < 0.0005 | IF156b |

### Table 2 — The Indus Operating System specification (IF160)

```
DOCUMENT = RECORD+        RECORD = [HEADER-run][CONTENT-run][TERMINAL-run]

RULES
R1  no HEADER after CONTENT within a record        R3  bound compounds hold (P = 1.0):
R2  no CONTENT after a TERMINAL                        G636->G240, G321->G407
R4  no document opens with a numeral (G1-G10)

SLOTS
HEADER   35 signs: G740(1267) G400(328) G520(233) G90(109) G407(100)
                    G156(80) G700(74) G151(67) G617(59) ...
TERMINAL 59 signs: G861(169) G3(160) G820(157) G817(145) G920(114)
                    G503(66) G692(52) ...
NUMERAL  G1-G10, medial; modal G2 = STANDARD CONSIGNMENT UNIT;
         register flips on copper (G3/G1/G5-dominant, G2 -> 7.1%)

HUB CONVENTIONS
Mohenjo-daro (commerce): header G740 | imperial closer G741->G60->G920
                         (5 sites, 26 seals) | the Mint (87.5% site-conc.)
Harappa (audit):         header G700 (+G400 livestock tier) | no dominant
                         terminal (183 last-signs) | records 37% shorter |
                         standard-unit rate 27.3% vs commerce 68.0%

DOCUMENT CLASSES  G817 / G820 / G861 closers — distinct content and
                  numeral profiles; independent of physical medium

TWO-CHANNEL       icon = WHO (office)  |  script = WHAT / HOW MUCH
                  loose coupling; zero exclusive signs; no office owns
                  any vocabulary; peripheral sites run template dialects
```

*Figures 1–5 (record-grammar schematic; null ladder and parse rates; G2 covariance panel; batch production in accession space; Harappa department × trench matrix) are generated by `scripts/make_figures.py` and written to `figures/` as SVG. Figures 4 and 5 are computed directly from `indus.db` and the expansion corpus rather than transcribed from the text, so they reproduce or fail with the rest of the release.*

---

## Appendix A — Claim–Evidence Crosswalk

Every substantive claim in this paper, mapped to its finding ID(s) in the released ledger (Supplementary S1) and the script that computes it. Finding IDs follow the ledger convention (WFn = Wonder session; IFn = Indus finding; EA = entropy-audit battery; b-suffix = independent replication).

| § | Claim | Finding(s) | Script |
|---|---|---|---|
| 3.1 | Length–formulaicity inversion (−0.150 bits, −6.2σ) | IF55, IF152/EA2 | indus_entropy_sizematch.py |
| 3.1 | Monster entropy depression (−0.714 bits, −9.6σ) | IF60, IF152/EA1 | indus_entropy_sizematch.py |
| 3.2 | Clay more formulaic than steatite (−0.355 bits, −6.3σ) | WF5, IF152/EA5 | indus_entropy_sizematch.py |
| 3.2 | Lothal/Kalibangan formulaic; Chanhujo-daro more diverse | IF152/EA6, IF63 | indus_entropy_sizematch.py |
| 3.2 | Peripheral template dialects (9.1% vs 22% 4-gram overlap, 4.5σ) | IF66 (revised), IF152/EA4 | indus_entropy_sizematch.py |
| 3.3 | Allograph collapse bracket 0.42–5.74% vs khipu 27% | IF144, IF144b | indus_headline_battery.py; indus_if144b_xlits_allograph.py |
| 3.4 | Summary-ledger reading falsified (unigram + bigram) | IF50 | indus_phase4.py |
| 3.4 | Instruction-manual branch falsified | IF110–IF114 | indus_seed_instruction.py |
| 3.4 | Chronometric branch falsified | IF120–IF124 | indus_chronometric.py |
| 4.1 | Two-channel architecture; loose coupling; zero exclusive signs | IF100, IF105, IF125 | indus_thread_pull.py; indus_admin_protocol.py; graph semantic_lock_scan |
| 4.1 | No office owns a sign (Mint-logogram null) | IF158 | indus_final_integrity.py |
| 4.2 | Record grammar: classes, R1–R4, multi-record model | IF151, IF160 | indus_holdout_parse.py; indus_final_integrity.py |
| 4.3 | G2 = standard consignment unit; 4-axis covariance | IF153, IF68, WF8 | indus_g2_variance.py |
| 4.4 | Hub conventions: imperial closer; audit hub; 183 last-signs; 37% shorter | IF65, IF72, IF108, IF116, IF127 | indus_phase6.py; indus_combined.py; indus_push90.py |
| 4.4 | Audit vs commerce standard-unit split (27.3% vs 68.0%) | IF153(f) | indus_g2_variance.py |
| 4.4 | Three document classes independent of medium | IF75, IF133, IF153(d) | indus_push90.py; indus_physical_logistics.py |
| 4.5 | Lothal docket family; one formula both ends of route | WF1, WF2, IF100, IF146 | mdp_matched_pairs.py; indus_physical_logistics.py |
| 5.1 | Lock metric: 78.8 vs 27.1, +51.6; v4 rejected on gap rule | IF151 | indus_holdout_parse.py |
| 5.1a | Null ladder; scrambled-train and class-permutation controls; rule ablation | IF162, IF163 | indus_if162_null_battery.py; deepcheck.py; deepcheck2.py |
| 5.1a | End-conditioned Markov-1 exceeds the corpus (−3.7 in-corpus) | IF163 | deepcheck2.py |
| 5.1b | Class-sequence order-2 dependence, site-stratified (G² = 710.8) | IF164 | deepcheck2.py |
| 5.2 | Out-of-corpus null ladder; end-conditioned null −7.7 at n=959 | IF163 | deepcheck3.py |
| 6.3 | Long-document lead vs end-conditioned null (+21.9, CI [0.0, 42.4], n=59) | IF163 | deepcheck2.py |
| 5.2 | Frozen grammar out-of-corpus: 80.3 vs 38.2 (strict n=959); leakage audit | IF161 | indus_if161_frozen_grammar_lipi.py; indus_if161_leakage_check.py |
| 5.3 | Batch clustering 34/81 at p<0.05; consecutive accession runs | IF154 (IF89 corrected; supersedes IF109) | indus_cisi_findspot.py |
| 5.4 | Departments × accession blocks (both hubs p<0.0005) | IF156 | indus_final_integrity.py |
| 5.4 | Departments × real trenches at Harappa (p<0.0005) | IF156b | indus_if156b_real_room.py |
| 5.5 | Four complex manifests (seals 111, 1020, 2757, 3047) | IF157, IF111, IF106 | indus_final_integrity.py |
| 5.5 | Export invariance null (p=0.48, low power) | IF159 | indus_final_integrity.py |
| 6.3 | Compound atomicity; asymmetric binding | IF150, IF155 | indus_information_density.py; indus_final_integrity.py |

## Appendix B — Falsification Registry (summary)

Major entries; the complete 34-entry registry with test details is Supplementary S1 §3/§9. A model that has never killed anything has never been tested; the following were killed.

| Hypothesis | Test outcome | Ref |
|---|---|---|
| Long inscriptions are summary ledgers (totals of short ones) | Falsified twice, unigram and bigram level | IF50 |
| Long inscriptions are instruction sequences | Entire branch falsified | IF110–IF114 |
| The corpus contains a recoverable chronological axis | Entire branch falsified | IF120–IF124 |
| G740 functions as a "tab key" between records | Falsified (2/35 monsters repeat it) | IF52 |
| Monsters encode multi-department transactions | 0/35 contain multi-animal bigrams | WF10 |
| The Mint holds a private logogram | No office-exclusive sign exists at n≥5 | IF158 |
| G2 is a grammatical default / case marker | Rejected: covaries on 4/5 economic axes | IF153 |
| Peripheral sites have depressed entropy | Raw −1.244 bits was 12.4× size-artefact; retracted, reframed as template divergence | IF66/EA3–4 |
| Nausharo is the "most formulaic site" (H2=0.876) | Pure n=17 sample-size artefact; withdrawn | EA6 |
| Kalibangan terracotta batch was deposited as a batch | Not accession-clustered (p=0.188) | IF89/IF154 |
| Indus allography is khipu-equivalent (27% class) | ≥5× below benchmark under two independent schemes | IF144/IF144b |
| **R1–R4 encode structure beyond first-order transition statistics** | **Killed.** A Markov-1 chain with an absorbing END state, length-matched, parses 82.9% against the corpus's 79.2% in-corpus and 88.0% against 80.3% out-of-corpus. The v1.0 shuffle-only gap was measured against the weakest available null | IF162/IF163 |

---
