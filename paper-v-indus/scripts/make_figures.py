#!/usr/bin/env python3
"""
make_figures.py -- MDP Paper V figure generation (Glass Box, stdlib only)
=========================================================================
Author: Adrian Sharman / SoulDriver Research

Every figure in the paper is generated here, from values computed by the
analysis scripts, and written to figures/ as SVG. No external dependencies:
the release's stdlib-only guarantee covers the figures as well as the
analysis, so a reader can regenerate every panel with a bare Python 3.

Figures are vector SVG. For a journal submission requiring raster or EPS,
convert with any external tool; the SVG is the reproducible artefact.

Usage:  python make_figures.py [output_dir]
"""

import os, sys

# --- palette -------------------------------------------------------------
INK      = "#1a1a1a"
MID      = "#555555"
RULE     = "#cccccc"
NULL_BAR = "#8c8c8c"   # a null that loses to the corpus
OVER_BAR = "#b03a2e"   # a null that BEATS the corpus -- the v2.0 finding
REAL_LN  = "#1a5276"   # the real-document reference line
FONT     = "Georgia, 'DejaVu Serif', serif"


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


class SVG:
    """Minimal SVG writer -- enough for bar charts and schematics."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []

    def rect(self, x, y, w, h, fill, stroke=None, sw=0.8, rx=0):
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        r = f' rx="{rx}"' if rx else ""
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" '
                          f'height="{h:.1f}" fill="{fill}"{s}{r}/>')

    def line(self, x1, y1, x2, y2, stroke=RULE, sw=0.8, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" '
                          f'y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=10, fill=INK, anchor="start",
             weight="normal", style="normal", family=FONT):
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" '
            f'font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-style="{style}">{esc(s)}</text>')

    def save(self, path):
        head = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" '
                f'height="{self.h}" viewBox="0 0 {self.w} {self.h}">\n'
                f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>\n')
        # newline="\n" pins LF on every platform: without it Windows writes
        # CRLF, the SVG bytes differ from a Linux run, and run_all.py's
        # byte-identical verification fails for reasons unrelated to content.
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(head + "\n".join(self.parts) + "\n</svg>\n")
        return path


# =========================================================================
# Figure 1 -- the record grammar (§4.2, Table 2)
# =========================================================================

SLOT_FILL = {"H": "#d6e4ef", "M": "#f0f0ec", "T": "#e8ded2"}
SLOT_EDGE = {"H": "#5b8bb0", "M": "#aaaaaa", "T": "#b08a5b"}
SLOT_NAME = {"H": "HEADER", "M": "CONTENT", "T": "TERMINAL"}


def slot(s, x, y, w, h, kind, caption=None):
    s.rect(x, y, w, h, SLOT_FILL[kind], stroke=SLOT_EDGE[kind], sw=1.0, rx=3)
    s.text(x + w / 2, y + h / 2 + 3.5, SLOT_NAME[kind], size=9,
           anchor="middle", weight="bold", fill="#333333")
    if caption:
        s.text(x + w / 2, y + h + 12, caption, size=7.6, fill=MID, anchor="middle")


def figure_1(outdir):
    W, H = 720, 400
    s = SVG(W, H)
    M = 26

    s.text(M, 26, "Figure 1. The record grammar", size=13, weight="bold")
    s.text(M, 42,
           "A document is one or more records. Each record fills three slots in order. "
           "Four rules constrain the result.",
           size=9, fill=MID)

    # --- production rules -------------------------------------------------
    s.text(M, 74, "DOCUMENT  =  RECORD\u207a", size=10.5,
           family="'DejaVu Sans Mono', monospace", weight="bold")
    s.text(M, 90, "RECORD    =  [HEADER-run] [CONTENT-run] [TERMINAL-run]",
           size=10.5, family="'DejaVu Sans Mono', monospace", weight="bold")

    # --- schematic: a two-record compound document ------------------------
    y = 126
    sw_, sh = 104, 34
    xs = M
    gap = 6

    s.text(M, y - 10, "A compound document (two concatenated records)",
           size=8.6, fill=MID, style="italic")

    positions = []
    for kind in ("H", "M", "T", "H", "M", "T"):
        positions.append((xs, kind))
        xs += sw_ + gap

    for i, (x, kind) in enumerate(positions):
        slot(s, x, y, sw_, sh, kind)

    # record brackets
    r1x0, r1x1 = positions[0][0], positions[2][0] + sw_
    r2x0, r2x1 = positions[3][0], positions[5][0] + sw_
    for (a, b, lab) in ((r1x0, r1x1, "RECORD 1"), (r2x0, r2x1, "RECORD 2")):
        s.line(a, y + sh + 9, b, y + sh + 9, stroke=MID, sw=1.0)
        s.line(a, y + sh + 9, a, y + sh + 5, stroke=MID, sw=1.0)
        s.line(b, y + sh + 9, b, y + sh + 5, stroke=MID, sw=1.0)
        s.text((a + b) / 2, y + sh + 21, lab, size=8, fill=MID, anchor="middle")

    # --- the four rules ---------------------------------------------------
    ry = y + sh + 54
    s.text(M, ry, "The four rules", size=11, weight="bold")

    rules = [
        ("R1", "No HEADER after CONTENT within a record.",
         "\u2014 a record does not restart mid-body"),
        ("R2", "No CONTENT after a TERMINAL.",
         "\u2014 once a record closes, it is closed  (the load-bearing rule, \u00a75.1a)"),
        ("R3", "Bound compounds are inviolable:  G636\u2192G240,  G321\u2192G407.",
         "\u2014 P = 1.0 in training data"),
        ("R4", "No document opens with a numeral (G1\u2013G10).",
         "\u2014 observed 1.3%; shuffled expectation \u2248 25%"),
    ]
    for i, (tag, rule, note) in enumerate(rules):
        ly = ry + 20 + i * 25
        s.rect(M, ly - 10, 22, 14, "#f4f4f4", stroke="#cccccc", sw=0.7, rx=2)
        s.text(M + 11, ly, tag, size=8.5, anchor="middle", weight="bold")
        s.text(M + 30, ly, rule, size=9)
        s.text(M + 30, ly + 10.5, note, size=7.8, fill=MID)

    # --- forbidden transitions inset --------------------------------------
    ix, iy, iw, ih = W - M - 196, ry - 14, 196, 108
    s.rect(ix, iy, iw, ih, "#fbfbfb", stroke=RULE, sw=0.8, rx=3)
    s.text(ix + 10, iy + 17, "Forbidden class transitions", size=8.6, weight="bold")
    for i, (a, b, tag) in enumerate((("M", "H", "R1"), ("T", "M", "R2"))):
        ty = iy + 38 + i * 34
        s.text(ix + 14, ty + 4, "\u2717", size=12, fill=OVER_BAR, weight="bold")
        s.rect(ix + 26, ty - 11, 48, 18, SLOT_FILL[a],
               stroke=SLOT_EDGE[a], sw=0.8, rx=2)
        s.text(ix + 50, ty + 2, SLOT_NAME[a], size=7.0, anchor="middle")
        s.text(ix + 82, ty + 3, "\u2192", size=13, anchor="middle", fill=OVER_BAR)
        s.rect(ix + 90, ty - 11, 48, 18, SLOT_FILL[b],
               stroke=SLOT_EDGE[b], sw=0.8, rx=2)
        s.text(ix + 114, ty + 2, SLOT_NAME[b], size=7.0, anchor="middle")
        s.text(ix + 152, ty + 2, tag, size=8, fill=OVER_BAR, weight="bold")

    cy = H - 30
    s.line(M, cy - 12, W - M, cy - 12, stroke=RULE)
    s.text(M, cy,
           "Slot membership is derived from positional statistics: a sign is HEADER if \u2265 50% of its occurrences are document-initial,",
           size=8, fill=MID)
    s.text(M, cy + 11,
           "TERMINAL if \u2265 50% are document-final, CONTENT otherwise (n \u2265 5), with two absorption passes. See \u00a74.2 and Table 2.",
           size=8, fill=MID)

    return s.save(os.path.join(outdir, "figure_1_record_grammar.svg"))


# =========================================================================
# Figure 3 -- the standard unit responds to economic context (§4.3, §4.4)
# =========================================================================

# G2's share of numeral tokens, by context. Source: indus_g2_variance.py (IF153).
G2_AXES = [
    ("By department (icon)", "p = 0.001",
     [("Elephant", 92.0), ("no icon", 43.0)]),
    ("By material", "p < 0.0005",
     [("faience", 62.0), ("copper", 7.1)]),
    ("By document class (closer)", "p = 0.019",
     [("G817 / G820 / G861", None)]),
    ("By header system", "p = 0.0065",
     [("G740  commerce", 68.0), ("G700  audit", 27.3)]),
]

CTRL = ("Ritual vs trade context", "control \u2014 no effect",
        [("ritual", 66.7), ("trade", 67.0)])


def figure_3(outdir):
    W, H = 720, 462
    s = SVG(W, H)
    M = 26
    s.text(M, 26, "Figure 3. The standard unit is economically responsive",
           size=13, weight="bold")
    s.text(M, 42,
           "Share of numeral tokens carried by G2, the modal numeral, across four independent axes.",
           size=9, fill=MID)

    px0 = M + 120
    pw = W - M - px0 - 60
    y = 70
    bar_h = 13

    def bars(title, pval, items, y, note_colour=MID):
        s.text(M, y + 9, title, size=9, weight="bold")
        s.text(W - M - 14, y + 9, pval, size=8, fill=note_colour,
               style="italic", anchor="end")
        yy = y + 16
        for lab, val in items:
            if val is None:
                s.text(px0, yy + 10, "three closers differ in numeral profile",
                       size=8.4, fill=MID, style="italic")
                yy += bar_h + 8
                continue
            bw = pw * val / 100.0
            s.rect(px0, yy, bw, bar_h, NULL_BAR if val < 50 else "#4a7ba7", rx=1)
            s.text(px0 - 6, yy + bar_h - 3, lab, size=8.2, anchor="end")
            s.text(px0 + bw + 5, yy + bar_h - 3, f"{val:.1f}%", size=8.2, fill=MID)
            yy += bar_h + 7
        return yy

    yy = y
    for title, pval, items in G2_AXES:
        yy = bars(title, pval, items, yy) + 16
        s.line(M, yy - 9, W - M, yy - 9, stroke="#eeeeee")

    # the control axis -- the one that does NOT move
    s.rect(M - 6, yy - 4, W - 2 * M + 12, 70, "#fafaf7", stroke=RULE, sw=0.8, rx=3)
    bars(CTRL[0], CTRL[1], CTRL[2], yy + 2, note_colour="#2e7d5b")


    cy = H - 30
    s.line(M, cy - 12, W - M, cy - 12, stroke=RULE)
    s.text(M, cy,
           "G2 was tested as a possible grammatical default rather than a quantity. It covaries with commodity, material and",
           size=8, fill=MID)
    s.text(M, cy + 11,
           "document type, but not with sacredness \u2014 sanctity does not change lot sizes; commodities do. See \u00a74.3 and Table 1.",
           size=8, fill=MID)

    return s.save(os.path.join(outdir, "figure_3_g2_covariance.svg"))


# =========================================================================
# Figure 2 -- the null ladder (§5.1a, §5.2)
# =========================================================================

# (label, parse rate). Sources: indus_if162_null_battery.py, deepcheck.py,
# deepcheck2.py (in-corpus); deepcheck3.py (out-of-corpus).
LADDER_IN = [
    ("Order shuffle",                        27.3),
    ("Unigram (train frequencies)",          33.1),
    ("Markov-1 (no end state)",              68.9),
    ("Markov-1, end-aware final emission",   70.9),
    ("Positional marginal (first/mid/last)", 71.8),
    ("Markov-1 + absorbing END",             82.9),
]
REAL_IN = 79.2

LADDER_OUT = [
    ("Order shuffle",                        35.3),
    ("Markov-1 (no end state)",              76.2),
    ("Positional marginal (first/mid/last)", 77.7),
    ("Markov-1 + absorbing END",             88.0),
]
REAL_OUT = 80.3


def panel(s, x0, y0, w, h, rows, real, title, subtitle):
    """One horizontal bar panel with a real-document reference line."""
    lab_w = 178
    px0 = x0 + lab_w
    pw = w - lab_w
    bar_h = 15
    gap = 10
    xmax = 100.0

    s.text(x0, y0 - 16, title, size=11.5, weight="bold")
    s.text(x0, y0 - 3, subtitle, size=8.8, fill=MID, style="italic")

    plot_h = len(rows) * (bar_h + gap)

    # x gridlines
    for v in range(0, 101, 20):
        gx = px0 + pw * v / xmax
        s.line(gx, y0 + 6, gx, y0 + 6 + plot_h, stroke="#eeeeee")
        s.text(gx, y0 + 6 + plot_h + 12, f"{v}", size=8, fill=MID, anchor="middle")

    # real-document reference line -- drawn BEFORE the bars so they sit over it
    rx = px0 + pw * real / xmax
    s.line(rx, y0 - 1, rx, y0 + 6 + plot_h + 3, stroke=REAL_LN, sw=1.4, dash="4,3")
    s.text(rx, y0 - 8, f"real documents {real:.1f}%", size=8.5,
           fill=REAL_LN, anchor="middle", weight="bold")

    for i, (label, val) in enumerate(rows):
        by = y0 + 6 + i * (bar_h + gap)
        bw = pw * val / xmax
        beats = val > real
        s.rect(px0, by, bw, bar_h, OVER_BAR if beats else NULL_BAR)
        s.text(px0 - 7, by + bar_h - 3.5, label, size=8.8, anchor="end")
        # white backing so the value never collides with the reference line
        vtxt = f"{val:.1f}%"
        s.rect(px0 + bw + 3, by + 1.5, 6.0 * len(vtxt) * 0.62 + 4, bar_h - 3, "#ffffff")
        s.text(px0 + bw + 6, by + bar_h - 3.5, vtxt,
               size=8.5, fill=OVER_BAR if beats else MID,
               weight="bold" if beats else "normal")

    # axis
    s.line(px0, y0 + 6 + plot_h, px0 + pw, y0 + 6 + plot_h, stroke=RULE)
    s.text(px0 + pw / 2, y0 + 6 + plot_h + 26,
           "documents parsed by the four-rule grammar (%)",
           size=8.5, fill=MID, anchor="middle")
    return plot_h


def figure_2(outdir):
    W, H = 720, 560
    s = SVG(W, H)
    M = 26

    s.text(M, 26, "Figure 2. The null ladder: what the four rules encode",
           size=13, weight="bold")
    s.text(M, 42,
           "Each null is strictly better informed than the one above it. "
           "The grammar is unchanged throughout.",
           size=9, fill=MID)

    h1 = panel(s, M, 92, W - 2 * M, 0, LADDER_IN, REAL_IN,
               "A. In corpus",
               "20 x 80/20 train/test splits, 2,074 inscriptions of length >= 3")

    y2 = 92 + h1 + 92
    panel(s, M, y2, W - 2 * M, 0, LADDER_OUT, REAL_OUT,
          "B. Out of corpus",
          "grammar frozen on the primary corpus, applied to 959 unseen inscriptions")

    # caption
    cy = H - 44
    s.line(M, cy - 14, W - M, cy - 14, stroke=RULE)
    s.text(M, cy,
           "An order shuffle destroys the positional marginals the sign classes are defined by, so the gap it reports is",
           size=8, fill=MID)
    s.text(M, cy + 11,
           "near-tautological. A first-order chain that also knows how documents end (red) satisfies R1-R4 better than the",
           size=8, fill=MID)
    s.text(M, cy + 22,
           "corpus itself: the rules are a specification of end-conditioned first-order structure. See Table 1 and \u00a75.1a.",
           size=8, fill=MID)

    return s.save(os.path.join(outdir, "figure_2_null_ladder.svg"))



# =========================================================================
# Data layer -- figures 4 and 5 are computed from the corpus, not transcribed
# =========================================================================

import sqlite3, csv, re, random

DB_CANDIDATES = ["data/indus.db", "indus.db",
                 os.path.join("Karp_Indus_Graph", "data", "indus.db")]
LIPI_CANDIDATES = ["lipi_inscriptions.csv", "data/lipi_inscriptions.csv"]


def _find(cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return None


def _cisi_num(c):
    m = re.match(r"^([A-Za-z]+)-?(\d+)", c or "")
    return int(m.group(2)) if m else None


def batch_groups(db_path, n_perm=2000, seed=42):
    """Single-site, single-material duplicate-formula groups with a
    per-site permutation p-value on mean accession gap (IF154, §5.3)."""
    rng = random.Random(seed)
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    raw = {}
    for sid, idx, g in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        raw.setdefault(sid, []).append((idx, g))
    seq = {s: tuple(g for _, g in sorted(v)) for s, v in raw.items()}
    meta = {r[0]: (r[1], r[2], r[3]) for r in
            con.execute("SELECT seal_id, cisi, site_name, material FROM seal")}
    con.close()

    pool = {}
    for sid, (c, site, mat) in meta.items():
        n = _cisi_num(c)
        if n is not None:
            pool.setdefault(site, []).append(n)

    groups = {}
    for sid, sq in seq.items():
        if len(sq) < 3:
            continue
        c, site, mat = meta.get(sid, (None, None, None))
        if not c or _cisi_num(c) is None:
            continue
        groups.setdefault(sq, []).append((_cisi_num(c), site, mat))

    out = []
    for sq, mem in groups.items():
        if len(mem) < 2:
            continue
        if len({m[1] for m in mem}) != 1 or len({m[2] for m in mem}) != 1:
            continue
        site, mat = mem[0][1], mem[0][2]
        nums = sorted(m[0] for m in mem)
        k = len(nums)
        obs = sum(b - a for a, b in zip(nums, nums[1:])) / (k - 1)
        P = pool[site]
        hit = 0
        for _ in range(n_perm):
            d = sorted(rng.sample(P, k))
            if sum(b - a for a, b in zip(d, d[1:])) / (k - 1) <= obs:
                hit += 1
        out.append({"p": (hit + 1) / (n_perm + 1), "n": k, "site": site,
                    "material": mat, "nums": nums, "gap": obs,
                    "lo": min(P), "hi": max(P)})
    return out


def harappa_grid(db_path, lipi_path):
    """Icon-defined departments against named Harappa excavation
    area-sections, from the expansion corpus findspot fields (IF156b, §5.4)."""
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    animal = {r[0]: r[1] for r in con.execute(
        "SELECT seal_id, animal FROM iconography WHERE animal IS NOT NULL AND animal != ''")}
    cisi2seal = {r[1]: r[0] for r in con.execute(
        "SELECT seal_id, cisi FROM seal WHERE cisi IS NOT NULL")}
    con.close()
    grid, tr, an = {}, {}, {}
    with open(lipi_path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("site") != "Harappa":
                continue
            area = (row.get("area-section") or "").strip()
            if area in ("", "--", "-"):
                continue
            a = animal.get(cisi2seal.get(row.get("cisi")))
            if not a:
                continue
            grid.setdefault(a, {})
            grid[a][area] = grid[a].get(area, 0) + 1
            tr[area] = tr.get(area, 0) + 1
            an[a] = an.get(a, 0) + 1
    return grid, tr, an


# =========================================================================
# Figure 4 -- batch production in accession space (§5.3)
# =========================================================================

def figure_4(outdir, db_path):
    res = batch_groups(db_path)
    total = len(res)
    sig = sum(1 for r in res if r["p"] < 0.05)
    res.sort(key=lambda r: (r["p"], -r["n"]))
    show = res[:9]

    W = 720
    row_h = 24
    H = 150 + len(show) * row_h + 74
    s = SVG(W, H)
    M = 26
    s.text(M, 26, "Figure 4. Identical documents were made and deposited in batches",
           size=13, weight="bold")
    s.text(M, 42,
           "Duplicate-formula groups plotted in catalogue-accession space, against the full "
           "accession range of their own site.",
           size=9, fill=MID)

    lab_w = 150
    px0 = M + lab_w
    pw = W - M - px0 - 96
    y0 = 88

    s.text(px0, y0 - 10, "site catalogue range  \u2192", size=7.6, fill=MID)
    s.text(W - M - 62, y0 - 10, "copies", size=7.6, fill=MID, anchor="middle")
    s.text(W - M - 16, y0 - 10, "p", size=7.6, fill=MID, anchor="middle",
           style="italic")

    for i, r in enumerate(show):
        yy = y0 + i * row_h
        s.line(px0, yy, px0 + pw, yy, stroke="#dddddd", sw=1.0)
        span = max(1, r["hi"] - r["lo"])
        for v in r["nums"]:
            x = px0 + pw * (v - r["lo"]) / span
            s.rect(x - 1.6, yy - 4.5, 3.2, 9, REAL_LN)
        s.text(px0 - 8, yy + 3, f"{r['site']}  \u00b7  {r['material'].lower()}",
               size=8.2, anchor="end")
        s.text(W - M - 62, yy + 3, str(r["n"]), size=8.2, anchor="middle")
        s.text(W - M - 16, yy + 3, f"{r['p']:.4f}", size=7.8, anchor="middle",
               fill=OVER_BAR if r["p"] < 0.01 else MID)
        if r["gap"] <= 2.0:
            s.text(px0 + pw * (r["nums"][0] - r["lo"]) / span + 8, yy - 7,
                   f"nos. {r['nums'][0]}\u2013{r['nums'][-1]}  (mean gap {r['gap']:.1f})",
                   size=7.2, fill=OVER_BAR)

    by = y0 + len(show) * row_h + 22
    s.rect(M, by, W - 2 * M, 42, "#f7f7f4", stroke=RULE, sw=0.8, rx=3)
    s.text(M + 12, by + 17,
           f"{sig} of {total} single-site, single-material duplicate-formula groups are tighter in accession space",
           size=8.8)
    s.text(M + 12, by + 30,
           "than random draws of the same size from the same site's own catalogue pool  (p < 0.05).",
           size=8.8)

    cy = H - 26
    s.line(M, cy - 12, W - M, cy - 12, stroke=RULE)
    s.text(M, cy,
           "CISI catalogue numbers broadly track excavation accession order. Groups at literally consecutive numbers cannot "
           "plausibly be coincidence: the protocol had a print shop. See \u00a75.3.",
           size=8, fill=MID)
    return s.save(os.path.join(outdir, "figure_4_batch_accession.svg"))


# =========================================================================
# Figure 5 -- the geography of the bureaucracy (§5.4)
# =========================================================================

def figure_5(outdir, db_path, lipi_path):
    grid, tr, an = harappa_grid(db_path, lipi_path)
    animals = [a for a, _ in sorted(an.items(), key=lambda kv: -kv[1])[:8]]
    trenches = [t for t, _ in sorted(tr.items(), key=lambda kv: -kv[1])[:10]]

    W = 720
    cw, ch = 44, 26
    left = 122
    top = 150
    H = top + len(animals) * ch + 104
    s = SVG(W, H)
    M = 26

    s.text(M, 26, "Figure 5. The departments were physical offices", size=13, weight="bold")
    s.text(M, 42,
           "Icon-defined departments against named excavation area-sections at Harappa. "
           "Shading is each department's share of its own finds.",
           size=9, fill=MID)

    # column headers
    for j, t in enumerate(trenches):
        x = left + j * cw + cw / 2
        s.parts.append(
            f'<text x="{x:.1f}" y="{top - 7:.1f}" font-family="{FONT}" font-size="7.6" '
            f'fill="{MID}" text-anchor="start" transform="rotate(-48 {x:.1f} {top - 7:.1f})">'
            f'{esc(t)}</text>')

    for i, a in enumerate(animals):
        yy = top + i * ch
        s.text(left - 8, yy + ch / 2 + 3, a, size=8.4, anchor="end")
        rowtot = an[a]
        for j, t in enumerate(trenches):
            x = left + j * cw
            c = grid.get(a, {}).get(t, 0)
            frac = c / rowtot if rowtot else 0
            if c:
                # linear ramp from near-white to REAL_LN (#1a5276)
                f_ = min(1.0, frac / 0.45)
                rr = int(240 - (240 - 26) * f_)
                gg = int(244 - (244 - 82) * f_)
                bb = int(248 - (248 - 118) * f_)
                fill = f"#{rr:02x}{gg:02x}{bb:02x}"
                s.rect(x, yy, cw - 2, ch - 2, fill, stroke="#ffffff", sw=1.0)
                s.text(x + (cw - 2) / 2, yy + ch / 2 + 3, str(c), size=7.8,
                       anchor="middle",
                       fill="#ffffff" if f_ >= 0.55 else INK)
            else:
                s.rect(x, yy, cw - 2, ch - 2, "#fafafa", stroke="#ffffff", sw=1.0)
        s.text(left + len(trenches) * cw + 8, yy + ch / 2 + 3, f"n={rowtot}",
               size=7.6, fill=MID)

    ay = top + len(animals) * ch + 26
    s.text(M, ay,
           "Signature concentrations: Mult in E-Trench 11, Rhinoceros in the F-Granary area, "
           "Humped bull in F-Trench I.", size=8.4)
    s.text(M, ay + 13,
           "Label permutation on real named trenches: 31.1% mean maximum-block concentration, p < 0.0005 (IF156b).",
           size=8.4)

    cy = H - 24
    s.line(M, cy - 12, W - M, cy - 12, stroke=RULE)
    s.text(M, cy,
           "Accession order is only a proxy for findspot, so this test uses actual excavation area-sections from the",
           size=8, fill=MID)
    s.text(M, cy + 11,
           "expansion corpus. The curatorial explanation is ruled out at this hub. See \u00a75.4.",
           size=8, fill=MID)
    return s.save(os.path.join(outdir, "figure_5_harappa_departments.svg"))


def main():
    """
    run_all.py invokes every script as `python <script> <path/to/indus.db>`,
    so argv[1] is the DATABASE, not the output directory. Treat any argument
    ending in .db as the corpus; use --out to redirect the figure directory.
    """
    db_arg = None
    outdir = "figures"
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--out" and i + 1 < len(args):
            outdir = args[i + 1]
        elif a.lower().endswith(".db"):
            db_arg = a

    os.makedirs(outdir, exist_ok=True)
    made = [figure_1(outdir), figure_2(outdir), figure_3(outdir)]

    db = db_arg if (db_arg and os.path.exists(db_arg)) else _find(DB_CANDIDATES)
    if db:
        made.append(figure_4(outdir, db))
    else:
        print("  SKIP figure 4 -- indus.db not found")

    lipi = _find(LIPI_CANDIDATES)
    if db and lipi:
        made.append(figure_5(outdir, db, lipi))
    else:
        print("  SKIP figure 5 -- lipi_inscriptions.csv not found "
              "(run data/fetch_lipi_corpus.py)")

    # Deliberately no byte sizes here: this stdout is the artefact run_all.py
    # verifies, and it must be identical on every platform.
    for p in made:
        print(f"  wrote {p.replace(os.sep, '/')}")


if __name__ == "__main__":
    main()
