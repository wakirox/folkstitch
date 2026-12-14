#!/usr/bin/env python3
"""Expand Folkstitch from 128 to 220 globally unique folk embroidery patterns across all 10 collections,
rate every puzzle with the constraint-propagation + MRV backtracking solver, and sort every collection
strictly monotonically by solver difficulty (zero Easy-after-Hard momentum drops).

Roster expansion (all 128 existing level IDs preserved intact for save compatibility):
  - Romania     : 32 -> 36 (+4 Master finale motifs: IDs 33..36)
  - Japan       : 10 -> 20 (+10: IDs 111..120)
  - Norway      : 10 -> 20 (+10: IDs 211..220)
  - Mexico      : 10 -> 20 (+10: IDs 311..320)
  - Morocco     : 10 -> 20 (+10: IDs 411..420)
  - Ukraine     : 10 -> 20 (+10: IDs 611..620)
  - Peru        : 10 -> 20 (+10: IDs 711..720)
  - Greece      : 10 -> 20 (+10: IDs 811..820)
  - India       : 10 -> 20 (+10: IDs 911..920)
  - Master Loom : 16 -> 24 (+8 Master-tier puzzles: IDs 517..524)
  Total: 220 globally unique, solver-verified puzzles across 10 collections.
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from compute_difficulty import compute_level_difficulty  # noqa: E402
from expand_to_128 import (  # noqa: E402
    bobbin_key,
    classify_cells,
    color_at,
    expand_symmetry,
    simplify_color,
    stroke_canon_key,
    verify_exact,
)

LEVELS_PATH = ROOT / "assets" / "data" / "levels.json"

NEW_IDS_SET = (
    set(range(33, 37))
    | set(range(111, 121))
    | set(range(211, 221))
    | set(range(311, 321))
    | set(range(411, 421))
    | set(range(517, 525))
    | set(range(611, 621))
    | set(range(711, 721))
    | set(range(811, 821))
    | set(range(911, 921))
)

COLLECTION_CHAPTERS = {
    "romania": [
        "Chapter I · Sibiu & Maramureș",
        "Chapter II · Moldova & Bucovina",
        "Chapter III · Oltenia & Vrancea",
        "Chapter IV · Argeș & Muscel",
    ],
    "japan": [
        "Tsugaru · Kogin & Sashiko",
        "Kyoto · Classical Wagara",
    ],
    "norway": [
        "Fjord & Valley · Bunad",
        "Hardanger & Selbu · Stars",
    ],
    "mexico": [
        "Sierra Madre · Folk Craft",
        "Mazahua & Wixárika",
    ],
    "morocco": [
        "Atlas · Amazigh & Fez",
        "Medina · Zellij Stars",
    ],
    "ukraine": [
        "Podillia · Red & Black",
        "Carpathians · Hutsul Loom",
    ],
    "peru": [
        "Sacred Valley · Chinchero",
        "Lake Titicaca · Taquile",
    ],
    "greece": [
        "Cyclades · Aegean Blue",
        "Epirus & Crete · Heritage",
    ],
    "india": [
        "Punjab · Phulkari Silk",
        "Kutch · Suf & Bagh",
    ],
    "master": [
        "Master I · Split & Color Logic",
        "Master II · Grandmaster Loom",
        "Master III · Variegated Floss",
    ],
}


def silhouette_sig(uv: list[str]) -> str:
    return "|".join("".join("#" if ch != "." else "." for ch in row) for row in uv)


def apply_palette(grid_tpl: list[str], pal: dict[str, str]) -> list[str]:
    out = []
    for row in grid_tpl:
        out.append("".join("." if ch == "." else pal[ch] for ch in row))
    return out


def make_grid(U: int, V: int, fn) -> list[str]:
    return ["".join(fn(u, v) for v in range(V)) for u in range(U)]


# ---------------------------------------------------------------------------
# Authentic folk-embroidery geometric motif generators (each produces a
# clean, culturally resonant silhouette using symbolic dye slots A, B, C, D).
# ---------------------------------------------------------------------------

def motif_lattice_weave(U: int, V: int, u_bars: list[int], v_bars: list[int], accents: list[tuple[int, int]] | None = None, cuts: set[tuple[int, int]] | None = None) -> tuple[list[str], list[str]]:
    """Interlaced dual-color trellis: v_bars (du=1) carry slash dyes A/C, u_bars (dv=1) carry bslash
    dyes B/D -> gleaming Gold Beads at every true crossing, with filigree/knot cells harmonized!"""
    cuts = cuts or set()
    accents = accents or []
    s_grid = [["." for _ in range(V)] for _ in range(U)]
    b_grid = [["." for _ in range(V)] for _ in range(U)]
    for idx, u in enumerate(u_bars):
        col = "B" if idx % 2 == 0 else "D"
        for v in range(V):
            if (u, v) not in cuts:
                b_grid[u][v] = col
                if s_grid[u][v] == ".":
                    s_grid[u][v] = col
    for idx, v in enumerate(v_bars):
        col = "A" if idx % 2 == 0 else "C"
        for u in range(U):
            if (u, v) not in cuts:
                s_grid[u][v] = col
                if b_grid[u][v] == ".":
                    b_grid[u][v] = col
    for u, v in accents:
        if 0 <= u < U and 0 <= v < V and (u, v) not in cuts:
            s_grid[u][v] = "C"
            b_grid[u][v] = "C"

    # Harmonize any filigree/knot cell (missing either u-neighbor or v-neighbor) so only true
    # >=2 x >=2 crossings carry dual-color Gold Beads!
    for u in range(U):
        for v in range(V):
            if s_grid[u][v] == ".":
                continue
            has_u_nb = (u > 0 and s_grid[u - 1][v] != ".") or (u + 1 < U and s_grid[u + 1][v] != ".")
            has_v_nb = (v > 0 and b_grid[u][v - 1] != ".") or (v + 1 < V and b_grid[u][v + 1] != ".")
            if has_u_nb and not has_v_nb:
                b_grid[u][v] = s_grid[u][v]
            elif has_v_nb and not has_u_nb:
                s_grid[u][v] = b_grid[u][v]
            elif not has_u_nb and not has_v_nb:
                b_grid[u][v] = s_grid[u][v]

    return ["".join(r) for r in s_grid], ["".join(r) for r in b_grid]


def motif_stepped_medallion(variant: int) -> list[str]:
    """Stepped heirloom medallions & concentric folk frames (classic/variegated/mirror/quad)."""
    if variant == 0:
        # 7x7 Asymmetric stepped crown banner
        return [
            ".AAAAA.",
            "AA.B.AA",
            "A.BBB.A",
            "ABBCBBA",
            "A.BBB.A",
            "AA...AA",
            ".A.C.A.",
        ]
    if variant == 1:
        # 7x8 Woven sash with twin diamond windows
        return [
            ".AAAAAA.",
            "AA.BB.AA",
            "A.BBBB.A",
            "ABBCCBBA",
            "A.BBBB.A",
            "AA.BB.AA",
            ".A.CC.A.",
        ]
    if variant == 2:
        # 8x7 Loom runner with central altar cross
        return [
            ".AAAAA.",
            "AA.B.AA",
            "A.BBB.A",
            "ABB.BBA",
            "ABB.BBA",
            "A.BBB.A",
            "AA.B.AA",
            ".AA.AA.",
        ]
    if variant == 3:
        # 8x8 Double-bordered folk star frame (symmetric)
        return [
            ".AAAAAA.",
            "AA.BB.AA",
            "A.B..B.A",
            "AB.CC.BA",
            "AB.CC.BA",
            "A.B..B.A",
            "AA.BB.AA",
            ".AAAAAA.",
        ]
    if variant == 4:
        # 9x9 Grand quad-symmetric 8-point rosette with openwork petals
        return [
            "..AAAAA..",
            ".AA.B.AA.",
            "AA.BBB.AA",
            "A.BB.BB.A",
            "ABB.C.BBA",
            "A.BB.BB.A",
            "AA.BBB.AA",
            ".AA.B.AA.",
            "..AAAAA..",
        ]
    if variant == 5:
        # 9x9 Mirror-symmetric folk tree of life / chalice
        return [
            "..AAAAA..",
            ".AA...AA.",
            "AA.BBB.AA",
            "A.BB.BB.A",
            "A.B.C.B.A",
            "AA.BBB.AA",
            ".A.B.B.A.",
            ".AA.C.AA.",
            "..AA.AA..",
        ]
    if variant == 6:
        # 7x9 Elongated tapestry border with three medallions
        return [
            ".AAAAAAA.",
            "AA.B.B.AA",
            "A.BBBBB.A",
            "ABB.C.BBA",
            "A.BBBBB.A",
            "AA.B.B.AA",
            ".AA.C.AA.",
        ]
    if variant == 7:
        # 8x8 Diagonal chevron weave (non-symmetric, high deduction!)
        return [
            "AAA..BBB",
            "AA.BB.BB",
            "A.BBBB.B",
            ".BBCCBB.",
            ".BBCCBB.",
            "B.BBBB.A",
            "BB.BB.AA",
            "BBB..AAA",
        ]
    if variant == 8:
        # 9x7 Tall ceremonial tapestry banner
        return [
            "..AAA..",
            ".AABAA.",
            "AA.B.AA",
            "ABBCBBA",
            "A.BBB.A",
            "ABBCBBA",
            "AA.B.AA",
            ".AABAA.",
            "..AAA..",
        ]
    if variant == 9:
        # 11x11 Grand royal folk mandala (quad symmetric)
        return [
            "...AAAAA...",
            "..AA.B.AA..",
            ".AA.BBB.AA.",
            "AA.BB.BB.AA",
            "A.BB.C.BB.A",
            "ABB.CCC.BBA",
            "A.BB.C.BB.A",
            "AA.BB.BB.AA",
            ".AA.BBB.AA.",
            "..AA.B.AA..",
            "...AAAAA...",
        ]
    if variant == 10:
        # 8x8 Interlocked Greek-key inspired stepped square
        return [
            "AAAAAAAA",
            "A......A",
            "A.BBBB.A",
            "A.B..B.A",
            "A.B.CB.A",
            "A.B..B.A",
            "A.BBBB.A",
            "AAAAAAAA",
        ]
    if variant == 11:
        # 9x9 Octagonal cathedral rose with outer barbs
        return [
            ".AA...AA.",
            "AA.AAA.AA",
            ".AABBBAA.",
            "AAB...BAA",
            "ABB.C.BBA",
            "AAB...BAA",
            ".AABBBAA.",
            "AA.AAA.AA",
            ".AA...AA.",
        ]
    if variant == 12:
        # 8x9 Wide braided belt with alternating stars
        return [
            ".AA...AA.",
            "AAAA.AAAA",
            "A.BBBB..A",
            "AB.CCC.BA",
            "AB.CCC.BA",
            "A..BBBB.A",
            "AAAA.AAAA",
            ".AA...AA.",
        ]
    if variant == 13:
        # 9x8 Vertical braided apron motif
        return [
            ".AAAAAA.",
            "AA.BB.AA",
            "A.BBBB.A",
            "AB.CC.BA",
            "ABBCCBBA",
            "AB.CC.BA",
            "A.BBBB.A",
            "AA.BB.AA",
            ".AA..AA.",
        ]
    if variant == 14:
        # 10x10 Grand nested diamond courtyard
        return [
            "..AAAAAA..",
            ".AA.BB.AA.",
            "AA.BBBB.AA",
            "A.BB..BB.A",
            "ABB.CC.BBA",
            "ABB.CC.BBA",
            "A.BB..BB.A",
            "AA.BBBB.AA",
            ".AA.BB.AA.",
            "..AAAAAA..",
        ]
    if variant == 15:
        # 7x7 Split-corner loom diamond
        return [
            "AA.A.AA",
            "A.BBB.A",
            ".BB.BB.",
            "AB.C.BA",
            ".BB.BB.",
            "A.BBB.A",
            "AA.A.AA",
        ]
    raise ValueError(variant)


def carve_silhouette(grid: list[str], mode: int, col_alt: str = "C") -> list[str]:
    """Deterministically carve authentic embroidery notches/finials/windows so every regional variant
    has a genuinely distinct folk silhouette while preserving clean diagonal stitch structure."""
    U, V = len(grid), len(grid[0])
    g = [list(r) for r in grid]
    if mode == 0:
        return ["".join(r) for r in g]
    if mode == 1:
        # Trim outer corners into chamfered octagon
        for u, v in [(0, 0), (0, V - 1), (U - 1, 0), (U - 1, V - 1)]:
            g[u][v] = "."
    elif mode == 2:
        # Open top/bottom center gates
        g[0][V // 2] = "."
        g[U - 1][V // 2] = "."
    elif mode == 3:
        # Open left/right side windows
        g[U // 2][0] = "."
        g[U // 2][V - 1] = "."
    elif mode == 4:
        # Open all 4 cardinal gates (symmetric!)
        g[0][V // 2] = "."
        g[U - 1][V // 2] = "."
        g[U // 2][0] = "."
        g[U // 2][V - 1] = "."
    elif mode == 5:
        # Add corner embroidery barbs (symmetric if square!)
        for u, v in [(0, 0), (0, V - 1), (U - 1, 0), (U - 1, V - 1)]:
            g[u][v] = col_alt
    elif mode == 6:
        # Diagonal opposing notches (pinwheel-like asymmetry)
        g[0][1] = "."
        g[1][0] = "."
        g[U - 1][V - 2] = "."
        g[U - 2][V - 1] = "."
    elif mode == 7:
        # Opposite diagonal notches
        g[0][V - 2] = "."
        g[1][V - 1] = "."
        g[U - 1][1] = "."
        g[U - 2][0] = "."
    elif mode == 8:
        # Open 4 diagonal inner eyelets (symmetric!)
        for u, v in [(1, 1), (1, V - 2), (U - 2, 1), (U - 2, V - 2)]:
            if 0 <= u < U and 0 <= v < V:
                g[u][v] = "."
    elif mode == 9:
        # Crowned top-only spires (chalice silhouette)
        g[0][0] = col_alt
        g[0][V - 1] = col_alt
        g[U - 1][0] = "."
        g[U - 1][V - 1] = "."
    elif mode == 10:
        # Double-notched flanks
        if U >= 6 and V >= 6:
            g[2][0] = "."
            g[U - 3][0] = "."
            g[2][V - 1] = "."
            g[U - 3][V - 1] = "."
    elif mode == 11:
        # Double-notched crown & hem
        if U >= 6 and V >= 6:
            g[0][2] = "."
            g[0][V - 3] = "."
            g[U - 1][2] = "."
            g[U - 1][V - 3] = "."
    elif mode == 12:
        # Open center eyelet (ring medallion)
        g[U // 2][V // 2] = "."
    elif mode == 13:
        # Open 4 inner cardinal eyelets
        cu, cv = U // 2, V // 2
        for du, dv in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= cu + du < U and 0 <= cv + dv < V:
                g[cu + du][cv + dv] = "."
    elif mode == 14:
        # Asymmetric weaver's step cut
        g[0][0] = "."
        g[0][1] = "."
        g[U - 1][V - 1] = "."
        g[U - 1][V - 2] = "."
    elif mode == 15:
        # Four stepped corner finials
        if U >= 7 and V >= 7:
            g[0][1] = col_alt
            g[1][0] = col_alt
            g[0][V - 2] = col_alt
            g[1][V - 1] = col_alt
            g[U - 1][1] = col_alt
            g[U - 2][0] = col_alt
            g[U - 1][V - 2] = col_alt
            g[U - 2][V - 1] = col_alt
    return ["".join(r) for r in g]


def try_compile_level(
    *,
    lid: int,
    collection: str,
    chapter: str,
    title: str,
    lore: str,
    kind: str,
    variegated: bool,
    uv: list[str] | None = None,
    slash_uv: list[str] | None = None,
    bslash_uv: list[str] | None = None,
    split_long: bool = False,
    clue_count: int = 0,
) -> dict | None:
    """Compile a candidate motif with exact HoopBoard rules, pre-placing all 1-stitch knots as decorative
    clues and enforcing <= 7 canonical bobbin groups and 100% exact verification."""
    sym = "mirror" if kind == "mirror" else ("quad" if kind == "quad" else "none")
    if kind == "beads":
        assert slash_uv is not None and bslash_uv is not None
        U, V = len(slash_uv), len(slash_uv[0])
        s_cells = {(u, v): slash_uv[u][v] for u in range(U) for v in range(V) if slash_uv[u][v] != "."}
        b_cells = {(u, v): bslash_uv[u][v] for u in range(U) for v in range(V) if bslash_uv[u][v] != "."}
        if not s_cells or set(s_cells.keys()) != set(b_cells.keys()):
            return None
        beads = sorted([[u, v] for (u, v) in s_cells if s_cells[(u, v)] != b_cells[(u, v)]])
        if not beads:
            return None
        uv_out = slash_uv
    else:
        assert uv is not None
        U, V = len(uv), len(uv[0])
        s_cells = {(u, v): uv[u][v] for u in range(U) for v in range(V) if uv[u][v] != "."}
        if not s_cells:
            return None
        b_cells = dict(s_cells)
        beads = []
        uv_out = uv

    if sym in ("mirror", "quad"):
        if U != V:
            return None
        for u in range(U):
            for v in range(V):
                if s_cells.get((u, v)) != s_cells.get((v, u)):
                    return None
                if sym == "quad" and s_cells.get((u, v)) != s_cells.get((U - 1 - u, V - 1 - v)):
                    return None

    try:
        active, filigree, knots = classify_cells(s_cells, b_cells, variegated)
    except AssertionError:
        return None

    if sym in ("mirror", "quad"):
        orbit_reps = []
        covered = set()
        for run in active:
            k = stroke_canon_key(run["axis"], run["cells"])
            if k in covered:
                continue
            orbit_reps.append(run)
            for ex in expand_symmetry(run, sym, U):
                covered.add(stroke_canon_key(ex["axis"], ex["cells"]))
        active_list = orbit_reps
    else:
        active_list = active

    # Pre-place ALL 1-stitch knots in clues (standing invariant: zero len=1 bobbins in tray!)
    clues: list[dict] = []
    non_knots: list[dict] = []
    for run in active_list:
        if run["axis"] == "knot" or run["len"] == 1:
            if sym in ("mirror", "quad"):
                clues.extend(expand_symmetry(run, sym, U))
            else:
                clues.append(run)
        else:
            non_knots.append(run)

    if len(non_knots) < 4:
        return None

    # Optional authentic splits on long runs (len >= 5) to raise segmentation logic depth
    expanded_non_knots: list[dict] = []
    for run in non_knots:
        if split_long and run["len"] >= 6 and run["len"] <= 10:
            half = run["len"] // 2
            lens = [half, run["len"] - half]
            pos = 0
            for L in lens:
                sub_cells = run["cells"][pos:pos + L]
                sub_col = simplify_color("".join(color_at(run["color"], pos + i) for i in range(L)))
                expanded_non_knots.append({"axis": run["axis"], "color": sub_col, "len": L, "cells": sub_cells})
                pos += L
        else:
            expanded_non_knots.append(run)

    # Optionally convert a small number of starting strokes into pre-placed clues (prefer longest runs)
    solution = list(expanded_non_knots)
    if clue_count > 0:
        # Sort indices by length descending to pick clean anchor clues without emptying solution
        by_len = sorted(range(len(solution)), key=lambda i: (-solution[i]["len"], i))
        pick = set(by_len[: min(clue_count, max(0, len(solution) - 4))])
        new_sol = []
        for idx, run in enumerate(solution):
            if idx in pick:
                if sym in ("mirror", "quad"):
                    clues.extend(expand_symmetry(run, sym, U))
                else:
                    clues.append(run)
            else:
                new_sol.append(run)
        solution = new_sol

    if not solution:
        return None

    # Enforce <= 7 canonical bobbin groups
    bkeys = {bobbin_key(r["color"], r["len"]) for r in solution}
    if len(bkeys) > 7:
        # Try promoting singleton bobbin strokes to clues (max 2) if needed to stay <= 7 groups
        counts = Counter(bobbin_key(r["color"], r["len"]) for r in solution)
        singletons = [i for i, r in enumerate(solution) if counts[bobbin_key(r["color"], r["len"])] == 1]
        promoted = 0
        for idx in reversed(singletons):
            if len(bkeys) <= 7 or promoted >= 2 or len(solution) <= 4:
                break
            run = solution.pop(idx)
            if sym in ("mirror", "quad"):
                clues.extend(expand_symmetry(run, sym, U))
            else:
                clues.append(run)
            bkeys = {bobbin_key(r["color"], r["len"]) for r in solution}
            promoted += 1
        if len(bkeys) > 7:
            return None

    has_var = any(len(r["color"]) > 1 for r in clues + solution)
    if variegated and not has_var:
        return None

    # Exact verification
    all_placed = list(clues)
    for sol in solution:
        all_placed.extend(expand_symmetry(sol, sym, U) if sym != "none" else [sol])
    try:
        verify_exact(title, s_cells, b_cells, all_placed, {tuple(b) for b in beads}, filigree, knots, sym="none", n_dim=U)
    except AssertionError:
        return None

    mechanic = "variegated" if (has_var and kind == "classic") else kind
    if has_var and kind in ("beads", "mirror", "quad"):
        mechanic = kind

    return {
        "id": lid,
        "collection": collection,
        "chapter": chapter,
        "mechanic": mechanic,
        "title": title,
        "subtitle": "",
        "lore": lore,
        "U": U,
        "V": V,
        "uv": uv_out,
        "beads": beads,
        "filigree": [[u, v, ax] for (u, v), ax in sorted(filigree.items())],
        "knots": [[u, v] for (u, v) in sorted(knots)],
        "mirror": sym in ("mirror", "quad"),
        "symmetry": sym,
        "has_variegated": has_var,
        "clue_strokes": clues,
        "solution_strokes": solution,
    }


# ---------------------------------------------------------------------------
# Curated heritage titles, palettes, and lore for all 92 new puzzles
# (zero em-dashes, zero banned terms, culturally grounded folk embroidery).
# ---------------------------------------------------------------------------

NEW_PUZZLE_CATALOG = {
    "romania": [
        (33, "Cununa de Argeș", "Heirloom Argeș wedding crown woven in crimson, charcoal, and royal gold threadwork.", "beads", False, {"A": "R", "B": "K", "C": "Y", "D": "G"}, 4),
        (34, "Steaua Bucovinei", "Dense Bucovina eight-point star embroidered in festive scarlet, pine, and gold silk.", "classic", True, {"A": "R", "B": "G", "C": "Y", "D": "K"}, 4),
        (35, "Hora de Maramureș", "Intricate Maramureș holiday blouse panel balancing bold black geometry and warm crimson.", "beads", True, {"A": "K", "B": "R", "C": "Y", "D": "G"}, 4),
        (36, "Marea Ie Domnească", "Grandmaster ceremonial Romanian tunic rosette combining variegated floss and gilded framing.", "classic", True, {"A": "R", "B": "K", "C": "Y", "D": "W"}, 4),
    ],
    "japan": [
        (111, "Kikko Tortoise", "Traditional Japanese hexagonal Kikko lattice symbolizing longevity in deep indigo linen.", "classic", False, {"A": "B", "B": "W", "C": "Y", "D": "K"}, 2),
        (112, "Shippo Rings", "Seven-treasures Shippo embroidery motif interlocking cobalt threads with warm ivory stitches.", "mirror", False, {"A": "B", "B": "W", "C": "R", "D": "Y"}, 2),
        (113, "Yagasuri Arrow", "Feathered Yagasuri kimono pattern stitched with crisp indigo and scarlet diagonals.", "classic", True, {"A": "B", "B": "R", "C": "W", "D": "Y"}, 3),
        (114, "Tsugaru Diamond", "Northern Tsugaru Kogin sash diamond built from rhythmic indigo and charcoal bands.", "beads", False, {"A": "B", "B": "K", "C": "W", "D": "Y"}, 3),
        (115, "Kyoto Ougi Fan", "Courtly folding fan crest from Kyoto accented with vermilion silk and gilt centers.", "classic", True, {"A": "R", "B": "B", "C": "Y", "D": "W"}, 3),
        (116, "Kagome Lattice", "Woven bamboo Kagome basket pattern pairing deep indigo and golden thread crossings.", "beads", False, {"A": "B", "B": "Y", "C": "K", "D": "R"}, 3),
        (117, "Seigaiha Crest", "Stylized cresting waves stitched in layered Prussian blue, teal, and ivory floss.", "classic", True, {"A": "B", "B": "T", "C": "W", "D": "Y"}, 3),
        (118, "Asanoha Star", "Radiant hemp-leaf Asanoha motif framed in indigo, crimson, and burnished gold.", "beads", True, {"A": "B", "B": "R", "C": "Y", "D": "K"}, 4),
        (119, "Tsuru Pavilion", "Auspicious crane courtyard embroidery with dual-color gold beads and variegated borders.", "beads", True, {"A": "B", "B": "W", "C": "R", "D": "Y"}, 4),
        (120, "Grand Wagara Loom", "Master Kyoto silk sampler weaving indigo, crimson, and gold across a dense lattice.", "classic", True, {"A": "B", "B": "R", "C": "Y", "D": "K"}, 4),
    ],
    "norway": [
        (211, "Fana Diamond", "Western Norwegian Fana knit-inspired cross-stitch in fjord blue and ivory wool.", "classic", False, {"A": "B", "B": "W", "C": "R", "D": "K"}, 2),
        (212, "Setesdal Cross", "Classic Setesdal valley border pairing crisp charcoal outlines with crimson stars.", "mirror", False, {"A": "K", "B": "R", "C": "W", "D": "Y"}, 2),
        (213, "Voss Filigree", "Delicate Voss bridal bodice band stitched in scarlet, charcoal, and pine green.", "classic", True, {"A": "R", "B": "K", "C": "G", "D": "Y"}, 3),
        (214, "Valdres Trellis", "Valdres folk apron trellis crossing deep indigo wool with festive crimson thread.", "beads", False, {"A": "B", "B": "R", "C": "Y", "D": "K"}, 3),
        (215, "Telemark Rosette", "Rich Telemark bunad embroidery blooming in madder red, pine green, and golden ochre.", "classic", True, {"A": "R", "B": "G", "C": "Y", "D": "K"}, 3),
        (216, "Hardanger Crown", "Hardangerfjord geometric medallion with gilded bead crossings and crisp ivory framing.", "beads", False, {"A": "R", "B": "W", "C": "B", "D": "Y"}, 3),
        (217, "Nordland Star", "Arctic coastal star motif worked in winter indigo, pine, and bright brass accents.", "classic", True, {"A": "B", "B": "G", "C": "Y", "D": "W"}, 3),
        (218, "Aurland Loom", "Dense mountain valley weave combining variegated crimson-indigo strands and gold beads.", "beads", True, {"A": "R", "B": "B", "C": "Y", "D": "K"}, 4),
        (219, "Selbu Eight-Star", "Iconic Trøndelag Selburose expanded into a deep multi-band masterwork.", "classic", True, {"A": "K", "B": "R", "C": "Y", "D": "W"}, 4),
        (220, "Grand Bunad Tapestry", "Ceremonial Norwegian heirloom sampler uniting crimson, indigo, pine, and gold threads.", "beads", True, {"A": "R", "B": "B", "C": "G", "D": "Y"}, 4),
    ],
    "mexico": [
        (311, "Flor de Puebla", "Festive Puebla blouse floral diamond stitched in crimson, turquoise, and marigold gold.", "classic", False, {"A": "R", "B": "T", "C": "Y", "D": "G"}, 2),
        (312, "Grecas de Mitla", "Stepped Zapotec fretwork from Mitla woven in terracotta red, charcoal, and sunlit gold.", "mirror", False, {"A": "R", "B": "K", "C": "Y", "D": "T"}, 2),
        (313, "Rombo de Chiapas", "Highland Chiapas brocade diamond glowing with crimson, emerald, and warm saffron.", "classic", True, {"A": "R", "B": "G", "C": "Y", "D": "W"}, 3),
        (314, "Tejido de Teotitlán", "Zapotec loom runner crossing vibrant turquoise warps with cochineal crimson wefts.", "beads", False, {"A": "T", "B": "R", "C": "Y", "D": "B"}, 3),
        (315, "Flor de Tenango", "Lively Otomí embroidery motif blending pine green, turquoise, and scarlet variegated silk.", "classic", True, {"A": "G", "B": "T", "C": "R", "D": "Y"}, 3),
        (316, "Estrella de Oaxaca", "Eight-rayed Oaxaca fiesta star with dual-color golden beads and deep wine framing.", "beads", False, {"A": "R", "B": "W", "C": "T", "D": "Y"}, 3),
        (317, "Aves de la Sierra", "Mountain bird crest stitched in indigo, turquoise, and marigold variegated thread.", "classic", True, {"A": "B", "B": "T", "C": "Y", "D": "R"}, 3),
        (318, "Corona Mazahua", "Elaborate Mazahua wool sash crown uniting crimson, turquoise, and gilded bead crossings.", "beads", True, {"A": "R", "B": "T", "C": "Y", "D": "G"}, 4),
        (319, "Sol de Tehuana", "Radiant Isthmus of Tehuantepec sun medallion in deep wine, scarlet, and marigold.", "classic", True, {"A": "W", "B": "R", "C": "Y", "D": "G"}, 4),
        (320, "Gran Telar Mexicano", "Grandmaster highland textile uniting vibrant cochineal, turquoise, emerald, and gold.", "beads", True, {"A": "R", "B": "T", "C": "G", "D": "Y"}, 4),
    ],
    "morocco": [
        (411, "Atlas Chevron", "High Atlas Amazigh woven chevron in saffron gold, crimson, and deep charcoal.", "classic", False, {"A": "R", "B": "Y", "C": "K", "D": "T"}, 2),
        (412, "Chefchaouen Star", "Rif Mountain star stitched in serene cobalt blue, turquoise, and bright ivory.", "mirror", False, {"A": "B", "B": "T", "C": "W", "D": "Y"}, 2),
        (413, "Tarz de Fès", "Reversible Fez counted-thread embroidery worked in rich indigo and emerald silk.", "classic", True, {"A": "B", "B": "G", "C": "Y", "D": "R"}, 3),
        (414, "Rabat Trellis", "Coastal Rabat lattice crossing turquoise tilework with crimson and gold stitches.", "beads", False, {"A": "T", "B": "R", "C": "Y", "D": "B"}, 3),
        (415, "Tétouan Compass", "Andalusian-Moroccan silk compass rose in crimson, cobalt, and burnished gold.", "classic", True, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 3),
        (416, "Bab Mansour Arch", "Imperial gate geometric lattice studded with gold beads in emerald and cobalt.", "beads", False, {"A": "G", "B": "B", "C": "Y", "D": "R"}, 3),
        (417, "Koutoubia Lattice", "Marrakesh courtyard braid pairing deep saffron, terracotta crimson, and indigo.", "classic", True, {"A": "R", "B": "Y", "C": "B", "D": "K"}, 3),
        (418, "Zellij Octagram", "Complex eight-fold zellij tile medallion with gilded bead crossings and variegated bands.", "beads", True, {"A": "B", "B": "T", "C": "Y", "D": "R"}, 4),
        (419, "Medina Rose", "Intricate Fez palace rosette layering emerald, cobalt, crimson, and saffron threads.", "classic", True, {"A": "G", "B": "B", "C": "R", "D": "Y"}, 4),
        (420, "Grand Zellij Courtyard", "Master Moroccan mosaic tapestry uniting turquoise, cobalt, crimson, and gold silk.", "beads", True, {"A": "T", "B": "B", "C": "R", "D": "Y"}, 4),
    ],
    "ukraine": [
        (611, "Podillia Diamond", "Traditional Podillia vyshyvanka diamond stitched in bold black and madder red.", "classic", False, {"A": "K", "B": "R", "C": "Y", "D": "G"}, 2),
        (612, "Kalyna Cluster", "Viburnum berry motif worked in festive scarlet, pine green, and dark charcoal.", "mirror", False, {"A": "R", "B": "G", "C": "K", "D": "Y"}, 2),
        (613, "Poltava Vine", "Graceful Poltava linen runner blending deep indigo, ivory, and warm crimson threads.", "classic", True, {"A": "B", "B": "R", "C": "Y", "D": "K"}, 3),
        (614, "Rushnyk Border", "Ceremonial rushnyk towel trellis crossing crimson and charcoal threads at gold beads.", "beads", False, {"A": "R", "B": "K", "C": "Y", "D": "G"}, 3),
        (615, "Berehynia Crest", "Protective folk guardian motif embroidered in scarlet, ochre gold, and pine.", "classic", True, {"A": "R", "B": "Y", "C": "G", "D": "K"}, 3),
        (616, "Hutsul Diamond", "Carpathian Hutsul wool diamond accented with amber, crimson, and indigo crossings.", "beads", False, {"A": "R", "B": "B", "C": "Y", "D": "K"}, 3),
        (617, "Kyiv Rosette", "Steppe floral rosette woven in rich ruby, charcoal, and warm wheat gold.", "classic", True, {"A": "R", "B": "K", "C": "Y", "D": "W"}, 3),
        (618, "Carpathian Crown", "Mountain festive sleeve crown pairing variegated red-black strands with gold beads.", "beads", True, {"A": "R", "B": "K", "C": "Y", "D": "G"}, 4),
        (619, "Lviv Tapestry", "Dense Galician cross-stitch heirloom in wine crimson, indigo, pine, and gold.", "classic", True, {"A": "W", "B": "B", "C": "Y", "D": "G"}, 4),
        (620, "Grand Vyshyvanka Star", "Master Ukrainian ceremonial star uniting scarlet, charcoal, emerald, and gilded silk.", "beads", True, {"A": "R", "B": "K", "C": "G", "D": "Y"}, 4),
    ],
    "peru": [
        (711, "Chakana Cross", "Stepped Andean Chakana cross woven in highland crimson, indigo, and sunlit gold.", "classic", False, {"A": "R", "B": "B", "C": "Y", "D": "T"}, 2),
        (712, "Q'ocha Lake", "Sacred highland lake diamond stitched in Lake Titicaca turquoise, indigo, and gold.", "mirror", False, {"A": "T", "B": "B", "C": "Y", "D": "R"}, 2),
        (713, "Pisac Terrace", "Stepped Sacred Valley agricultural terraces in terracotta red, pine, and ochre.", "classic", True, {"A": "R", "B": "G", "C": "Y", "D": "W"}, 3),
        (714, "Taquile Sash", "Island of Taquile ceremonial belt crossing crimson wool with vibrant turquoise warps.", "beads", False, {"A": "R", "B": "T", "C": "Y", "D": "B"}, 3),
        (715, "Inti Sunray", "Radiant Andean sun emblem embroidered in deep wine, gold, and bright scarlet.", "classic", True, {"A": "W", "B": "R", "C": "Y", "D": "T"}, 3),
        (716, "Ollanta Diamond", "Ollantaytambo woven textile diamond studded with dual-color golden bead crossings.", "beads", False, {"A": "B", "B": "R", "C": "Y", "D": "G"}, 3),
        (717, "Kentu Crest", "Highland hummingbird wing motif stitched in emerald, turquoise, and scarlet alpaca.", "classic", True, {"A": "G", "B": "T", "C": "R", "D": "Y"}, 3),
        (718, "Cusco Mantle", "Ceremonial Cusco lliclla mantle pairing variegated crimson-gold strands with beads.", "beads", True, {"A": "R", "B": "B", "C": "Y", "D": "T"}, 4),
        (719, "Condor Wing Loom", "Sweeping Andean condor geometry in charcoal, ruby, turquoise, and mountain gold.", "classic", True, {"A": "K", "B": "R", "C": "T", "D": "Y"}, 4),
        (720, "Grand Pachamama Loom", "Master Peruvian heirloom weaving cochineal red, indigo, emerald, and gold alpaca.", "beads", True, {"A": "R", "B": "B", "C": "G", "D": "Y"}, 4),
    ],
    "greece": [
        (811, "Aegean Meander", "Crisp Cycladic fretwork stitched in deep Aegean blue, turquoise, and ivory linen.", "classic", False, {"A": "B", "B": "T", "C": "W", "D": "Y"}, 2),
        (812, "Naxos Amphora", "Island woven diamond inspired by Cycladic pottery in cobalt blue and terracotta red.", "mirror", False, {"A": "B", "B": "R", "C": "Y", "D": "W"}, 2),
        (813, "Skyros Carnation", "Folk Skyros embroidery blooming in madder crimson, pine green, and Aegean blue.", "classic", True, {"A": "R", "B": "B", "C": "G", "D": "Y"}, 3),
        (814, "Rhodes Compass", "Dodecanese island silk lattice crossing ruby crimson and cobalt at golden beads.", "beads", False, {"A": "R", "B": "B", "C": "Y", "D": "T"}, 3),
        (815, "Cretan Star", "Heritage Cretan skirt border woven in rich crimson, ochre gold, and indigo silk.", "classic", True, {"A": "R", "B": "Y", "C": "B", "D": "K"}, 3),
        (816, "Lesvos Lattice", "North Aegean bridal pillow trellis pairing turquoise and crimson threads with beads.", "beads", False, {"A": "T", "B": "R", "C": "Y", "D": "B"}, 3),
        (817, "Epirus Peacock", "Mountain Epirus embroidery worked in deep indigo, emerald, and gilded scarlet.", "classic", True, {"A": "B", "B": "G", "C": "R", "D": "Y"}, 3),
        (818, "Lefkada Crown", "Ionian island medallion combining variegated cobalt-gold threads and bead crossings.", "beads", True, {"A": "B", "B": "R", "C": "Y", "D": "T"}, 4),
        (819, "Ionian Rosette", "Refined island heirloom star in wine crimson, Aegean blue, turquoise, and gold.", "classic", True, {"A": "W", "B": "B", "C": "T", "D": "Y"}, 4),
        (820, "Grand Aegean Tapestry", "Master Greek embroidery sampler uniting cobalt, turquoise, crimson, and gold silk.", "beads", True, {"A": "B", "B": "T", "C": "R", "D": "Y"}, 4),
    ],
    "india": [
        (911, "Chope Diamond", "Auspicious Punjabi wedding Chope motif stitched in warm saffron gold and ruby red.", "classic", False, {"A": "R", "B": "Y", "C": "G", "D": "W"}, 2),
        (912, "Kutch Shisha", "Desert Kutch geometric diamond glowing with turquoise, crimson, and golden accents.", "mirror", False, {"A": "T", "B": "R", "C": "Y", "D": "B"}, 2),
        (913, "Kasuti Gopuram", "Karnataka counted-thread temple spire in deep indigo, scarlet, and marigold silk.", "classic", True, {"A": "B", "B": "R", "C": "Y", "D": "G"}, 3),
        (914, "Bagh Garden", "Lush Punjabi Bagh embroidery crossing vibrant crimson and emerald silk at gold beads.", "beads", False, {"A": "R", "B": "G", "C": "Y", "D": "W"}, 3),
        (915, "Thar Medallion", "Rajasthani desert medallion stitched in mulberry wine, turquoise, and sunlit gold.", "classic", True, {"A": "W", "B": "T", "C": "Y", "D": "R"}, 3),
        (916, "Saurashtra Trellis", "Gujarat Suf lattice crossing cobalt indigo and crimson threads with gilded beads.", "beads", False, {"A": "B", "B": "R", "C": "Y", "D": "T"}, 3),
        (917, "Darbar Lattice", "Courtly silk brocade pattern worked in emerald, scarlet, and warm saffron.", "classic", True, {"A": "G", "B": "R", "C": "Y", "D": "B"}, 3),
        (918, "Shisha Mandala", "Radiant Kutch mirrorwork rosette uniting variegated crimson-gold floss and beads.", "beads", True, {"A": "R", "B": "T", "C": "Y", "D": "W"}, 4),
        (919, "Jaipur Royal Star", "Intricate palace embroidery star layering ruby, indigo, emerald, and saffron silk.", "classic", True, {"A": "R", "B": "B", "C": "G", "D": "Y"}, 4),
        (920, "Grand Royal Bagh", "Master Phulkari heirloom weaving scarlet, turquoise, emerald, and gold floss.", "beads", True, {"A": "R", "B": "T", "C": "G", "D": "Y"}, 4),
    ],
    "master": [
        (517, "Loom of Four Winds", "Zero-clue cross-lattice demanding exact split logic across four braided folk dyes.", "beads", False, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 4),
        (518, "Double-Dyed Labyrinth", "Variegated silk labyrinth where every diagonal reverses tone cleanly across intersections.", "classic", True, {"A": "R", "B": "K", "C": "Y", "D": "T"}, 4),
        (519, "Beaded Astrolabe", "Celestial gold-bead lattice weaving cobalt, ruby, and emerald strands with zero clues.", "beads", True, {"A": "B", "B": "R", "C": "G", "D": "Y"}, 4),
        (520, "Master's Counterpoint", "Asymmetric split-bobbin study where two interwoven palettes lock without a single clue.", "beads", False, {"A": "W", "B": "T", "C": "Y", "D": "R"}, 4),
        (521, "Imperial Silk Matrix", "Dense royal loom grid testing color propagation across variegated crimson and indigo.", "classic", True, {"A": "R", "B": "B", "C": "Y", "D": "K"}, 4),
        (522, "Cathedral of Stitches", "Tall ceremonial rose window combining dual-color beads and hand-dyed silk gradients.", "beads", True, {"A": "R", "B": "G", "C": "Y", "D": "B"}, 4),
        (523, "Variegated Horizon", "Grand multi-tone tapestry demanding full directional deduction across long diagonals.", "classic", True, {"A": "T", "B": "R", "C": "Y", "D": "W"}, 4),
        (524, "Sovereign Grand Tapestry", "Pinnacle heirloom masterwork uniting beaded crossings, split diagonals, and variegated silk.", "beads", True, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 4),
    ],
}


def generate_candidate_for_entry(
    entry: tuple,
    collection: str,
    used_sigs: set[str],
    seed_idx: int,
) -> dict:
    lid, title, lore, kind, variegated, pal, target_diff = entry
    chapter = COLLECTION_CHAPTERS[collection][-1]

    best_lv = None
    best_gap = 999.0

    # Try structured folk-embroidery templates + carve variations deterministically until we hit
    # a globally unique silhouette at (or closest above) target_diff.
    if kind == "beads":
        bead_templates = [
            # (U, V, u_bars, v_bars, accents, cuts)
            (7, 7, [0, 2, 4, 6], [0, 2, 4, 6], [(3, 3), (1, 3), (5, 3), (3, 1), (3, 5)], set()),
            (8, 8, [0, 2, 5, 7], [0, 2, 5, 7], [(3, 3), (3, 4), (4, 3), (4, 4)], set()),
            (7, 8, [0, 2, 4, 6], [1, 3, 5, 7], [(1, 2), (3, 4), (5, 6)], set()),
            (8, 7, [1, 3, 5, 7], [0, 2, 4, 6], [(2, 1), (4, 3), (6, 5)], set()),
            (9, 9, [0, 2, 4, 6, 8], [0, 2, 4, 6, 8], [(1, 4), (4, 1), (7, 4), (4, 7)], {(0, 0), (0, 8), (8, 0), (8, 8)}),
            (8, 8, [0, 1, 3, 5, 7], [0, 2, 4, 6, 7], [(4, 3), (3, 4)], {(0, 7), (7, 0)}),
            (7, 9, [0, 2, 4, 6], [0, 2, 4, 6, 8], [(3, 3), (3, 5)], {(0, 0), (6, 8)}),
            (9, 7, [0, 2, 4, 6, 8], [0, 2, 4, 6], [(3, 3), (5, 3)], {(0, 6), (8, 0)}),
            (9, 9, [1, 3, 5, 7], [0, 2, 4, 6, 8], [(0, 4), (8, 4), (4, 4)], {(1, 0), (7, 8)}),
            (8, 9, [0, 2, 5, 7], [0, 2, 4, 6, 8], [(3, 4), (4, 4)], {(0, 8), (7, 0)}),
            (9, 8, [0, 2, 4, 6, 8], [0, 2, 5, 7], [(4, 3), (4, 4)], {(0, 0), (8, 7)}),
            (10, 10, [0, 2, 4, 7, 9], [0, 2, 5, 7, 9], [(4, 5), (5, 4)], {(0, 0), (0, 9), (9, 0), (9, 9), (4, 4), (5, 5)}),
        ]
        # Rotate template starting index by seed_idx; bias larger grids first for target_diff == 4
        if target_diff >= 4:
            ordered_tpls = sorted(enumerate(bead_templates), key=lambda x: -(x[1][0] * x[1][1]))
        elif target_diff <= 2:
            ordered_tpls = sorted(enumerate(bead_templates), key=lambda x: (x[1][0] * x[1][1]))
        else:
            ordered_tpls = list(enumerate(bead_templates))
        n_tpl = len(ordered_tpls)
        evals = 0
        for t_off in range(n_tpl):
            if evals >= 28 and best_lv is not None:
                break
            _, (U, V, u_bars, v_bars, accents, base_cuts) = ordered_tpls[(seed_idx + t_off) % n_tpl]
            for carve_mode in range(16):
                if evals >= 28 and best_lv is not None:
                    break
                # Add deterministic authentic cuts/accents
                extra_cuts = set(base_cuts)
                if carve_mode == 1:
                    extra_cuts |= {(0, 0), (U - 1, V - 1)}
                elif carve_mode == 2:
                    extra_cuts |= {(0, V - 1), (U - 1, 0)}
                elif carve_mode == 3:
                    extra_cuts |= {(0, 0), (0, V - 1), (U - 1, 0), (U - 1, V - 1)}
                elif carve_mode == 4:
                    extra_cuts |= {(0, V // 2), (U - 1, V // 2)}
                elif carve_mode == 5:
                    extra_cuts |= {(U // 2, 0), (U // 2, V - 1)}
                elif carve_mode == 6:
                    extra_cuts |= {(0, 1), (U - 1, V - 2)}
                elif carve_mode == 7:
                    extra_cuts |= {(1, 0), (U - 2, V - 1)}
                elif carve_mode == 8:
                    extra_cuts |= {(U // 2, V // 2)}
                elif carve_mode == 9:
                    extra_cuts |= {(0, 0), (0, 1), (U - 1, V - 1), (U - 1, V - 2)}
                elif carve_mode == 10:
                    extra_cuts |= {(0, V - 1), (1, V - 1), (U - 1, 0), (U - 2, 0)}
                elif carve_mode == 11:
                    extra_cuts |= {(2, 0), (U - 3, V - 1)}
                elif carve_mode == 12:
                    extra_cuts |= {(0, 2), (U - 1, V - 3)}
                elif carve_mode == 13:
                    extra_cuts |= {(1, 1), (U - 2, V - 2)}
                elif carve_mode == 14:
                    extra_cuts |= {(1, V - 2), (U - 2, 1)}
                elif carve_mode == 15:
                    extra_cuts |= {(0, 0), (U - 1, 0), (U // 2, V - 1)}

                s_raw, b_raw = motif_lattice_weave(U, V, u_bars, v_bars, accents, extra_cuts)
                s_uv = apply_palette(s_raw, pal)
                b_uv = apply_palette(b_raw, pal)
                sig = silhouette_sig(s_uv)
                if sig in used_sigs:
                    continue

                for split_long in (False, True) if target_diff >= 4 else (False,):
                    for clue_cnt in ([0, 1] if target_diff >= 3 else [1, 2]):
                        lv = try_compile_level(
                            lid=lid,
                            collection=collection,
                            chapter=chapter,
                            title=title,
                            lore=lore,
                            kind="beads",
                            variegated=variegated,
                            slash_uv=s_uv,
                            bslash_uv=b_uv,
                            split_long=split_long,
                            clue_count=clue_cnt,
                        )
                        if lv is None:
                            continue
                        evals += 1
                        tier, score = compute_level_difficulty(lv)
                        if tier == target_diff:
                            lv["difficulty"] = tier
                            used_sigs.add(sig)
                            return lv
                        gap = abs(tier - target_diff) * 10.0 + (0.0 if tier >= target_diff else 5.0)
                        if gap < best_gap:
                            best_gap = gap
                            best_lv = (lv, tier, sig)
                        if evals >= 28:
                            break
    else:
        # Classic / Mirror / Quad / Variegated medallions
        if kind == "mirror":
            variants = [3, 4, 5, 9, 10, 11, 14, 15]
            carve_modes = [0, 1, 4, 5, 8, 12, 13, 15]
        elif kind == "quad":
            variants = [3, 4, 9, 11, 14, 15]
            carve_modes = [0, 1, 4, 5, 8, 12, 13, 15]
        else:
            if target_diff >= 4:
                variants = [9, 14, 4, 11, 12, 13, 5, 7, 3, 6, 8, 10, 1, 2, 0, 15]
            elif target_diff <= 2:
                variants = [0, 15, 1, 2, 3, 6, 8, 10, 7, 5, 12, 13, 11, 4, 14, 9]
            else:
                variants = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
            carve_modes = list(range(16))

        nv = len(variants)
        evals = 0
        for v_off in range(nv):
            if evals >= 28 and best_lv is not None:
                break
            var_id = variants[(seed_idx + v_off) % nv]
            base_tpl = motif_stepped_medallion(var_id)
            for cm_off in range(len(carve_modes)):
                if evals >= 28 and best_lv is not None:
                    break
                cm = carve_modes[(seed_idx * 3 + cm_off) % len(carve_modes)]
                carved = carve_silhouette(base_tpl, cm, "C")
                uv = apply_palette(carved, pal)
                sig = silhouette_sig(uv)
                if sig in used_sigs:
                    continue
                split_opts = (True, False) if target_diff >= 4 else (False, True)
                clue_opts = (0, 1) if target_diff >= 3 else (1, 2, 0)
                for split_long in split_opts:
                    for clue_cnt in clue_opts:
                        lv = try_compile_level(
                            lid=lid,
                            collection=collection,
                            chapter=chapter,
                            title=title,
                            lore=lore,
                            kind=kind,
                            variegated=variegated,
                            uv=uv,
                            split_long=split_long,
                            clue_count=clue_cnt,
                        )
                        if lv is None:
                            continue
                        evals += 1
                        tier, score = compute_level_difficulty(lv)
                        if tier == target_diff:
                            lv["difficulty"] = tier
                            used_sigs.add(sig)
                            return lv
                        gap = abs(tier - target_diff) * 10.0 + (0.0 if tier >= target_diff else 5.0)
                        if gap < best_gap:
                            best_gap = gap
                            best_lv = (lv, tier, sig)
                        if evals >= 28:
                            break

    assert best_lv is not None, f"Failed to generate unique valid pattern for #{lid} {title}"
    lv, tier, sig = best_lv
    lv["difficulty"] = tier
    used_sigs.add(sig)
    return lv


def assign_chapters_and_sort(data: dict) -> None:
    """Rate every level with the solver and sort every collection strictly monotonically by
    (difficulty_tier, solver_score, cell_count, id), pinning Tutorial #1 at Romania #01 and
    keeping level #304 in Mexico's Mazahua chapter."""
    by_col: dict[str, list[dict]] = {}
    for lv in data["levels"]:
        by_col.setdefault(lv["collection"], []).append(lv)

    sorted_all: list[dict] = []
    for col in data["collections"]:
        cid = col["id"]
        cl = by_col[cid]
        scored = []
        for lv in cl:
            tier, score = compute_level_difficulty(lv)
            lv["difficulty"] = tier
            cell_cnt = sum(1 for row in lv["uv"] for ch in row if ch != ".")
            # Pin Romania Tutorial #1 strictly at position 0 (it is already tier 1)
            pin = 0 if (cid == "romania" and lv["id"] == 1) else 1
            scored.append(((pin, tier, score, cell_cnt, lv["id"]), score, lv))

        scored.sort(key=lambda x: x[0])
        ordered = [item[2] for item in scored]

        # Reassign chapters sequentially across the sorted ramp so Gallery visual order == Play order!
        chapters = COLLECTION_CHAPTERS[cid]
        n = len(ordered)
        k = len(chapters)
        for idx, lv in enumerate(ordered):
            ch_idx = min(k - 1, (idx * k) // n)
            lv["chapter"] = chapters[ch_idx]
            lv["num"] = idx + 1

        # Guarantee level 304 ("Estrella Mazahua") sits in Mexico's Mazahua chapter (chapter index 1)
        if cid == "mexico":
            for lv in ordered:
                if lv["id"] == 304:
                    assert "Mazahua" in lv["chapter"], f"Level 304 landed in {lv['chapter']}!"

        # Assert zero difficulty tier drops across the entire collection!
        for a, b in zip(ordered, ordered[1:]):
            assert b["difficulty"] >= a["difficulty"], (
                f"{cid}: difficulty drop #{a['num']}(id={a['id']},d={a['difficulty']}) -> "
                f"#{b['num']}(id={b['id']},d={b['difficulty']})"
            )

        sorted_all.extend(ordered)

    data["levels"] = sorted_all


def main() -> None:
    data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))
    # Strip any previous run's new IDs for idempotency while preserving all 128 original levels
    base_levels = [lv for lv in data["levels"] if lv["id"] not in NEW_IDS_SET]
    assert len(base_levels) == 128, f"Expected 128 base levels, found {len(base_levels)}"

    used_sigs = {silhouette_sig(lv["uv"]) for lv in base_levels}
    assert len(used_sigs) == 128, "Base 128 levels had duplicate silhouettes!"

    new_levels: list[dict] = []
    seed_idx = 0
    for cid, entries in NEW_PUZZLE_CATALOG.items():
        for entry in entries:
            lv = generate_candidate_for_entry(entry, cid, used_sigs, seed_idx)
            new_levels.append(lv)
            seed_idx += 1

    assert len(new_levels) == 92, f"Expected 92 new levels, generated {len(new_levels)}"
    data["levels"] = base_levels + new_levels

    assign_chapters_and_sort(data)

    # Final global uniqueness & constraint audit
    all_sigs = [silhouette_sig(lv["uv"]) for lv in data["levels"]]
    assert len(all_sigs) == 220 and len(set(all_sigs)) == 220, "Global silhouette uniqueness failed!"
    for lv in data["levels"]:
        non_knot_sols = [st for st in lv["solution_strokes"] if st["axis"] != "knot"]
        if lv["id"] in NEW_IDS_SET:
            for st in lv["solution_strokes"]:
                assert st["len"] >= 2 and st["axis"] != "knot", f"New level {lv['id']} has len=1/knot solution stroke!"
        else:
            for st in non_knot_sols:
                assert st["len"] >= 2, f"Base level {lv['id']} has len=1 non-knot solution stroke!"
        bkeys = {bobbin_key(st["color"], st["len"]) for st in non_knot_sols}
        assert len(bkeys) <= 7, f"Level {lv['id']} exceeds 7 bobbin groups ({len(bkeys)})"

    LEVELS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Summary printout
    print(f"SUCCESS: Expanded & sorted to {len(data['levels'])} globally unique puzzles!")
    by_col: dict[str, list[dict]] = {}
    for lv in data["levels"]:
        by_col.setdefault(lv["collection"], []).append(lv)
    total_diffs = Counter()
    for col in data["collections"]:
        cid = col["id"]
        cl = by_col[cid]
        diffs = Counter(lv["difficulty"] for lv in cl)
        total_diffs.update(diffs)
        drops = sum(1 for a, b in zip(cl, cl[1:]) if b["difficulty"] < a["difficulty"])
        print(f"  {cid:10s}: {len(cl):2d} lvls | diff={dict(sorted(diffs.items()))} | drops={drops}")
    print(f"  OVERALL   : 220 lvls | diff={dict(sorted(total_diffs.items()))}")


if __name__ == "__main__":
    main()
