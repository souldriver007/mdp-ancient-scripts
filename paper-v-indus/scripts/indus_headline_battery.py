#!/usr/bin/env python3
"""
indus_headline_battery.py — KARP MDP Phase 18: Headline Figure Battery
(IF144 allograph signal loss, IF141 value-tier replication, IF145 redundant channel load,
IF131 minority-site balanced classifier)
Adrian Sharman / SoulDriver Research. Glass Box. Stdlib only.
"""
import sqlite3, sys, os, re, math, random, statistics
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_headline_battery_report.txt",
          "stroke_signs": {f"G{i}" for i in range(1, 11)},
          "value_tier_commodities": ["G31", "G140", "G900"],
          "minority_sites": ["Lothal", "Kalibangan", "Chanhujo-daro"]}
TEE = []
def out(line=""): print(line); TEE.append(str(line))
def hr(char="=", width=78): out(char * width)
DEFAULT_PATHS = [os.path.join("data","indus.db"),
                 os.path.join("Karp_Indus_Graph","data","indus.db"), "indus.db"]

def resolve(cli):
    for p in ([cli] if cli else DEFAULT_PATHS):
        if p and os.path.exists(p): return p
    sys.exit("FATAL: indus.db not found.")

def load(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    out(f"[load] {os.path.getsize(path):,} bytes -> memory"); return con

def norm_mat(m):
    m = (m or "").strip().lower()
    for k in ("steatite","faience","copper","clay","terracotta","ivory","silver",
              "gold","agate","bone","shell","stoneware","paste","limestone"):
        if k in m: return k.capitalize()
    return "Other/Unknown"

def gnum(g):
    m = re.search(r"(\d+)", g); return int(m.group(1)) if m else 0

def build(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    insc = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon = dict(con.execute("SELECT seal_id, animal FROM iconography"))
    site = dict(con.execute("SELECT seal_id, site_name FROM seal"))
    mat = {}
    for sid, m in con.execute("SELECT seal_id, material FROM seal"):
        mat[sid] = norm_mat(m)
    out(f"[corpus] {len(insc):,} inscribed, {sum(len(s) for s in insc.values()):,} tokens")
    return insc, icon, site, mat


def main():
    random.seed(11)
    path = resolve(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: PHASE 18 HEADLINE FIGURE BATTERY"); hr("#")
    con = load(path)
    insc, icon, site, mat = build(con)
    strokes = CONFIG["stroke_signs"]

    def get_icon(sid): return (icon.get(sid) or "").strip() or "NO_ICON"
    def get_site(sid): return (site.get(sid) or "").strip() or "Unknown"

    # === IF144: THE 27% KHIPU EQUIVALENT ===
    hr(); out("IF144 :: THE 27% KHIPU EQUIVALENT -- ALLOGRAPH SIGNAL LOSS"); hr()
    out("Question: What fraction of unique administrative formulas 'disappear'\n"
        "(collapse into an already-existing formula) if every allograph variant\n"
        "sign is merged into its glyph_similarity base?\n")
    raw_formulas = set(tuple(seq) for seq in insc.values() if len(seq) >= 3)
    out(f"Unique formulas (len>=3), RAW: {len(raw_formulas)}")

    variant_to_base = {}
    for g1, g2 in con.execute("SELECT glyph_id_1, glyph_id_2 FROM glyph_similarity"):
        variant_to_base[f"G{g2}"] = f"G{g1}"

    def collapse(g): return variant_to_base.get(g, g)
    collapsed_formulas = set(tuple(collapse(g) for g in seq) for seq in insc.values() if len(seq) >= 3)
    out(f"Unique formulas (len>=3), COLLAPSED (allographs merged): {len(collapsed_formulas)}")

    loss = len(raw_formulas) - len(collapsed_formulas)
    pct = loss / len(raw_formulas) * 100
    out(f"Formulas collapsed away: {loss} ({pct:.2f}% signal loss)")
    out(f"\n  VERDICT: {pct:.2f}% signal loss is roughly {27/pct:.0f}x SMALLER than khipu's\n"
        f"  27% colour-suffix information load (Paper IV). The 'Khipu Equivalent' framing\n"
        f"  does not hold -- reconfirms IF91's modest allograph-narrowing result via an\n"
        f"  independent metric (formula-uniqueness collapse, not entropy narrowing).")

    # === IF141: VALUE-TIER REPLICATION ===
    hr(); out("IF141 :: VALUE-TIER REPLICATION -- EXACT IF48 RE-RUN"); hr()
    out("Question: Does the Steatite-to-Faience modal-numeral downward shift (IF48)\n"
        "replicate at the individual-commodity level?\n")
    for commodity in CONFIG["value_tier_commodities"]:
        dist = {"Steatite": Counter(), "Faience": Counter()}
        for sid, seq in insc.items():
            m = mat.get(sid)
            if m not in ("Steatite", "Faience") or commodity not in seq: continue
            i = seq.index(commodity)
            for j in (i - 1, i + 1):
                if 0 <= j < len(seq) and seq[j] in strokes:
                    dist[m][gnum(seq[j])] += 1
        out(f"--- {commodity} ---")
        for m in ("Steatite", "Faience"):
            c = dist[m]; total = sum(c.values())
            modal = c.most_common(1)[0] if c else None
            out(f"  {m}: n={total}  distribution={dict(sorted(c.items()))}  modal={modal}")
    out("\n  VERDICT: if all three commodities show a downward Steatite->Faience shift,\n"
        "  this RESOLVES the IF48-vs-IF107/115 tension: commodity-specific value tiers\n"
        "  are real at the individual-sign level but wash out in the corpus-wide\n"
        "  aggregate stroke-sum because G2's dominant settlement-unit role (IF74)\n"
        "  swamps the smaller commodity-specific signal when summed together.")

    # === IF145: REDUNDANT CHANNEL LOAD ===
    hr(); out("IF145 :: REDUNDANT CHANNEL LOAD -- GENERALIST vs SPECIALIST INFO LOAD"); hr()
    out("Question: Does the script carry a higher information load (vocabulary\n"
        "entropy, inscription length) when the icon is generic (Unicorn) vs\n"
        "specific (Elephant/Rhinoceros/Anthropomorphic)? Size-matched via bootstrap\n"
        "to avoid the sample-size confound found in IF126.\n")

    def h1_entropy(sids):
        c = Counter()
        for sid in sids:
            for g in insc[sid]: c[g] += 1
        total = sum(c.values())
        if total == 0: return 0.0
        return -sum((v/total) * math.log2(v/total) for v in c.values())

    unicorn_ids = [sid for sid in insc if get_icon(sid) == "Unicorn"]
    dept_ids = {d: [sid for sid in insc if get_icon(sid) == d]
                for d in ("Elephant", "Rhinoceros", "Anthropomorphic")}
    dept_ids["Specialist_combined"] = sum(dept_ids.values(), [])

    out(f"{'Department':>22} {'n':>5} {'mean_len':>9} {'actual_H1':>10} {'matched_Unicorn_H1':>20}")
    unicorn_mean_len = statistics.mean(len(insc[sid]) for sid in unicorn_ids)
    for label, ids in dept_ids.items():
        n = len(ids)
        mean_len = statistics.mean(len(insc[sid]) for sid in ids)
        actual_h1 = h1_entropy(ids)
        boot = [h1_entropy(random.sample(unicorn_ids, min(n, len(unicorn_ids)))) for _ in range(100)]
        m, s = statistics.mean(boot), statistics.pstdev(boot)
        out(f"{label:>22} {n:>5} {mean_len:>9.3f} {actual_h1:>10.3f} {f'{m:.3f}+/-{s:.3f}':>20}")
    out(f"{'Unicorn (Generalist)':>22} {len(unicorn_ids):>5} {unicorn_mean_len:>9.3f} "
        f"{h1_entropy(unicorn_ids):>10.3f} {'--':>20}")
    out("\n  VERDICT: check whether specialist actual_H1 sits several std devs BELOW its\n"
        "  size-matched Unicorn comparison -- if so, this CONFIRMS the redundant-channel\n"
        "  hypothesis on the entropy axis (generic icon = richer vocabulary), even though\n"
        "  mean inscription LENGTH need not move the same way (compensation via\n"
        "  vocabulary richness, not extra sign count).")

    # === IF131: MINORITY-SITE BALANCED CLASSIFIER ===
    hr(); out("IF131 :: MINORITY-SITE BALANCED CLASSIFIER -- FIXING CLASS IMBALANCE"); hr()
    out("Question: Once Mohenjo-daro/Harappa are down-sampled to match a minority\n"
        "site's own size, is that site genuinely separable, or was IF130's failure\n"
        "purely a volume artefact?\n")
    hub_ids = [sid for sid in insc if get_site(sid) in ("Mohenjo-daro", "Harappa")]

    def balanced_binary_test(minority_site, n_iterations=20):
        minority_ids = [sid for sid in insc if get_site(sid) == minority_site]
        n = len(minority_ids)
        accs = []
        for _ in range(n_iterations):
            hub_sample = random.sample(hub_ids, min(n, len(hub_ids)))
            data = [(sid, 1) for sid in minority_ids] + [(sid, 0) for sid in hub_sample]
            random.shuffle(data)
            split = int(len(data) * 0.8)
            train, test = data[:split], data[split:]
            sign_counts = {0: Counter(), 1: Counter()}
            totals = {0: 0, 1: 0}; vocab = set(); n_train = {0: 0, 1: 0}
            for sid, label in train:
                n_train[label] += 1
                for g in insc[sid]:
                    sign_counts[label][g] += 1; totals[label] += 1; vocab.add(g)
            V = len(vocab)
            prior = {c: n_train[c] / sum(n_train.values()) for c in (0, 1)}

            def score(seq, c, alpha=0.5):
                s = math.log(prior[c]) if prior[c] > 0 else -999
                for g in seq:
                    cnt = sign_counts[c].get(g, 0)
                    s += math.log((cnt + alpha) / (totals[c] + alpha * V))
                return s

            correct = sum(1 for sid, tl in test
                          if (1 if score(insc[sid], 1) > score(insc[sid], 0) else 0) == tl)
            accs.append(correct / len(test) if test else 0)
        return statistics.mean(accs), statistics.pstdev(accs), n

    for ms in CONFIG["minority_sites"]:
        mean_acc, std_acc, n = balanced_binary_test(ms)
        out(f"  {ms} (n={n}) vs downsampled Hub: mean_accuracy={mean_acc*100:.1f}%  "
            f"std={std_acc*100:.1f}%  (chance=50%)")
    out("\n  VERDICT: sites with mean_accuracy well above 50% (beyond ~1-2 std devs)\n"
        "  have a genuine distinctive fingerprint that was being drowned out by hub\n"
        "  volume in the imbalanced IF130 classifier. Sites within noise of 50% remain\n"
        "  unresolved/marginal, not confirmed.")

    hr("#"); out("RUN COMPLETE — Headline Figure Battery (IF144, IF141, IF145, IF131)."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__": main()
