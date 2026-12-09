#!/usr/bin/env python3
"""
Half-Stitch Romanian Folk Embroidery Pattern Compiler & Solvability Validator (v3).
Supports:
  - Classic Diagonal Cross-Lock (same-color '/' and '\' lock into plump 'X's)
  - Filigree Thin-Line Auto-Cross (delicate 1-stitch-wide Romanian lace borders lock cleanly in 1 swipe)
  - 1-Stitch Accent Knots (tap-to-knot isolated star tips & golden paiete center pearls)
  - Gilded Beads / Paiete (two DIFFERENT dyes cross cleanly at golden bead junctions)
  - 2-Way Twin Mirror (vertical axis u==v, 2 brass needles)
  - 4-Way Roata Soarelui Symmetry (vertical + horizontal axes, 4 brass needles!)

Compiles 30 authentic traditional Romanian ie & folk cross-stitch patterns across 4 regional chapters:
  Chapter I  (01-08): Sibiu & Maramureș : Rhombuses, hollow filigree windows, rivers & stars
  Chapter II (09-16): Moldova & Bucovina: Stepped firs, Moldavian cross, Tree of Life & Infinity Column
  Chapter III(17-23): Oltenia & Vrancea : Gold Beads (paiete / fir de aur) cross-color weaves
  Chapter IV (24-30): Argeș & Muscel    : 2-Way Twin Mirror & 4-Way Roata Soarelui 9x9-11x11 rosettes

Outputs verified assets/data/levels.json.
"""
import json, os
from pathlib import Path

OUT_PATH = str(Path(__file__).resolve().parent.parent / "assets" / "data" / "levels.json")


def render_diamond_ascii(uv):
    U, V = len(uv), len(uv[0])
    pts = {(v - u, u + v): uv[u][v] for u in range(U) for v in range(V) if uv[u][v] != "."}
    if not pts:
        return ""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return "\n".join(
        "".join(pts.get((x, y), " ") for x in range(min(xs), max(xs) + 1)).rstrip()
        for y in range(min(ys), max(ys) + 1)
    )


def extract_axis_runs(cells, axis):
    du, dv = (1, 0) if axis == "slash" else (0, 1)
    vis, runs = set(), []
    for (u, v) in sorted(cells):
        if (u, v) in vis:
            continue
        col = cells[(u, v)]
        su, sv = u, v
        while (su - du, sv - dv) in cells and cells[(su - du, sv - dv)] == col:
            su -= du; sv -= dv
        seg = []
        cu, cv = su, sv
        while (cu, cv) in cells and cells[(cu, cv)] == col:
            vis.add((cu, cv)); seg.append([cu, cv]); cu += du; cv += dv
        runs.append({"axis": axis, "color": col, "len": len(seg), "cells": seg})
    return runs


def classify_cells(s_cells, b_cells):
    """
    Classify every cell into:
      - standard (slash_len >= 2 and bslash_len >= 2)
      - filigree (one axis >= 2, other axis == 1 -> auto-crossed on the length-1 axis!)
      - knot (both axes == 1 -> isolated 1-stitch accent knot!)
    Returns (active_runs, filigree_map, knot_set).
    """
    raw_s = extract_axis_runs(s_cells, "slash")
    raw_b = extract_axis_runs(b_cells, "bslash")

    len_s = {}
    for r in raw_s:
        for u, v in r["cells"]:
            len_s[(u, v)] = r["len"]
    len_b = {}
    for r in raw_b:
        for u, v in r["cells"]:
            len_b[(u, v)] = r["len"]

    filigree = {}
    knots = set()
    for p in sorted(s_cells):
        ls, lb = len_s[p], len_b[p]
        if ls == 1 and lb == 1:
            assert s_cells[p] == b_cells[p], f"Isolated knot cannot have mismatched bead colors at {p}"
            knots.add(p)
        elif ls == 1 and lb >= 2:
            assert s_cells[p] == b_cells[p], f"Filigree cell cannot have mismatched bead colors at {p}"
            filigree[p] = "slash"
        elif lb == 1 and ls >= 2:
            assert s_cells[p] == b_cells[p], f"Filigree cell cannot have mismatched bead colors at {p}"
            filigree[p] = "bslash"

    # Keep only >= 2 runs + knot strokes
    s_keep = [r for r in raw_s if r["len"] >= 2]
    b_keep = [r for r in raw_b if r["len"] >= 2]
    k_runs = [{"axis": "knot", "color": s_cells[p], "len": 1, "cells": [[p[0], p[1]]]} for p in sorted(knots)]

    # Interleave slash & bslash, then knots for clean hint ordering
    active = []
    for i in range(max(len(s_keep), len(b_keep))):
        if i < len(s_keep): active.append(s_keep[i])
        if i < len(b_keep): active.append(b_keep[i])
    active.extend(k_runs)
    return active, filigree, knots


def stroke_canon_key(axis, cells):
    sc = sorted((c[0], c[1]) for c in cells)
    return (axis, tuple(sc))


def expand_symmetry(stroke, sym, N):
    """Exact Python mirror of HoopBoard._expand_symmetric_strokes()."""
    ax = stroke["axis"]
    cs = stroke["cells"]
    col = stroke["color"]
    flip_ax = "bslash" if ax == "slash" else ("slash" if ax == "bslash" else "knot")

    out, seen = [], set()
    def add_u(a, cells_list):
        k = stroke_canon_key(a, cells_list)
        if k not in seen:
            seen.add(k)
            out.append({"axis": a, "color": col, "len": len(cells_list), "cells": cells_list})

    add_u(ax, cs)
    if sym in ("mirror", "quad"):
        add_u(flip_ax, [[c[1], c[0]] for c in cs])
    if sym == "quad":
        add_u(flip_ax, [[N - 1 - c[1], N - 1 - c[0]] for c in cs])
        add_u(ax, [[N - 1 - c[0], N - 1 - c[1]] for c in cs])
    return out


def verify_exact(title, s_cells, b_cells, placed_strokes, beads, filigree, knots, sym="none", N=0):
    """Simulate exact HoopBoard.gd occupancy rules and assert 100% coverage & zero conflicts."""
    cov_s, cov_b = {}, {}
    for st in placed_strokes:
        expanded = expand_symmetry(st, sym, N) if sym != "none" else [st]
        for run in expanded:
            ax = run["axis"]
            col = run["color"]
            if ax == "knot":
                assert len(run["cells"]) == 1, f"{title}: knot must be len 1"
                u, v = run["cells"][0]
                assert (u, v) in knots, f"{title}: knot placed on non-knot cell ({u},{v})"
                assert (u, v) not in cov_s and (u, v) not in cov_b, f"{title}: knot overlap at ({u},{v})"
                cov_s[(u, v)] = col
                cov_b[(u, v)] = col
            else:
                other = "bslash" if ax == "slash" else "slash"
                target = cov_s if ax == "slash" else cov_b
                other_target = cov_b if ax == "slash" else cov_s
                for u, v in run["cells"]:
                    assert (u, v) not in knots, f"{title}: line run hits knot ({u},{v})"
                    assert filigree.get((u, v)) != ax, f"{title}: manual run hits filigree auto-axis at ({u},{v})"
                    assert (u, v) not in target, f"{title}: overlap at ({u},{v}) {ax}"
                    target[(u, v)] = col
                    if filigree.get((u, v)) == other:
                        assert (u, v) not in other_target, f"{title}: filigree overlap at ({u},{v})"
                        other_target[(u, v)] = col

    assert cov_s == s_cells, f"Slash mismatch in {title}"
    assert cov_b == b_cells, f"Bslash mismatch in {title}"
    for p in cov_s:
        if cov_s[p] != cov_b[p]:
            assert p in beads, f"Unexpected color clash in {title} at {p}"


def compile_normal_level(spec):
    uv = spec["uv"]
    U, V = len(uv), len(uv[0])
    cells = {(u, v): uv[u][v] for u in range(U) for v in range(V) if uv[u][v] != "."}
    active, filigree, knots = classify_cells(cells, cells)

    splits = spec.get("splits", {})
    clue_set = set(spec.get("clues", []))
    solution, clues = [], []

    for run in active:
        su, sv = run["cells"][0]
        k = f"{run['axis']}:{su}:{sv}"
        if k in splits:
            lens = splits[k]
            assert sum(lens) == len(run["cells"]), f"{spec['title']}: split mismatch on {k} ({len(run['cells'])} vs {lens})"
            pos = 0
            for L in lens:
                assert L >= 2, f"{spec['title']}: split piece must be >= 2"
                solution.append({"axis": run["axis"], "color": run["color"], "len": L, "cells": run["cells"][pos:pos+L]})
                pos += L
        elif k in clue_set:
            clues.append(run)
        else:
            solution.append(run)

    avail = [f"{r['axis']}:{r['cells'][0][0]}:{r['cells'][0][1]}" for r in active]
    assert len(clues) == len(clue_set), f"{spec['title']}: clues mismatch {len(clues)} vs {len(clue_set)} (avail: {avail})"
    verify_exact(spec["title"], cells, cells, clues + solution, set(), filigree, knots, sym="none")

    return {
        "id": spec["id"],
        "collection": spec.get("collection", "romania"),
        "chapter": spec["chapter"],
        "mechanic": "classic",
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "lore": spec["lore"],
        "U": U,
        "V": V,
        "uv": uv,
        "beads": [],
        "filigree": [[u, v, ax] for (u, v), ax in sorted(filigree.items())],
        "knots": [[u, v] for (u, v) in sorted(knots)],
        "mirror": False,
        "symmetry": "none",
        "clue_strokes": clues,
        "solution_strokes": solution,
    }


def compile_bead_level(spec):
    s_uv = spec["slash_uv"]
    b_uv = spec["bslash_uv"]
    U, V = len(s_uv), len(s_uv[0])
    assert len(b_uv) == U and len(b_uv[0]) == V
    s_cells = {(u, v): s_uv[u][v] for u in range(U) for v in range(V) if s_uv[u][v] != "."}
    b_cells = {(u, v): b_uv[u][v] for u in range(U) for v in range(V) if b_uv[u][v] != "."}
    assert set(s_cells.keys()) == set(b_cells.keys()), f"{spec['title']}: silhouette mismatch"

    beads = sorted([[u, v] for (u, v) in s_cells if s_cells[(u, v)] != b_cells[(u, v)]])
    assert len(beads) > 0, f"{spec['title']}: bead level needs >= 1 bead"

    active, filigree, knots = classify_cells(s_cells, b_cells)
    clue_set = set(spec.get("clues", []))
    solution, clues = [], []
    for run in active:
        su, sv = run["cells"][0]
        k = f"{run['axis']}:{su}:{sv}"
        if k in clue_set:
            clues.append(run)
        else:
            solution.append(run)

    avail = [f"{r['axis']}:{r['cells'][0][0]}:{r['cells'][0][1]}" for r in active]
    assert len(clues) == len(clue_set), f"{spec['title']}: bead clues mismatch (avail: {avail})"
    verify_exact(spec["title"], s_cells, b_cells, clues + solution, {tuple(b) for b in beads}, filigree, knots, sym="none")

    return {
        "id": spec["id"],
        "collection": spec.get("collection", "romania"),
        "chapter": spec["chapter"],
        "mechanic": "beads",
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "lore": spec["lore"],
        "U": U,
        "V": V,
        "uv": s_uv,
        "beads": beads,
        "filigree": [[u, v, ax] for (u, v), ax in sorted(filigree.items())],
        "knots": [[u, v] for (u, v) in sorted(knots)],
        "mirror": False,
        "symmetry": "none",
        "clue_strokes": clues,
        "solution_strokes": solution,
    }


def compile_symmetric_level(spec, sym):
    """Compile 2-Way ('mirror') or 4-Way ('quad') symmetric levels with filigree & knots."""
    uv = spec["uv"]
    U, V = len(uv), len(uv[0])
    assert U == V, f"{spec['title']}: symmetric level must be square U==V"
    N = U
    cells = {(u, v): uv[u][v] for u in range(N) for v in range(N) if uv[u][v] != "."}

    for (u, v), col in cells.items():
        assert cells.get((v, u)) == col, f"{spec['title']}: vertical symmetry broken at ({u},{v})"
        if sym == "quad":
            assert cells.get((N - 1 - v, N - 1 - u)) == col, f"{spec['title']}: horizontal symmetry broken at ({u},{v})"

    active, filigree, knots = classify_cells(cells, cells)

    # Group active runs into unique symmetry orbits!
    covered_keys = set()
    orbits = []
    for run in active:
        ck = stroke_canon_key(run["axis"], run["cells"])
        if ck in covered_keys:
            continue
        orbit = expand_symmetry(run, sym, N)
        for member in orbit:
            covered_keys.add(stroke_canon_key(member["axis"], member["cells"]))
        # Pick the primary run (prefer slash over bslash, then smallest start)
        orbits.append(run)

    splits = spec.get("splits", {})
    clue_set = set(spec.get("clues", []))
    solution_reps, clue_reps = [], []

    for run in orbits:
        su, sv = run["cells"][0]
        k = f"{run['axis']}:{su}:{sv}"
        if k in splits:
            lens = splits[k]
            assert sum(lens) == len(run["cells"]), f"{spec['title']}: split mismatch on {k}"
            pos = 0
            for L in lens:
                solution_reps.append({"axis": run["axis"], "color": run["color"], "len": L, "cells": run["cells"][pos:pos+L]})
                pos += L
        elif k in clue_set:
            clue_reps.append(run)
        else:
            solution_reps.append(run)

    avail = [f"{r['axis']}:{r['cells'][0][0]}:{r['cells'][0][1]}" for r in orbits]
    assert len(clue_reps) == len(clue_set), f"{spec['title']}: sym clues mismatch {len(clue_reps)} vs {len(clue_set)} (avail: {avail})"

    verify_exact(spec["title"], cells, cells, clue_reps + solution_reps, set(), filigree, knots, sym=sym, N=N)

    # Expand clues into all their pre-stitched mirrored strokes
    clues_expanded = []
    for r in clue_reps:
        clues_expanded.extend(expand_symmetry(r, sym, N))

    return {
        "id": spec["id"],
        "collection": spec.get("collection", "romania"),
        "chapter": spec["chapter"],
        "mechanic": sym,
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "lore": spec["lore"],
        "U": U,
        "V": V,
        "uv": uv,
        "beads": [],
        "filigree": [[u, v, ax] for (u, v), ax in sorted(filigree.items())],
        "knots": [[u, v] for (u, v) in sorted(knots)],
        "mirror": True,
        "symmetry": sym,
        "clue_strokes": clues_expanded,
        "solution_strokes": solution_reps,
    }


# ==============================================================================
# WORLD FOLK EMBROIDERY COLLECTIONS (5 COUNTRIES · 54 VERIFIED PATTERNS)
# ==============================================================================

COLLECTIONS = [
    {
        "id": "romania",
        "name": "Romania",
        "craft": "Ia Românească",
        "tagline": "Carpathian rhombuses, filigree stars & gold paiete",
        "accent": "#A8231E",
        "showcase_level_id": 30,
    },
    {
        "id": "japan",
        "name": "Japan",
        "craft": "Kogin-zashi",
        "tagline": "Indigo Tsugaru diamonds, Asanoha & bamboo lattices",
        "accent": "#21417A",
        "showcase_level_id": 106,
    },
    {
        "id": "norway",
        "name": "Norway",
        "craft": "Selbu & Hardanger",
        "tagline": "Nordic Selburose stars, snow crystals & cutwork",
        "accent": "#2C4C7E",
        "showcase_level_id": 206,
    },
    {
        "id": "mexico",
        "name": "Mexico",
        "craft": "Huichol & Mazahua",
        "tagline": "Ojo de Dios mandalas & beaded chaquira starbursts",
        "accent": "#10686C",
        "showcase_level_id": 306,
    },
    {
        "id": "morocco",
        "name": "Morocco",
        "craft": "Tarz el Fassi",
        "tagline": "Fez counted cross-stitch, Zellij stars & Amazigh crests",
        "accent": "#8A5409",
        "showcase_level_id": 406,
    },
    {
        "id": "master",
        "name": "Master Loom",
        "craft": "Expert Deduction",
        "tagline": "Zero-clue splits, beaded ciphers & mirror logic",
        "accent": "#2E2A27",
        "showcase_level_id": 510,
    },
]

CH1 = "Chapter I · Sibiu & Maramureș"
CH2 = "Chapter II · Moldova & Bucovina"
CH3 = "Chapter III · Oltenia & Vrancea"
CH4 = "Chapter IV · Argeș & Muscel"

JP_CH1 = "Tsugaru · Indigo Modoko"
JP_CH2 = "Kyoto · Imperial Crest"
NO_CH1 = "Hardanger · Cutwork & Fjord"
NO_CH2 = "Selbu · Nordic Stars"
MX_CH1 = "Sierra Madre · Ojo de Dios"
MX_CH2 = "Wixárika · Sacred Mandalas"
MA_CH1 = "Atlas · Amazigh & Fez"
MA_CH2 = "Medina · Zellij Stars"
MS_CH1 = "Master I · Split & Color Logic"
MS_CH2 = "Master II · Grandmaster Loom"

SPECS = [
    # --- CHAPTER I: SIBIU & MARAMUREȘ (01 - 08 · Classic & Filigree) ---
    {"kind": "normal", "id": 1, "chapter": CH1, "title": "Rombul",
     "subtitle": "Swipe 3-stitch crimson threads both ways to lock every X.",
     "lore": "Rombul: ancient Romanian symbol of fertile earth and harmony.",
     "uv": [
         "RRR",
         "RRR",
         "RRR",
     ]},

    {"kind": "normal", "id": 2, "chapter": CH1, "title": "Romb de Sibiu",
     "subtitle": "Join two 2-stitch charcoal threads across a 4-cell diagonal.",
     "lore": "Mărginimea Sibiului: prized for stark black-on-white elegance.",
     "uv": [
         "KKKK",
         "KKKK",
         "KKKK",
         "KKKK",
     ],
     "splits": {"slash:0:1": [2, 2], "bslash:2:0": [2, 2]}},

    {"kind": "normal", "id": 3, "chapter": CH1, "title": "Fereastra Mică",
     "subtitle": "Thin filigree borders lock in 1 swipe! Tap the golden center dot.",
     "lore": "Fereastra: a lacy hollow rhombus welcoming sunlight into the home.",
     "uv": [
         "RRRRR",
         "R...R",
         "R.Y.R",
         "R...R",
         "RRRRR",
     ]},

    {"kind": "normal", "id": 4, "chapter": CH1, "title": "Steaua Mică",
     "subtitle": "Checkered crimson and charcoal diamonds meet at the center.",
     "lore": "Steaua: a protective star stitched on collars for guidance.",
     "uv": [
         "RRKK",
         "RRKK",
         "KKRR",
         "KKRR",
     ],
     "clues": ["slash:0:0", "slash:0:3"]},

    {"kind": "normal", "id": 5, "chapter": CH1, "title": "Romb în Romb",
     "subtitle": "Delicate nested charcoal and crimson rhombuses frame a gold pearl.",
     "lore": "Double Rhombus of Sibiu: layered protection stitched along ie cuffs.",
     "uv": [
         "KKKKKKK",
         "K.....K",
         "K.RRR.K",
         "K.RYR.K",
         "K.RRR.K",
         "K.....K",
         "KKKKKKK",
     ],
     "clues": ["slash:0:0", "bslash:2:2"]},

    {"kind": "normal", "id": 6, "chapter": CH1, "title": "Coloana Mică",
     "subtitle": "Watch the 2-stitch and 3-stitch lengths along the rising spine.",
     "lore": "Stacked rhombuses rise vertically like a folk axis of sky and earth.",
     "uv": [
         "RRR..",
         "RRR..",
         "RRRRR",
         "..RRR",
         "..RRR",
     ],
     "splits": {"slash:0:2": [2, 3], "bslash:2:0": [3, 2]}},

    {"kind": "normal", "id": 7, "chapter": CH1, "title": "Râuri de Sibiu",
     "subtitle": "A rhythmic charcoal-and-crimson stepped sleeve river with lacy eyes.",
     "lore": "Râuri: flowing 'rivers' of stitches cascading down traditional sleeves.",
     "uv": [
         "KKKKK",
         "K...K",
         "KKKKK",
         "RRRRR",
         "R...R",
         "RRRRR",
     ],
     "clues": ["slash:0:0", "bslash:3:0"]},

    {"kind": "normal", "id": 8, "chapter": CH1, "title": "Stea de Maramureș",
     "subtitle": "Hollow indigo star petals frame a crimson-and-gold Maramureș heart.",
     "lore": "Maramureș: bold indigo and crimson stars carved in wood and cloth.",
     "uv": [
         "..BBB..",
         "..B.B..",
         "BBRRRBB",
         "B.RYR.B",
         "BBRRRBB",
         "..B.B..",
         "..BBB..",
     ],
     "clues": ["slash:2:0", "bslash:0:2", "slash:2:2"]},

    # --- CHAPTER II: MOLDOVA & BUCOVINA (09 - 16 · Multi-Color Filigree) ---
    {"kind": "normal", "id": 9, "chapter": CH2, "title": "Steaua Fermecată",
     "subtitle": "Lacy Voroneț indigo petals bloom around a crimson-and-gold core.",
     "lore": "Steaua Fermecată: the Magic Star of cosmic order and fortune.",
     "uv": [
         ".BB.BB.",
         "BB...BB",
         ".BRRRB.",
         "..RYR..",
         ".BRRRB.",
         "BB...BB",
         ".BB.BB.",
     ],
     "clues": ["slash:2:2", "bslash:0:1", "bslash:5:5"]},

    {"kind": "normal", "id": 10, "chapter": CH2, "title": "Bradul Bucovinei",
     "subtitle": "Stepped Carpathian evergreen boughs crown a golden fir trunk.",
     "lore": "Bradul: the evergreen fir symbolizing youth, vigor, and life.",
     "uv": [
         "GGGG...",
         "G..G...",
         "GGGGGG.",
         "G.G..G.",
         "..GGGG.",
         ".....YY",
         ".....YY",
     ],
     "clues": ["slash:0:0", "bslash:2:0"]},

    {"kind": "normal", "id": 11, "chapter": CH2, "title": "Hora de Sânziene",
     "subtitle": "Interlocking pine and crimson filigree diamonds circle golden dots.",
     "lore": "Hora: the traditional round dance celebrating summer solstice joy.",
     "uv": [
         "GGGG...",
         "G.YG...",
         "GGGG...",
         ".......",
         "...RRRR",
         "...RY.R",
         "...RRRR",
     ],
     "clues": ["slash:0:0", "bslash:6:3"]},

    {"kind": "normal", "id": 12, "chapter": CH2, "title": "Spicul de Grâu",
     "subtitle": "Golden wheat stalks and pine leaves climb in stepped diagonals.",
     "lore": "Spicul de Grâu: golden wheat ear woven for an abundant harvest.",
     "uv": [
         "GGG....",
         "G.G....",
         "GGYYY..",
         "..Y.Y..",
         "..YYRRR",
         "....R.R",
         "....RRR",
     ],
     "clues": ["slash:0:0", "bslash:2:2"]},

    {"kind": "normal", "id": 13, "chapter": CH2, "title": "Floarea Soarelui",
     "subtitle": "Crimson petals and pine leaves radiate from a dark-seeded gold sun.",
     "lore": "Floarea Soarelui: a solar blossom bringing warmth to the ie.",
     "uv": [
         "..GGG..",
         ".G...G.",
         "G.YYY.G",
         "G.YKY.G",
         "G.YYY.G",
         ".R...R.",
         "..RRR..",
     ],
     "clues": ["slash:2:0", "bslash:2:2", "bslash:6:2"]},

    {"kind": "normal", "id": 14, "chapter": CH2, "title": "Cruce Moldovenească",
     "subtitle": "Four hollow crimson and charcoal arms unite at a sunlit gold cross.",
     "lore": "Crucea Moldovenească: sacred symmetry stitched over the heart.",
     "uv": [
         "RRR.KKK",
         "R.R.K.K",
         "RRR.KKK",
         "..YYY..",
         "KKK.RRR",
         "K.K.R.R",
         "KKK.RRR",
     ],
     "clues": ["slash:0:0", "bslash:3:2", "slash:4:6"]},

    {"kind": "normal", "id": 15, "chapter": CH2, "title": "Pomul Vieții",
     "subtitle": "Symmetrical pine boughs and crimson buds rise from a golden stem.",
     "lore": "Pomul Vieții: the Tree of Life connecting roots, home, and sky.",
     "uv": [
         "RR.....GG",
         "R.GGGGG.G",
         ".GG...GG.",
         ".G.YYY.G.",
         ".G.YRY.G.",
         ".G.YYY.G.",
         ".GG...GG.",
         "G.GGGGG.R",
         "GG.....RR",
     ],
     "clues": ["bslash:1:2", "slash:3:3", "bslash:7:2"]},

    {"kind": "normal", "id": 16, "chapter": CH2, "title": "Coloana Infinitului",
     "subtitle": "Three lacy hollow rhombuses ascend with golden paiete hearts.",
     "lore": "Coloana Infinitului: timeless Romanian motif of ascension and eternity.",
     "uv": [
         "KKK......",
         "KYK......",
         "KKK......",
         "...RRR...",
         "...RYR...",
         "...RRR...",
         "......KKK",
         "......KYK",
         "......KKK",
     ],
     "clues": ["slash:0:0", "bslash:3:3", "slash:6:8"]},

    # --- CHAPTER III: OLTENIA & VRANCEA (17 - 23 · Gilded Beads / Paiete) ---
    {"kind": "bead", "id": 17, "chapter": CH3, "title": "Primele Paiete",
     "subtitle": "Gold beads (paiete) let TWO DIFFERENT colors cross cleanly!",
     "lore": "Paiete: tiny golden spangles sewn onto festive Romanian blouses.",
     "slash_uv":  ["RRR", "RRR", "RRR"],
     "bslash_uv": ["BBB", "BBB", "BBB"],
     "clues": ["slash:0:0"]},

    {"kind": "bead", "id": 18, "chapter": CH3, "title": "Covor Oltenesc",
     "subtitle": "Crimson and indigo kilim ribbons braid through gilded beads.",
     "lore": "Scoarța Oltenească: hand-woven Oltenian rugs famous for vivid rhythm.",
     "slash_uv":  ["RRBB", "RRBB", "RRBB", "RRBB"],
     "bslash_uv": ["RRRR", "RRRR", "BBBB", "BBBB"],
     "clues": ["slash:0:0", "bslash:2:0"]},

    {"kind": "bead", "id": 19, "chapter": CH3, "title": "Fir de Aur",
     "subtitle": "A lacy pine-and-crimson diamond locked by golden bead corners.",
     "lore": "Fir de Aur: metallic gold thread reserved for holiday celebration.",
     "slash_uv": [
         "GRRRG",
         "G...G",
         "G.Y.G",
         "G...G",
         "GRRRG",
     ],
     "bslash_uv": [
         "RRRRR",
         "G...G",
         "G.Y.G",
         "G...G",
         "RRRRR",
     ],
     "clues": ["slash:0:0"]},

    {"kind": "bead", "id": 20, "chapter": CH3, "title": "Stea cu Paiete",
     "subtitle": "Gold beads weave a sunlit cross over Voroneț indigo.",
     "lore": "Stea cu Paiete: a sparkling star shimmering in candlelight.",
     "slash_uv":  ["..YY..", "..YY..", "BBBBBB", "BBBBBB", "..YY..", "..YY.."],
     "bslash_uv": ["..BB..", "..BB..", "BBYYBB", "BBYYBB", "..BB..", "..BB.."],
     "clues": ["slash:0:2", "bslash:2:0"]},

    {"kind": "bead", "id": 21, "chapter": CH3, "title": "Brâu de Vrancea",
     "subtitle": "Three dyes interlace across a beaded Carpathian sash square.",
     "lore": "Brâul: the woven folk belt binding strength and protection.",
     "slash_uv":  ["RRGG", "RRGG", "RRGG", "RRGG"],
     "bslash_uv": ["YYYY", "YYYY", "RRRR", "RRRR"],
     "clues": ["slash:0:0", "bslash:0:0"]},

    {"kind": "bead", "id": 22, "chapter": CH3, "title": "Ștergar de Nuntă",
     "subtitle": "Nested charcoal and crimson borders cross through gilded corners.",
     "lore": "Ștergarul: ceremonial embroidered linen gifted at Romanian weddings.",
     "slash_uv": [
         "KRRRRRK",
         "K.....K",
         "K.RKR.K",
         "K.RYR.K",
         "K.RKR.K",
         "K.....K",
         "KRRRRRK",
     ],
     "bslash_uv": [
         "RRRRRRR",
         "K.....K",
         "K.KKK.K",
         "K.RYR.K",
         "K.KKK.K",
         "K.....K",
         "RRRRRRR",
     ],
     "clues": ["slash:0:0", "bslash:2:2"]},

    {"kind": "bead", "id": 23, "chapter": CH3, "title": "Altiță de Oltenia",
     "subtitle": "A regal beaded Oltenian crest weaving indigo, crimson, and gold.",
     "lore": "Oltenia: famed for radiant gold accents against crimson and indigo.",
     "slash_uv": [
         "..BBBBB..",
         "..B...B..",
         "BYBRYRBYB",
         "B..R.R..B",
         "B.BRYRB.B",
         "B..R.R..B",
         "BYBRYRBYB",
         "..B...B..",
         "..BBBBB..",
     ],
     "bslash_uv": [
         "..BBBBB..",
         "..B...B..",
         "YYYYYYYYY",
         "B..R.R..B",
         "B.BRYRB.B",
         "B..R.R..B",
         "YYYYYYYYY",
         "..B...B..",
         "..BBBBB..",
     ],
     "clues": ["slash:2:0", "bslash:0:2", "slash:2:3"]},

    # --- CHAPTER IV: ARGEȘ & MUSCEL (24 - 30 · 2-Way Mirror & 4-Way Roata Soarelui!) ---
    {"kind": "mirror", "id": 24, "chapter": CH4, "title": "Oglinda Iei",
     "subtitle": "Twin needles! Every swipe mirrors across the golden center seam.",
     "lore": "Ie de Argeș: mirror symmetry balances left and right sleeve panels.",
     "uv": [
         "RRRRR",
         "R...R",
         "R.Y.R",
         "R...R",
         "RRRRR",
     ]},

    {"kind": "mirror", "id": 25, "chapter": CH4, "title": "Coarnele Berbecului",
     "subtitle": "Curled charcoal ram's horns spiral symmetrically around a crimson heart.",
     "lore": "Coarnele Berbecului: Ram's Horns, pastoral emblem of courage and vigor.",
     "uv": [
         "..KKKKK",
         "..K...K",
         "KKK.K.K",
         "K..R..K",
         "K.K.KKK",
         "K...K..",
         "KKKKK..",
     ],
     "clues": ["slash:0:6"]},

    {"kind": "mirror", "id": 26, "chapter": CH4, "title": "Coroană de Argeș",
     "subtitle": "A royal mirrored crown in mulberry wine, Voroneț indigo, and gold.",
     "lore": "Curtea de Argeș: royal heritage reflected in deep vișiniu wine & indigo.",
     "uv": [
         "WWWWW..",
         "W...W..",
         "W.BBB..",
         "W.BYB..",
         "WWBBBWW",
         "....W.W",
         "....WWW",
     ],
     "clues": ["slash:0:0", "bslash:2:2"]},

    {"kind": "quad", "id": 27, "chapter": CH4, "title": "Roata Soarelui",
     "subtitle": "4-WAY MIRROR! Four brass needles stitch every wing at once!",
     "lore": "Roata Soarelui: ancient Carpathian sun wheel of light and renewal.",
     "uv": [
         "..RRR..",
         "..R.R..",
         "RRRYRRR",
         "R.YYY.R",
         "RRRYRRR",
         "..R.R..",
         "..RRR..",
     ],
     "clues": ["slash:0:2"]},

    {"kind": "quad", "id": 28, "chapter": CH4, "title": "Steaua cu Opt Colțuri",
     "subtitle": "Four needles weave an intricate 9x9 Romanian eight-point star!",
     "lore": "Steaua cu Opt Colțuri: iconic eight-point star of Romanian ie blouses.",
     "uv": [
         "..RRRRR..",
         "..R...R..",
         "RRR.K.RRR",
         "R..KKK..R",
         "R.KKYKK.R",
         "R..KKK..R",
         "RRR.K.RRR",
         "..R...R..",
         "..RRRRR..",
     ],
     "clues": ["slash:0:2"]},

    {"kind": "quad", "id": 29, "chapter": CH4, "title": "Cunună de Muscel",
     "subtitle": "A 9x9 braided pine, crimson, and gold wedding rosette in 4x mirror.",
     "lore": "Muscel: celebrated for dense crimson, gold, and pine festive embroidery.",
     "uv": [
         ".GG...GG.",
         "G.GGGGG.G",
         "GG..R..GG",
         ".G.RRR.G.",
         ".GRRYRRG.",
         ".G.RRR.G.",
         "GG..R..GG",
         "G.GGGGG.G",
         ".GG...GG.",
     ],
     "clues": ["slash:0:2"]},

    {"kind": "quad", "id": 30, "chapter": CH4, "title": "Marea Ie Românească",
     "subtitle": "Grand Finale: an 11x11 royal heirloom rosette stitched with 4 needles!",
     "lore": "Ia Românească: UNESCO-honored living art of Romanian folk heritage.",
     "uv": [
         "...KKKKK...",
         "...K...K...",
         "..KKRRRKK..",
         "KKK.RGR.KKK",
         "K.RRRGRRR.K",
         "K.RGGYGGR.K",
         "K.RRRGRRR.K",
         "KKK.RGR.KKK",
         "..KKRRRKK..",
         "...K...K...",
         "...KKKKK...",
     ],
     "clues": ["slash:0:3"]},

    # ==========================================================================
    # JAPAN · KOGIN-ZASHI & SASHIKO (101 - 106)
    # ==========================================================================
    {"kind": "normal", "id": 101, "collection": "japan", "chapter": JP_CH1, "title": "Modoko",
     "subtitle": "Classic Tsugaru indigo diamond eye, thin filigree locks in 1 swipe.",
     "lore": "Modoko: foundational counted diamond stitched in snowy northern Aomori.",
     "uv": [
         "BBBBB",
         "B...B",
         "B.B.B",
         "B...B",
         "BBBBB",
     ]},

    {"kind": "normal", "id": 102, "collection": "japan", "chapter": JP_CH1, "title": "Uroko",
     "subtitle": "Interlocking indigo and charcoal dragon-scale diamonds.",
     "lore": "Uroko: protective fish-and-dragon scale motif warding off misfortune.",
     "uv": [
         "BBB..",
         "B.B..",
         "BBKKK",
         "..K.K",
         "..KKK",
     ],
     "clues": ["slash:0:0"]},

    {"kind": "mirror", "id": 103, "collection": "japan", "chapter": JP_CH1, "title": "Asanoha",
     "subtitle": "Twin-needle indigo hemp-leaf star framing a crimson seal.",
     "lore": "Asanoha: resilient hemp-leaf star stitched for children's healthy growth.",
     "uv": [
         "..BBB..",
         "..B.B..",
         "BBB.BBB",
         "B..R..B",
         "BBB.BBB",
         "..B.B..",
         "..BBB..",
     ],
     "clues": ["slash:0:2"]},

    {"kind": "bead", "id": 104, "collection": "japan", "chapter": JP_CH2, "title": "Shippō",
     "subtitle": "Gold beads lock nested indigo and charcoal Seven Treasures rings.",
     "lore": "Shippō: 'Seven Treasures', symbolizing endless harmony and good fortune.",
     "slash_uv": [
         "BKKKKKB",
         "B.....B",
         "B.KBB.B",
         "B.KYK.B",
         "B.BBK.B",
         "B.....B",
         "BKKKKKB",
     ][:0] or [
         "BKKKKKB",
         "B.....B",
         "B.KBK.B",
         "B.KYK.B",
         "B.KBK.B",
         "B.....B",
         "BKKKKKB",
     ],
     "bslash_uv": [
         "KKKKKKK",
         "B.....B",
         "B.BBB.B",
         "B.KYK.B",
         "B.BBB.B",
         "B.....B",
         "KKKKKKK",
     ],
     "clues": ["slash:0:0", "bslash:2:2"]},

    {"kind": "quad", "id": 105, "collection": "japan", "chapter": JP_CH2, "title": "Kagome",
     "subtitle": "Four brass needles weave a crisp 9x9 woven bamboo lattice!",
     "lore": "Kagome: traditional woven bamboo-basket star protecting homes.",
     "uv": [
         "B.BBBBB.B",
         ".BB.B.BB.",
         "BB.BBB.BB",
         "B.B...B.B",
         "BBB.Y.BBB",
         "B.B...B.B",
         "BB.BBB.BB",
         ".BB.B.BB.",
         "B.BBBBB.B",
     ],
     "clues": ["slash:0:2"]},

    {"kind": "quad", "id": 106, "collection": "japan", "chapter": JP_CH2, "title": "Kiku Mon",
     "subtitle": "4-Way Mirror: an imperial indigo, mulberry wine, and gold chrysanthemum.",
     "lore": "Kiku: the sacred autumn chrysanthemum symbolizing longevity and renewal.",
     "uv": [
         ".BB...BB.",
         "B.BBBBB.B",
         "BB..W..BB",
         ".B.WWW.B.",
         ".BWWYWWB.",
         ".B.WWW.B.",
         "BB..W..BB",
         "B.BBBBB.B",
         ".BB...BB.",
     ],
     "clues": ["slash:0:2"]},

    # ==========================================================================
    # NORWAY · SELBU & HARDANGER (201 - 206)
    # ==========================================================================
    {"kind": "normal", "id": 201, "collection": "norway", "chapter": NO_CH1, "title": "Hardanger Rute",
     "subtitle": "Crisp hollow Nordic diamond cutwork anchored on a navy center.",
     "lore": "Hardangersøm: geometric whitework & indigo counted embroidery from western fjords.",
     "uv": [
         "BBBBB",
         "B...B",
         "B.R.B",
         "B...B",
         "BBBBB",
     ]},

    {"kind": "normal", "id": 202, "collection": "norway", "chapter": NO_CH1, "title": "Fjord Bølge",
     "subtitle": "Stepped Nordic navy and crimson wave bands echo fjord waters.",
     "lore": "Bølge: rhythmic mountain-and-fjord bands woven into coastal bunad trim.",
     "uv": [
         "BBBBB",
         "B...B",
         "BBBBB",
         "RRRRR",
         "R...R",
         "RRRRR",
     ],
     "clues": ["slash:0:0", "bslash:3:0"]},

    {"kind": "mirror", "id": 203, "collection": "norway", "chapter": NO_CH1, "title": "Marius Stjerne",
     "subtitle": "Twin needles stitch a classic Norwegian crimson-and-navy sweater star.",
     "lore": "Mariusmønster: beloved mid-century Norwegian alpine diamond heritage.",
     "uv": [
         "BBBB...",
         "B..B...",
         "B.RRR..",
         "B.RYR..",
         "..RRR..",
         "....BBB",
         "....BBB",
     ][:0] or [
         "BBBBB..",
         "B...B..",
         "B.RRR..",
         "B.RYR..",
         "BBRRRBB",
         "....B.B",
         "....BBB",
     ],
     "clues": ["slash:0:0", "bslash:2:2"]},

    {"kind": "bead", "id": 204, "collection": "norway", "chapter": NO_CH2, "title": "Hardanger Krans",
     "subtitle": "Gilded corner beads bind hollow Nordic navy and crimson frames.",
     "lore": "Hardanger Wreath: festive bridal embroidery accented with metallic shimmer.",
     "slash_uv": [
         "BRRRRRB",
         "B.....B",
         "B.RBR.B",
         "B.RYR.B",
         "B.RBR.B",
         "B.....B",
         "BRRRRRB",
     ],
     "bslash_uv": [
         "RRRRRRR",
         "B.....B",
         "B.BBB.B",
         "B.RYR.B",
         "B.BBB.B",
         "B.....B",
         "RRRRRRR",
     ],
     "clues": ["slash:0:0", "bslash:2:2"]},

    {"kind": "quad", "id": 205, "collection": "norway", "chapter": NO_CH2, "title": "Snøkrystall",
     "subtitle": "4-Way Mirror: four brass needles weave a crystalline Nordic snowflake!",
     "lore": "Snøkrystall: winter frost star bringing light through long Arctic nights.",
     "uv": [
         "B...B...B",
         ".B..B..B.",
         "..BBBBB..",
         "..B...B..",
         "BBB.Y.BBB",
         "..B...B..",
         "..BBBBB..",
         ".B..B..B.",
         "B...B...B",
     ][:0] or [
         "..BBBBB..",
         "..B...B..",
         "BBB.R.BBB",
         "B..RRR..B",
         "B.RRYRR.B",
         "B..RRR..B",
         "BBB.R.BBB",
         "..B...B..",
         "..BBBBB..",
     ],
     "clues": ["slash:0:2"]},

    {"kind": "quad", "id": 206, "collection": "norway", "chapter": NO_CH2, "title": "Selburose",
     "subtitle": "Iconic 11x11 eight-point Norwegian Selburose stitched with 4 needles!",
     "lore": "Selburose: Norway's world-famous eight-petaled winter rose from Selbu.",
     "uv": [
         "BBB.....BBB",
         "B.B..B..B.B",
         "BBB.BBB.BBB",
         "....B.B....",
         "..BBRRRBB..",
         ".BB.RYR.BB.",
         "..BBRRRBB..",
         "....B.B....",
         "BBB.BBB.BBB",
         "B.B..B..B.B",
         "BBB.....BBB",
     ],
     "clues": ["slash:0:0"]},

    # ==========================================================================
    # MEXICO · HUICHOL (WIXÁRIKA) & MAZAHUA (301 - 306)
    # ==========================================================================
    {"kind": "normal", "id": 301, "collection": "mexico", "chapter": MX_CH1, "title": "Ojo de Dios",
     "subtitle": "Turquoise and gold diamond eye, swipe the thin filigree walls.",
     "lore": "Tsikuri (Ojo de Dios): sacred Wixárika eye of clarity and spiritual protection.",
     "uv": [
         "TTTTT",
         "T...T",
         "T.Y.T",
         "T...T",
         "TTTTT",
     ]},

    {"kind": "bead", "id": 302, "collection": "mexico", "chapter": MX_CH1, "title": "Chaquira",
     "subtitle": "Twelve gleaming beads weave crimson, pine, and gold Huichol beadwork!",
     "lore": "Chaquira: luminous Mexican glass beadwork arranged in sacred geometric rows.",
     "slash_uv":  ["RRGG", "RRGG", "RRGG", "RRGG"],
     "bslash_uv": ["YYYY", "YYYY", "RRRR", "RRRR"],
     "clues": ["slash:0:0", "bslash:0:0"]},

    {"kind": "normal", "id": 303, "collection": "mexico", "chapter": MX_CH1, "title": "Cempasúchil",
     "subtitle": "Radiant golden marigold petals bloom inside an emerald wreath.",
     "lore": "Flor de Cempasúchil: golden marigold guiding ancestors home with sunlight.",
     "uv": [
         "..GGG..",
         ".G...G.",
         "G.YYY.G",
         "G.YRY.G",
         "G.YYY.G",
         ".G...G.",
         "..GGG..",
     ],
     "clues": ["slash:2:0", "bslash:2:2"]},

    {"kind": "bead", "id": 304, "collection": "mexico", "chapter": MX_CH2, "title": "Estrella Mazahua",
     "subtitle": "Gold beads lock a crimson-and-indigo Mazahua fiesta star.",
     "lore": "Mazahua: vibrant central Mexican cross-stitch celebrating earth and sky.",
     "slash_uv": [
         "GRRRRRG",
         "G.....G",
         "G.RGR.G",
         "G.RYR.G",
         "G.RGR.G",
         "G.....G",
         "GRRRRRG",
     ],
     "bslash_uv": [
         "RRRRRRR",
         "G.....G",
         "G.GGG.G",
         "G.RYR.G",
         "G.GGG.G",
         "G.....G",
         "RRRRRRR",
     ],
     "clues": ["slash:0:0", "bslash:2:2"]},

    {"kind": "mirror", "id": 305, "collection": "mexico", "chapter": MX_CH2, "title": "Águila Huichol",
     "subtitle": "Twin needles stitch symmetrical crimson wings around a golden heart.",
     "lore": "Águila: sacred Wixárika double-headed eagle carrying prayers skyward.",
     "uv": [
         "..RRRRR",
         "..R...R",
         "RRR.R.R",
         "R..Y..R",
         "R.R.RRR",
         "R...R..",
         "RRRRR..",
     ],
     "clues": ["slash:0:6"]},

    {"kind": "quad", "id": 306, "collection": "mexico", "chapter": MX_CH2, "title": "Gran Ojo de Dios",
     "subtitle": "4-Way Mirror: concentric turquoise, mulberry wine, gold & crimson God's Eye!",
     "lore": "Gran Tsikuri: four concentric sacred diamond rings of Wixárika harmony.",
     "uv": [
         "TTTTTTTTTTT",
         "T.........T",
         "T.WWWWWWW.T",
         "T.W.....W.T",
         "T.W.YYY.W.T",
         "T.W.YRY.W.T",
         "T.W.YYY.W.T",
         "T.W.....W.T",
         "T.WWWWWWW.T",
         "T.........T",
         "TTTTTTTTTTT",
     ]},

    # ==========================================================================
    # MOROCCO · TARZ EL FASSI & AMAZIGH (401 - 406)
    # ==========================================================================
    {"kind": "normal", "id": 401, "collection": "morocco", "chapter": MA_CH1, "title": "Yaz Amazigh",
     "subtitle": "Clean Berber crimson-and-gold filigree framed around an open diamond.",
     "lore": "Yaz: ancient Amazigh symbol of the free spirit across the Atlas Mountains.",
     "uv": [
         "GGGGG",
         "G...G",
         "G.Y.G",
         "G...G",
         "GGGGG",
     ]},

    {"kind": "normal", "id": 402, "collection": "morocco", "chapter": MA_CH1, "title": "Atlas Chevrons",
     "subtitle": "Crisp charcoal and crimson Berber kilim bands with open diamond eyes.",
     "lore": "High Atlas: geometric hand-woven motifs guarding mountain hearths.",
     "uv": [
         "RRRRR",
         "R...R",
         "RRRRR",
         "KKKKK",
         "K...K",
         "KKKKK",
     ],
     "clues": ["slash:0:0", "bslash:3:0"]},

    {"kind": "mirror", "id": 403, "collection": "morocco", "chapter": MA_CH1, "title": "Tarz el Fassi",
     "subtitle": "Twin needles stitch reversible Fez indigo-and-gold counted embroidery.",
     "lore": "Tarz el Fassi: prized Fez embroidery identically crisp on front and back.",
     "uv": [
         "..BBB..",
         "..B.B..",
         "BBBYBBB",
         "B.YYY.B",
         "BBBYBBB",
         "..B.B..",
         "..BBB..",
     ],
     "clues": ["slash:0:2"]},

    {"kind": "bead", "id": 404, "collection": "morocco", "chapter": MA_CH2, "title": "Zellij Mosaic",
     "subtitle": "Gleaming gold beads lock emerald and Fez indigo tilework.",
     "lore": "Zellij: hand-chiseled Moroccan mosaic tiles famed for geometric poise.",
     "slash_uv": [
         "..BBBBB..",
         "..B...B..",
         "BYBGGGBYB",
         "B..G.G..B",
         "B.BGYGB.B",
         "B..G.G..B",
         "BYBGGGBYB",
         "..B...B..",
         "..BBBBB..",
     ][:0] or [
         "..BBBBB..",
         "..B...B..",
         "BYBGYGBYB",
         "B..G.G..B",
         "B.BGYGB.B",
         "B..G.G..B",
         "BYBGYGBYB",
         "..B...B..",
         "..BBBBB..",
     ],
     "bslash_uv": [
         "..BBBBB..",
         "..B...B..",
         "YYYYYYYYY",
         "B..G.G..B",
         "B.BGYGB.B",
         "B..G.G..B",
         "YYYYYYYYY",
         "..B...B..",
         "..BBBBB..",
     ],
     "clues": ["slash:2:0", "bslash:0:2", "slash:2:3"]},

    {"kind": "quad", "id": 405, "collection": "morocco", "chapter": MA_CH2, "title": "Khatam Star",
     "subtitle": "4-Way Mirror: Fez turquoise, indigo, and gold eight-point seal!",
     "lore": "Khatam: the sacred Moroccan eight-point star of wisdom and symmetry.",
     "uv": [
         "..TTTTT..",
         "..T...T..",
         "TTT.B.TTT",
         "T..BBB..T",
         "T.BBYBB.T",
         "T..BBB..T",
         "TTT.B.TTT",
         "..T...T..",
         "..TTTTT..",
     ],
     "clues": ["slash:0:2"]},

    {"kind": "quad", "id": 406, "collection": "morocco", "chapter": MA_CH2, "title": "Grand Zellij Star",
     "subtitle": "Royal 11x11 Fez octagram in turquoise, indigo, gold, and mulberry wine!",
     "lore": "Medina of Fez: interlocking eight-point Zellij jewel of North African art.",
     "uv": [
         "..TTTTTTT..",
         "..T.....T..",
         "TTBBBBBBBTT",
         "T.B.....B.T",
         "T.B.YYY.B.T",
         "T.B.YWY.B.T",
         "T.B.YYY.B.T",
         "T.B.....B.T",
         "TTBBBBBBBTT",
         "..T.....T..",
         "..TTTTTTT..",
     ],
     "clues": ["slash:0:2"]},

    # ==========================================================================
    # MASTER LOOM · 120 IQ EXPERT PUZZLES (501 - 510)
    # ==========================================================================
    {"kind": "normal", "id": 501, "collection": "master", "chapter": MS_CH1, "title": "Split Labyrinth",
     "subtitle": "Zero clues! Deduce where the 2+3 split diagonals interlock.",
     "lore": "Expert Logic · Measure every 5-cell spine before laying a single stitch.",
     "uv": [
         "RRRKK",
         "RRRKK",
         "RRRRR",
         "BBBBB",
         "BBBBB",
     ],
     "splits": {"bslash:2:0": [2, 3], "bslash:3:0": [3, 2]}},

    {"kind": "normal", "id": 502, "collection": "master", "chapter": MS_CH1, "title": "Carpathian Cipher",
     "subtitle": "Zero clues, three dyes, and four hidden 2+2 split seams.",
     "lore": "Expert Logic · Only color-matching at the wine heart separates turquoise from indigo.",
     "uv": [
         "TTTT..",
         "TTTT..",
         "TTWWBB",
         "TTWWBB",
         "..BBBB",
         "..BBBB",
     ],
     "splits": {"slash:0:0": [2, 2], "bslash:0:0": [2, 2], "slash:2:5": [2, 2], "bslash:5:2": [2, 2]}},

    {"kind": "normal", "id": 503, "collection": "master", "chapter": MS_CH1, "title": "Four-Dye Matrix",
     "subtitle": "One tacked clue anchors a dense 6x6 four-dye interlocking weave.",
     "lore": "Expert Logic · Trace crossing parity across all nine 2x2 color chambers.",
     "uv": [
         "RRWWBB",
         "RRWWBB",
         "BBGGWW",
         "BBGGWW",
         "WWRRGG",
         "WWRRGG",
     ],
     "clues": ["slash:0:0"]},

    {"kind": "normal", "id": 504, "collection": "master", "chapter": MS_CH1, "title": "Sibiu Paradox",
     "subtitle": "Zero clues! Asymmetric 2+4 and 3+3 splits guard the hollow core.",
     "lore": "Expert Logic · A careless 3-stitch opening traps the 4-stitch walls.",
     "uv": [
         "KKKKKK",
         "KKKKKK",
         "KK..RR",
         "KK..RR",
         "RRRRRR",
         "RRRRRR",
     ],
     "splits": {"slash:0:0": [2, 2], "bslash:0:0": [3, 3], "bslash:1:0": [2, 4], "bslash:4:0": [4, 2], "bslash:5:0": [3, 3]}},

    {"kind": "normal", "id": 505, "collection": "master", "chapter": MS_CH1, "title": "Golden Axis",
     "subtitle": "Zero clues! Balance split golden rails between turquoise and indigo wings.",
     "lore": "Expert Logic · Anchor the 4-stitch golden axis to unlock the opposing wings.",
     "uv": [
         "..TTT..",
         "..TTT..",
         "TTYYYTT",
         "TTYYYTT",
         "BBYYYBB",
         "BBYYYBB",
         "..BBB..",
         "..BBB..",
     ],
     "splits": {"slash:2:2": [2, 2], "slash:2:4": [2, 2]}},

    {"kind": "bead", "id": 506, "collection": "master", "chapter": MS_CH2, "title": "Paiete Enigma",
     "subtitle": "Three dyes braid through 24 gold beads, separate '/' from '\\'!",
     "lore": "Grandmaster Beads · Every 6-stitch ribbon crosses two rival hues cleanly.",
     "slash_uv": [
         "RRTTWW",
         "RRTTWW",
         "WWBBTT",
         "WWBBTT",
         "TTWWRR",
         "TTWWRR",
     ],
     "bslash_uv": [
         "RRRRRR",
         "RRRRRR",
         "TTTTTT",
         "TTTTTT",
         "WWWWWW",
         "WWWWWW",
     ],
     "clues": ["slash:0:0"]},

    {"kind": "bead", "id": 507, "collection": "master", "chapter": MS_CH2, "title": "Zellij Cipher",
     "subtitle": "Zero clues! Deduce how turquoise, wine, and indigo braid across beads.",
     "lore": "Grandmaster Beads · Non-beaded cells forbid clashes; use them as your compass.",
     "slash_uv": [
         "TTTT..",
         "TTTT..",
         "TTWWBB",
         "TTWWBB",
         "..BBBB",
         "..BBBB",
     ],
     "bslash_uv": [
         "TTBB..",
         "TTBB..",
         "WWWWWW",
         "WWWWWW",
         "..BBTT",
         "..BBTT",
     ]},

    {"kind": "mirror", "id": 508, "collection": "master", "chapter": MS_CH2, "title": "Mirror Gambit",
     "subtitle": "Zero clues in Twin Mirror! Three hidden 2+2 splits bend across the seam.",
     "lore": "Grandmaster Mirror · Visualize both brass needles crossing the golden spine.",
     "uv": [
         "WWWW..",
         "WWWW..",
         "WWYYRR",
         "WWYYRR",
         "..RRRR",
         "..RRRR",
     ],
     "splits": {"slash:0:0": [2, 2], "slash:0:1": [2, 2], "slash:2:4": [2, 2]}},

    {"kind": "mirror", "id": 509, "collection": "master", "chapter": MS_CH2, "title": "Nested Paradox",
     "subtitle": "Only 7 bobbins, zero clues, asymmetric 3+4 and 2+5 outer walls!",
     "lore": "Grandmaster Filigree · Smallest tray, sharpest trap: count the corners first.",
     "uv": [
         "KKKKKKK",
         "K.....K",
         "K.RRR.K",
         "K.RYR.K",
         "K.RRR.K",
         "K.....K",
         "KKKKKKK",
     ],
     "splits": {"slash:0:0": [3, 4], "slash:0:6": [2, 5]}},

    {"kind": "quad", "id": 510, "collection": "master", "chapter": MS_CH2, "title": "Grandmaster Ie",
     "subtitle": "Zero clues: 11x11 4-Way Mirror with hidden 2+3 crown split",
     "lore": "Grandmaster Finale · 73 stitches, 85% opening traps, 10 unforgettable swipes.",
     "uv": [
         "...WWWWW...",
         "...W...W...",
         "..WWTTTWW..",
         "WWW.TBT.WWW",
         "W.TTTBTTT.W",
         "W.TBBYBBT.W",
         "W.TTTBTTT.W",
         "WWW.TBT.WWW",
         "..WWTTTWW..",
         "...W...W...",
         "...WWWWW...",
     ],
     "splits": {"bslash:0:3": [2, 3]}},
]


# Verify and emit!
compiled = []
col_nums = {}
for s in SPECS:
    if s["kind"] == "normal":
        c = compile_normal_level(s)
    elif s["kind"] == "bead":
        c = compile_bead_level(s)
    elif s["kind"] == "mirror":
        c = compile_symmetric_level(s, "mirror")
    elif s["kind"] == "quad":
        c = compile_symmetric_level(s, "quad")
    cid = c["collection"]
    col_nums[cid] = col_nums.get(cid, 0) + 1
    c["num"] = col_nums[cid]
    compiled.append(c)

    bkeys = set(f"{st['color']}:{st['len']}" for st in c["solution_strokes"])
    bcount = len(c["solution_strokes"])
    xcount = sum(ch != "." for row in c["uv"] for ch in row)
    tags = []
    if c["beads"]: tags.append(f"{len(c['beads'])} beads")
    if c["filigree"]: tags.append(f"{len(c['filigree'])} fil")
    if c["knots"]: tags.append(f"{len(c['knots'])} knots")
    if c["symmetry"] != "none": tags.append(c["symmetry"].upper())
    extra = " | " + ", ".join(tags) if tags else ""
    print(f"[{cid:7s} #{c['num']:02d}] id={c['id']:3d} [{c['mechanic']:7s}] {c['title']:20s} | {c['U']:2d}x{c['V']:<2d} | {xcount:2d} X | {len(bkeys)} trays | {bcount:2d} bobbins{extra}")

os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump({"version": 4, "collections": COLLECTIONS, "levels": compiled}, f, indent=2, ensure_ascii=False)
print(f"\nWrote {len(COLLECTIONS)} collections & {len(compiled)} verified world levels (v4) -> {OUT_PATH}")
