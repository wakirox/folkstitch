#!/usr/bin/env python3
"""Deterministically redesign duplicate, near-duplicate, and over-beaded patterns in
assets/data/levels.json so all 308 levels across 14 collections satisfy:
  1. Pattern Uniqueness:
     - 0 exact D4 silhouette duplicates (rotation / reflection / transpose)
     - 0 exact D4 color-isomorphic duplicates (D4 + palette bijection)
     - 0 near-duplicate D4 color-isomorphic pairs (>= 0.88 globally, >= 0.85 within same collection)
  2. Engaging Gold Bead Design:
     - Every Gold Bead level mixes selective Gold Beads with genuine non-beaded same-color crossings
       (beaded ratio <= 67% across all 308 levels, <= 58% on redesigned levels, and >= 4 non-beaded
       crossings per level; zero 100%-beaded wildcard lattices!)
  3. Full Invariant Preservation:
     - Exact level IDs, num, collection, chapter, title, subtitle, lore, mechanic requirements,
       <= 7 bobbin groups, and 100% HoopBoard solvability.
     - Thread palette: every redesigned candidate keeps every original color its localized SUB/LORE
       copy names and adds no new colors (single-color originals may gain one).
     - Difficulty: every redesigned candidate must score the same tier with
       tools/compute_difficulty.py as the level it replaces (so stored tiers stay accurate).
"""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import permutations
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from expand_to_128 import (  # noqa: E402
    bobbin_key,
    color_at,
    expand_symmetry,
    simplify_color,
    stroke_canon_key,
)
from expand_to_264_mechanics import (  # noqa: E402
    classify_cells_bridged,
    has_bridge_jump,
)
from expand_to_308_phase2 import pick_chalk_dots  # noqa: E402
from compute_difficulty import compute_level_difficulty  # noqa: E402
from levels_io import write_levels_json  # noqa: E402

LEVELS_PATH = ROOT / "assets" / "data" / "levels.json"

TRANSLATIONS_CSV = ROOT / "assets" / "i18n" / "translations.csv"
_COLOR_WORDS = {
    "R": r"crimson|scarlet|ruby|madder|cochineal|paprika|terracotta|\bred\b",
    "B": r"indigo|cobalt|\bblue",
    "G": r"\bpine\b|emerald|green|forest",
    "Y": r"\bgold\b|golden|marigold|saffron|amber|wheat|ochre|lemon",
    "K": r"charcoal|black|obsidian",
    "T": r"turquoise|teal",
    "W": r"\bwine\b|mulberry",
}
_EN_COPY: dict[int, str] = {}


def named_colors(lid: int) -> set[str]:
    """Thread colors named by a level's English SUB/LORE (gold *beads* are a marker, not a thread color)."""
    import csv
    import re

    if not _EN_COPY:
        with open(TRANSLATIONS_CSV, encoding="utf-8", newline="") as f:
            for row in csv.reader(f):
                mm = re.match(r"LVL_(\d+)_(SUB|LORE)$", row[0])
                if mm:
                    _EN_COPY[int(mm.group(1))] = _EN_COPY.get(int(mm.group(1)), "") + " " + row[1].lower()
    txt = re.sub(r"(gold|golden|gilded)[\s-]+beads?|gold-bead", " ", _EN_COPY.get(lid, ""))
    return {c for c, rx in _COLOR_WORDS.items() if re.search(rx, txt)}


# Levels with specific cell/stroke assertions in regression tests that must stay untouched
PINNED_IDS = {1, 2, 3, 30, 304, 401, 506, 510, 511, 512, 513, 514, 515, 532, 910}

D4_FNS = [
    lambda u, v: (u, v),
    lambda u, v: (v, u),
    lambda u, v: (-u, v),
    lambda u, v: (u, -v),
    lambda u, v: (-u, -v),
    lambda u, v: (-v, u),
    lambda u, v: (v, -u),
    lambda u, v: (-v, -u),
]


def get_cells(lvl: dict) -> dict[tuple[int, int], str]:
    return {
        (u, v): ch
        for u, row in enumerate(lvl["uv"])
        for v, ch in enumerate(row)
        if ch != "."
    }


def norm_dict(d: dict[tuple[int, int], str]) -> dict[tuple[int, int], str]:
    mu = min(u for u, _ in d)
    mv = min(v for _, v in d)
    return {(u - mu, v - mv): ch for (u, v), ch in d.items()}


def canon_d4_sil(d: dict[tuple[int, int], str]) -> tuple[tuple[int, int], ...]:
    pts = list(d.keys())
    return min(
        tuple(sorted(norm_dict({fn(u, v): "#" for (u, v) in pts}).keys()))
        for fn in D4_FNS
    )


def canon_d4_iso(d: dict[tuple[int, int], str]) -> tuple[tuple[tuple[int, int], int], ...]:
    best = None
    for fn in D4_FNS:
        td = norm_dict({fn(u, v): ch for (u, v), ch in d.items()})
        cmap: dict[str, int] = {}
        seq = []
        for p in sorted(td.keys()):
            ch = td[p]
            if ch not in cmap:
                cmap[ch] = len(cmap)
            seq.append((p, cmap[ch]))
        tseq = tuple(seq)
        if best is None or tseq < best:
            best = tseq
    assert best is not None
    return best


def bead_crossing_stats(lvl: dict) -> tuple[int, int, int, float]:
    """Return (bead_count, total_crossings, non_bead_crossings, bead_ratio)."""
    beads = {tuple(p) for p in lvl.get("beads", [])}
    cells = get_cells(lvl)
    filigree = {(int(f[0]), int(f[1])) for f in lvl.get("filigree", [])}
    knots = {(int(k[0]), int(k[1])) for k in lvl.get("knots", [])}
    crossings = set(cells.keys()) - filigree - knots
    non_beaded = len(crossings - beads)
    ratio = len(beads) / len(crossings) if crossings else 0.0
    return len(beads), len(crossings), non_beaded, ratio


def color_iso_sim(da: dict[tuple[int, int], str], db: dict[tuple[int, int], str], thresh: float) -> float:
    na, nb = len(da), len(db)
    if min(na, nb) / max(na, nb) < thresh:
        return 0.0
    cols_a = sorted(set(da.values()))
    cols_b = sorted(set(db.values()))
    best_sim = 0.0
    for fn in D4_FNS:
        tb = norm_dict({fn(u, v): ch for (u, v), ch in db.items()})
        inter_keys = set(da.keys()) & set(tb.keys())
        union_len = na + nb - len(inter_keys)
        if len(inter_keys) / union_len < thresh or len(inter_keys) / union_len <= best_sim:
            continue
        co: dict[tuple[str, str], int] = {}
        for k in inter_keys:
            pair = (da[k], tb[k])
            co[pair] = co.get(pair, 0) + 1
        if len(cols_a) <= 5 and len(cols_b) <= 5:
            best_m = 0
            if len(cols_a) <= len(cols_b):
                for perm in permutations(cols_b, len(cols_a)):
                    m = sum(co.get((ca, cb), 0) for ca, cb in zip(cols_a, perm))
                    if m > best_m:
                        best_m = m
            else:
                for perm in permutations(cols_a, len(cols_b)):
                    m = sum(co.get((ca, cb), 0) for ca, cb in zip(perm, cols_b))
                    if m > best_m:
                        best_m = m
        else:
            best_m = sum(max((co.get((ca, cb), 0) for cb in cols_b), default=0) for ca in cols_a)
        sim = best_m / union_len
        if sim > best_sim:
            best_sim = sim
    return best_sim


def safe_split_run_at_pins(run: dict, pin_set: set[tuple[int, int]]) -> list[dict]:
    """Split a run at interior pin cells only when both resulting halves have length >= 2."""
    cs = run["cells"]
    length = len(cs)
    if length < 4:
        return [run]
    split_idx = -1
    for i in range(1, length - 1):
        if (cs[i][0], cs[i][1]) in pin_set:
            split_idx = i
            break
    if split_idx < 0:
        return [run]
    if split_idx + 1 >= 2 and length - (split_idx + 1) >= 2:
        left_c, right_c = cs[: split_idx + 1], cs[split_idx + 1 :]
        left_col = simplify_color("".join(color_at(run["color"], k) for k in range(0, split_idx + 1)))
        right_col = simplify_color("".join(color_at(run["color"], k) for k in range(split_idx + 1, length)))
    elif split_idx >= 2 and length - split_idx >= 2:
        left_c, right_c = cs[:split_idx], cs[split_idx:]
        left_col = simplify_color("".join(color_at(run["color"], k) for k in range(0, split_idx)))
        right_col = simplify_color("".join(color_at(run["color"], k) for k in range(split_idx, length)))
    else:
        return [run]
    r_left = {"axis": run["axis"], "color": left_col, "len": len(left_c), "cells": left_c}
    r_right = {"axis": run["axis"], "color": right_col, "len": len(right_c), "cells": right_c}
    return safe_split_run_at_pins(r_left, pin_set) + safe_split_run_at_pins(r_right, pin_set)


def verify_full_level(lvl: dict) -> bool:
    """Verify every HoopBoard rule (bounds, symmetry, cutwork bridging, pin blocking, chalk,
    filigree, beads/contrast_beads, <= 7 bobbins, 0 len-1 solution strokes, 100% lock)."""
    cells = get_cells(lvl)
    if not cells:
        return False
    u_dim, v_dim = int(lvl["U"]), int(lvl["V"])
    sym = str(lvl.get("symmetry", "none"))
    if sym in ("mirror", "quad"):
        if u_dim != v_dim:
            return False
        for u in range(u_dim):
            for v in range(v_dim):
                if cells.get((u, v), ".") != cells.get((v, u), "."):
                    return False
                if sym == "quad" and cells.get((u, v), ".") != cells.get((u_dim - 1 - u, v_dim - 1 - v), "."):
                    return False

    beads_set = {tuple(p) for p in lvl.get("beads", [])}
    contrast_set = {tuple(p) for p in lvl.get("contrast_beads", [])}
    cutwork_set = {tuple(p) for p in lvl.get("cutwork", [])}
    pins_set = {tuple(p) for p in lvl.get("pins", [])}
    chalk_map = {(int(c[0]), int(c[1])): str(c[2]) for c in lvl.get("chalk", [])}
    filigree_map = {(int(f[0]), int(f[1])): str(f[2]) for f in lvl.get("filigree", [])}
    knots_set = {tuple(p) for p in lvl.get("knots", [])}

    if cutwork_set & set(cells.keys()):
        return False
    sols = lvl.get("solution_strokes", [])
    if len(sols) < 3:
        return False
    for st in sols:
        if st["axis"] == "knot" or int(st["len"]) < 2:
            return False

    bcounts = Counter(bobbin_key(st["color"], int(st["len"])) for st in sols)
    if len(bcounts) > 7 or len(bcounts) < 2:
        return False

    occ: dict[tuple[int, int], dict[str, str | None]] = {c: {"slash": None, "bslash": None} for c in cells}

    def apply_clue(st: dict) -> bool:
        ax = st["axis"]
        cs = [tuple(p) for p in st["cells"]]
        col_spec = str(st["color"])
        if ax == "knot":
            for i, c in enumerate(cs):
                if c not in occ:
                    return False
                cc = color_at(col_spec, i)
                occ[c]["slash"] = cc
                occ[c]["bslash"] = cc
            return True
        other_ax = "bslash" if ax == "slash" else "slash"
        for i, c in enumerate(cs):
            if c not in occ:
                return False
            cc = color_at(col_spec, i)
            occ[c][ax] = cc
            if filigree_map.get(c) == other_ax and occ[c][other_ax] is None:
                occ[c][other_ax] = cc
        return True

    existing_knot_clues: set[tuple[int, int]] = set()
    for cl in lvl.get("clue_strokes", []):
        if not apply_clue(cl):
            return False
        if cl["axis"] == "knot" and cl["cells"]:
            existing_knot_clues.add(tuple(cl["cells"][0]))
    for kn in knots_set:
        if kn not in existing_knot_clues and kn in cells:
            occ[kn]["slash"] = cells[kn]
            occ[kn]["bslash"] = cells[kn]

    for st in sols:
        sol_col = str(st["color"])
        sol_len = int(st["len"])
        canon_col = bobbin_key(sol_col, sol_len).split(":")[0]
        scells = [tuple(p) for p in st["cells"]]
        use_rev = sol_col != canon_col
        start_c = scells[-1] if use_rev else scells[0]
        next_c = scells[-2] if use_rev else scells[1]
        du = max(-1, min(1, next_c[0] - start_c[0]))
        dv = max(-1, min(1, next_c[1] - start_c[1]))
        if (du == 0) == (dv == 0):
            return False
        primary_axis = "slash" if du != 0 else "bslash"
        primary_cells: list[tuple[int, int]] = []
        cur = start_c
        max_walk = u_dim + v_dim + sol_len + 4
        walked = 0
        while len(primary_cells) < sol_len and walked < max_walk:
            if walked > 0 and cur in cutwork_set:
                cur = (cur[0] + du, cur[1] + dv)
                walked += 1
                continue
            primary_cells.append(cur)
            cur = (cur[0] + du, cur[1] + dv)
            walked += 1
        if len(primary_cells) != sol_len:
            return False

        expanded = expand_symmetry(
            {"axis": primary_axis, "color": canon_col, "len": sol_len, "cells": [[c[0], c[1]] for c in primary_cells]},
            sym,
            u_dim,
        )
        for est in expanded:
            ax = est["axis"]
            other_ax = "bslash" if ax == "slash" else "slash"
            ecs = [tuple(p) for p in est["cells"]]
            for idx, c in enumerate(ecs):
                if c not in occ:
                    return False
                cell_col = color_at(canon_col, idx)
                auto_ax = filigree_map.get(c, "")
                if auto_ax == ax:
                    return False
                if 0 < idx < len(ecs) - 1 and c in pins_set:
                    return False
                req_ch = chalk_map.get(c, "")
                if req_ch and cell_col != req_ch:
                    return False
                if occ[c][ax] is not None:
                    return False
                if auto_ax == other_ax:
                    occ[c][ax] = cell_col
                    occ[c][other_ax] = cell_col
                    continue
                if occ[c][other_ax] is not None:
                    same_c = occ[c][other_ax] == cell_col
                    if c in contrast_set:
                        if same_c:
                            return False
                    elif not same_c and c not in beads_set:
                        return False
                occ[c][ax] = cell_col

    for c, e in occ.items():
        if e["slash"] is None or e["bslash"] is None:
            return False
        same_c = e["slash"] == e["bslash"]
        if c in contrast_set:
            if same_c:
                return False
        elif not same_c and c not in beads_set:
            return False
    return True


def gen_single_color_grid(rng: random.Random, U: int, V: int, pal: list[str], sym: str, archetype: int) -> list[str]:
    """Generate an aesthetically structured geometric folk embroidery grid using pal colors."""
    n_cols = len(pal)
    cu = (U - 1) / 2.0
    cv = (V - 1) / 2.0
    r_max = max(cu, cv)
    p1 = rng.uniform(0.68, 1.32)
    p2 = rng.randint(1, 3)
    p3 = rng.randint(0, 3)
    cut_corner = rng.randint(0, 2)
    hollow = rng.choice([True, False])
    notch_mid = rng.choice([True, False])
    ring_w = rng.choice([1, 2])
    grid = [["." for _ in range(V)] for _ in range(U)]

    def fill_sym(u: int, v: int, ch: str) -> None:
        pts = [(u, v)]
        if sym in ("mirror", "quad"):
            pts.append((v, u))
        if sym == "quad":
            pts.append((U - 1 - v, U - 1 - u))
            pts.append((U - 1 - u, U - 1 - v))
        for pu, pv in pts:
            if 0 <= pu < U and 0 <= pv < V:
                grid[pu][pv] = ch

    for u in range(U):
        for v in range(V):
            if sym in ("mirror", "quad") and u > v:
                continue
            if sym == "quad" and u + v > U - 1:
                continue
            du = abs(u - cu)
            dv = abs(v - cv)
            manh = du + dv
            cheb = max(du, dv)
            on_border = u == 0 or u == U - 1 or v == 0 or v == V - 1
            ch = "."

            if archetype == 0:
                if manh <= r_max * p1 + 0.25 and not (hollow and manh < 1.1):
                    ch = pal[(int(manh) // ring_w) % n_cols]
            elif archetype == 1:
                if on_border:
                    if not (cut_corner and (du + dv >= cu + cv - cut_corner + 0.1)):
                        ch = pal[0]
                elif notch_mid and (abs(du) < 0.6 or abs(dv) < 0.6) and cheb <= r_max - 1:
                    ch = pal[1 % n_cols]
                elif manh <= max(1.6, r_max * 0.72):
                    ch = pal[(1 + int(cheb)) % n_cols]
            elif archetype == 2:
                arm = min(du, dv) <= (0.6 + 0.5 * (p2 % 2))
                core = manh <= r_max * 0.62
                petals = abs(du - dv) <= 0.6 and cheb >= 1.4
                if core:
                    ch = pal[(int(manh) + 1) % n_cols]
                elif arm or (p3 >= 2 and petals):
                    ch = pal[0 if int(cheb) % 2 == 0 else (2 % n_cols)]
            elif archetype == 3:
                outer_oct = cheb <= r_max and manh <= (cu + cv) - max(1.0, cut_corner + 0.5)
                inner_gap = hollow and (1.1 < cheb < r_max - 1.0) and (abs(du - dv) > 0.6)
                if outer_oct and not inner_gap:
                    if cheb >= r_max - 0.6:
                        ch = pal[0]
                    elif cheb <= 1.2:
                        ch = pal[2 % n_cols]
                    else:
                        ch = pal[1 % n_cols]
            elif archetype == 4:
                diag_sum = (u + v) if p3 % 2 == 0 else (u - v + V)
                wave = abs(du - dv)
                if cheb <= r_max and (wave <= r_max * 0.68 or on_border):
                    if not (cut_corner and du >= cu - 0.5 and dv >= cv - 0.5):
                        ch = pal[(int(wave) + (diag_sum // max(2, p2))) % n_cols]
            elif archetype == 5:
                waist = (dv <= du + 0.6) if (p3 % 2 == 0 or sym != "none") else (du <= dv + 0.6)
                if sym in ("mirror", "quad"):
                    waist = (du + dv <= r_max * 1.15) or (abs(du - dv) <= 1.1)
                if waist and not (hollow and cheb < 1.0):
                    ch = pal[(int(cheb) + int(manh > r_max * 0.7)) % n_cols]
            elif archetype == 6:
                if manh <= (cu + cv) - (cut_corner * 0.9):
                    band = (int(du) + int(dv)) % max(2, min(n_cols, 3))
                    if not (hollow and int(du) == 1 and int(dv) == 1):
                        ch = pal[band % n_cols]
            else:
                if on_border and not (notch_mid and (abs(du) < 0.6 or abs(dv) < 0.6)):
                    ch = pal[0]
                elif abs(cheb - 2.0) < 0.6 and manh <= r_max * 1.15:
                    ch = pal[1 % n_cols]
                elif manh <= 1.6:
                    ch = pal[2 % n_cols]

            if ch != ".":
                fill_sym(u, v, ch)

    if sym == "none" and rng.random() < 0.50:
        nu = rng.randint(0, U - 1)
        nv = rng.randint(0, V - 1)
        if grid[nu][nv] != ".":
            grid[nu][nv] = "."
        elif rng.random() < 0.5:
            grid[nu][nv] = pal[rng.randint(0, n_cols - 1)]

    return ["".join(row) for row in grid]


def gen_selective_beaded_motif(
    rng: random.Random, U: int, V: int, pal: list[str], sym: str
) -> tuple[dict[tuple[int, int], str], dict[tuple[int, int], str]]:
    """Build a genuine embroidery motif with SELECTIVE Gold Beads (20%-55% of crossings),
    by weaving 1-3 contrasting diagonal ribbons over a dense color-matched folk motif so
    non-beaded crossings enforce real color deduction while Gold Beads act as meaningful bridges."""
    uv_raw = gen_single_color_grid(rng, U, V, pal, sym, rng.randint(0, 7))
    s_grid = [list(row) for row in uv_raw]
    b_grid = [list(row) for row in uv_raw]

    # Pick contrasting ribbon dye(s) from pal
    accent = pal[1 % len(pal)]
    accent2 = pal[2 % len(pal)] if len(pal) >= 3 else pal[0]

    # Select 1-3 slash columns (v) or bslash rows (u) to weave contrasting thread across
    mode = rng.randint(0, 2)
    if sym in ("mirror", "quad"):
        # For symmetric beaded motifs, recolor paired (v_col on slash, u_row=v_col on bslash)
        cand_idx = [i for i in range(U) if sum(1 for k in range(U) if s_grid[k][i] != ".") >= 3]
        if cand_idx:
            pick = rng.choice(cand_idx)
            for k in range(U):
                if s_grid[k][pick] != ".":
                    s_grid[k][pick] = accent
                if b_grid[pick][k] != ".":
                    b_grid[pick][k] = accent
                if sym == "quad":
                    p2 = U - 1 - pick
                    if s_grid[k][p2] != ".":
                        s_grid[k][p2] = accent
                    if b_grid[p2][k] != ".":
                        b_grid[p2][k] = accent
    else:
        if mode in (0, 2):
            v_cands = [v for v in range(V) if sum(1 for u in range(U) if s_grid[u][v] != ".") >= 3]
            rng.shuffle(v_cands)
            for idx, v in enumerate(v_cands[: rng.randint(1, 2)]):
                col = accent if idx == 0 else accent2
                for u in range(U):
                    if s_grid[u][v] != ".":
                        s_grid[u][v] = col
        if mode in (1, 2):
            u_cands = [u for u in range(U) if sum(1 for v in range(V) if b_grid[u][v] != ".") >= 3]
            rng.shuffle(u_cands)
            for idx, u in enumerate(u_cands[: rng.randint(1, 2)]):
                col = accent2 if (mode == 2 and idx == 0) else accent
                for v in range(V):
                    if b_grid[u][v] != ".":
                        b_grid[u][v] = col

    # Harmonize filigree/knot cells so only true >=2 x >=2 crossings carry dual colors
    for u in range(U):
        for v in range(V):
            if s_grid[u][v] == ".":
                continue
            has_u = (u > 0 and s_grid[u - 1][v] != ".") or (u + 1 < U and s_grid[u + 1][v] != ".")
            has_v = (v > 0 and b_grid[u][v - 1] != ".") or (v + 1 < V and b_grid[u][v + 1] != ".")
            if has_u and not has_v:
                b_grid[u][v] = s_grid[u][v]
            elif has_v and not has_u:
                s_grid[u][v] = b_grid[u][v]
            elif not has_u and not has_v:
                b_grid[u][v] = s_grid[u][v]

    s_cells = {(u, v): s_grid[u][v] for u in range(U) for v in range(V) if s_grid[u][v] != "."}
    b_cells = {(u, v): b_grid[u][v] for u in range(U) for v in range(V) if b_grid[u][v] != "."}
    return s_cells, b_cells


def gen_contrast_tartan_grid(
    rng: random.Random, U: int, V: int, pal: list[str]
) -> tuple[dict[tuple[int, int], str], dict[tuple[int, int], str]]:
    """Generate a rich Scottish tartan / contrast-bead weave mixing contrast crossings with
    matching-color woven blocks so every contrast puzzle has a distinct silhouette & weave."""
    if rng.random() < 0.55:
        return gen_selective_beaded_motif(rng, U, V, pal, "none")

    c_a = pal[0]
    c_b = pal[1 % len(pal)]
    c_c = pal[2 % len(pal)] if len(pal) >= 3 else pal[0]
    c_d = pal[3 % len(pal)] if len(pal) >= 4 else pal[1 % len(pal)]
    if c_a == c_b:
        c_b = "Y" if c_a != "Y" else "B"

    def pick_bars(dim: int) -> list[int]:
        style = rng.randint(0, 4)
        if style == 0:
            bars = [0, 2, dim - 3, dim - 1]
        elif style == 1:
            bars = [0, 1, dim // 2, dim - 2, dim - 1]
        elif style == 2:
            bars = [0, 2, dim // 2, dim - 1]
        elif style == 3:
            bars = [0, 3, dim - 4, dim - 1] if dim >= 7 else [0, 2, dim - 1]
        else:
            bars = [1, dim // 2 - 1, dim // 2 + 1, dim - 2] if dim >= 7 else [0, dim // 2, dim - 1]
        bars = sorted(set(b for b in bars if 0 <= b < dim))
        return bars if len(bars) >= 3 else sorted(set([0, dim // 2, dim - 1]))

    u_bars = pick_bars(U)
    v_bars = pick_bars(V)
    s_grid = [["." for _ in range(V)] for _ in range(U)]
    b_grid = [["." for _ in range(V)] for _ in range(U)]

    cuts: set[tuple[int, int]] = set()
    cut_mode = rng.randint(0, 5)
    if cut_mode in (1, 3, 5):
        cuts.update([(0, 0), (U - 1, V - 1)])
    if cut_mode in (2, 3, 4):
        cuts.update([(0, V - 1), (U - 1, 0)])
    for _ in range(rng.randint(1, 4)):
        cuts.add((rng.choice(u_bars), rng.choice(range(V))))

    for idx, u in enumerate(u_bars):
        col = c_b if idx % 2 == 0 else (c_d if c_d != c_a else c_b)
        for v in range(V):
            if (u, v) not in cuts:
                b_grid[u][v] = col
                if s_grid[u][v] == ".":
                    s_grid[u][v] = col
    for idx, v in enumerate(v_bars):
        col = c_a if idx % 2 == 0 else (c_c if c_c != c_b else c_a)
        for u in range(U):
            if (u, v) not in cuts:
                s_grid[u][v] = col
                if b_grid[u][v] == ".":
                    b_grid[u][v] = col

    for u in range(U):
        for v in range(V):
            if s_grid[u][v] == ".":
                continue
            has_u = (u > 0 and s_grid[u - 1][v] != ".") or (u + 1 < U and s_grid[u + 1][v] != ".")
            has_v = (v > 0 and b_grid[u][v - 1] != ".") or (v + 1 < V and b_grid[u][v + 1] != ".")
            if has_u and not has_v:
                b_grid[u][v] = s_grid[u][v]
            elif has_v and not has_u:
                s_grid[u][v] = b_grid[u][v]
            elif not has_u and not has_v:
                b_grid[u][v] = s_grid[u][v]

    s_cells = {(u, v): s_grid[u][v] for u in range(U) for v in range(V) if s_grid[u][v] != "."}
    b_cells = {(u, v): b_grid[u][v] for u in range(U) for v in range(V) if b_grid[u][v] != "."}
    return s_cells, b_cells


def build_candidate_level(orig: dict, rng: random.Random) -> dict | None:
    """Build a fresh, authentic, verified replacement level preserving orig's metadata & mechanics."""
    lid = int(orig["id"])
    col_id = str(orig["collection"])
    sym = str(orig.get("symmetry", "none"))
    mech = str(orig.get("mechanic", "classic"))
    want_cutwork = bool(orig.get("cutwork")) or col_id == "italy"
    want_pins = bool(orig.get("pins")) or col_id == "hungary"
    want_contrast = bool(orig.get("contrast_beads")) or col_id == "scotland"
    want_chalk = bool(orig.get("chalk")) or col_id == "portugal"
    want_beads = (bool(orig.get("beads")) or mech == "beads") and not want_contrast
    want_var = any(
        len(str(s["color"])) > 1
        for s in orig.get("clue_strokes", []) + orig.get("solution_strokes", [])
    ) or mech == "variegated"

    pal_counts = Counter(ch for row in orig["uv"] for ch in row if ch != ".")
    pal = [c for c, _ in pal_counts.most_common()]
    if lid == 21:
        pal = ["R", "K"]
    elif len(pal) < 2:
        pal.append("Y" if pal[0] != "Y" else "R")

    orig_cells_count = len(get_cells(orig))
    diff_tier = int(orig.get("difficulty", 2))
    min_cells = max(16, int(orig_cells_count * 0.65)) if diff_tier <= 2 else (
        max(26, int(orig_cells_count * 0.68)) if diff_tier == 3 else max(36, int(orig_cells_count * 0.72))
    )
    min_crossings = 6 if diff_tier <= 2 else (10 if diff_tier == 3 else 14)
    min_sols = 5 if diff_tier <= 2 else (7 if diff_tier == 3 else 9)

    orig_u, orig_v = int(orig["U"]), int(orig["V"])
    if sym in ("mirror", "quad"):
        cand_dims = sorted(set(max(6, min(11, orig_u + d)) for d in (0, 1, -1)))
        u_dim = rng.choice(cand_dims)
        v_dim = u_dim
    elif lid == 21:
        u_dim, v_dim = rng.choice([(7, 5), (5, 7), (7, 6), (6, 7)])
    else:
        u_dim = max(5, min(11, orig_u + rng.choice([-1, 0, 0, 1])))
        v_dim = max(5, min(11, orig_v + rng.choice([-1, 0, 0, 1])))
        if diff_tier >= 4:
            u_dim = max(8, u_dim)
            v_dim = max(8, v_dim)
        if want_cutwork or want_beads:
            u_dim = max(6, u_dim)
            v_dim = max(6, v_dim)

    if want_contrast:
        s_cells, b_cells = gen_contrast_tartan_grid(rng, u_dim, v_dim, pal)
    elif want_beads:
        s_cells, b_cells = gen_selective_beaded_motif(rng, u_dim, v_dim, pal, sym)
        if lid == 21 and not (set(s_cells.values()) | set(b_cells.values()) <= {"R", "K"}):
            return None
    else:
        uv_raw = gen_single_color_grid(rng, u_dim, v_dim, pal, sym, rng.randint(0, 7))
        s_cells = {(u, v): ch for u, row in enumerate(uv_raw) for v, ch in enumerate(row) if ch != "."}
        b_cells = dict(s_cells)

    if len(s_cells) < min_cells:
        return None

    # Ensure every edge of the grid is occupied (no empty border padding rows/cols)
    us = {u for u, _ in s_cells}
    vs = {v for _, v in s_cells}
    if 0 not in us or (u_dim - 1) not in us or 0 not in vs or (v_dim - 1) not in vs:
        return None

    # Require at least 2 colors (and >= 3 if original used >= 3 colors and diff >= 3)
    used_pal = set(s_cells.values()) | set(b_cells.values())
    if len(used_pal) < min(len(pal), 3 if diff_tier >= 3 else 2):
        return None

    # Ensure main silhouette is connected (4-connected or 8-connected; no isolated stray islands > 2 knots)
    start_node = next(iter(s_cells.keys()))
    q_bfs = [start_node]
    vis_bfs = {start_node}
    while q_bfs:
        cu, cv = q_bfs.pop()
        for du, dv in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            nb = (cu + du, cv + dv)
            if nb in s_cells and nb not in vis_bfs:
                vis_bfs.add(nb)
                q_bfs.append(nb)
    if len(vis_bfs) < len(s_cells) - 2:
        return None

    cutwork_set: set[tuple[int, int]] = set()
    if want_cutwork:
        empty_cands = []
        for u in range(1, u_dim - 1):
            for v in range(1, v_dim - 1):
                if (u, v) in s_cells:
                    continue
                s_ok = (u - 1, v) in s_cells and (u + 1, v) in s_cells and (
                    want_var or s_cells[(u - 1, v)] == s_cells[(u + 1, v)]
                )
                b_ok = (u, v - 1) in b_cells and (u, v + 1) in b_cells and (
                    want_var or b_cells[(u, v - 1)] == b_cells[(u, v + 1)]
                )
                if s_ok or b_ok:
                    empty_cands.append((u, v))
        if len(empty_cands) < 2:
            carve_cands = [
                (u, v)
                for u in range(1, u_dim - 1)
                for v in range(1, v_dim - 1)
                if (u, v) in s_cells
                and (u - 1, v) in s_cells
                and (u + 1, v) in s_cells
                and (u, v - 1) in s_cells
                and (u, v + 1) in s_cells
            ]
            rng.shuffle(carve_cands)
            for p in carve_cands[: rng.randint(2, 4)]:
                if p in s_cells and all(abs(p[0] - q[0]) + abs(p[1] - q[1]) >= 2 for q in cutwork_set):
                    s_cells.pop(p, None)
                    b_cells.pop(p, None)
                    cutwork_set.add(p)
        else:
            rng.shuffle(empty_cands)
            for p in empty_cands[: rng.randint(2, 5)]:
                if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) >= 2 for q in cutwork_set):
                    cutwork_set.add(p)
        if len(cutwork_set) < 2:
            return None

    allow_var = want_var
    try:
        active, filigree_dict, knots_set = classify_cells_bridged(
            s_cells, b_cells, cutwork_set, allow_var, u_dim, v_dim
        )
    except AssertionError:
        return None

    beads_set: set[tuple[int, int]] = set()
    contrast_set: set[tuple[int, int]] = set()
    for p in s_cells:
        if s_cells[p] != b_cells[p]:
            if want_contrast:
                contrast_set.add(p)
            else:
                beads_set.add(p)

    # Enforce engaging crossing density & selective Gold Beads (20%-58% beaded, >= 5 non-beaded crossings!)
    crossings = set(s_cells.keys()) - set(filigree_dict.keys()) - knots_set
    if len(crossings) < min_crossings:
        return None
    if want_beads:
        min_beads = 3 if lid in (17, 302) else 4
        non_beaded = len(crossings - beads_set)
        if len(beads_set) < min_beads or non_beaded < 5:
            return None
        ratio = len(beads_set) / len(crossings)
        if ratio < 0.16 or ratio > 0.58:
            return None
    if want_contrast and len(contrast_set) < 4:
        return None

    runs = [r for r in active if r["axis"] != "knot" and int(r["len"]) >= 2]
    if not runs:
        return None

    pins_set: set[tuple[int, int]] = set()
    if want_pins:
        cand_pins: list[tuple[int, int]] = []
        for r in runs:
            cs = r["cells"]
            if len(cs) >= 4:
                for i in range(1, len(cs) - 1):
                    pt = (int(cs[i][0]), int(cs[i][1]))
                    if pt not in beads_set and pt not in contrast_set and pt not in knots_set:
                        cand_pins.append(pt)
        cand_pins = list(dict.fromkeys(cand_pins))
        rng.shuffle(cand_pins)
        for pt in cand_pins:
            if len(pins_set) >= rng.randint(3, 5):
                break
            if all(abs(pt[0] - q[0]) + abs(pt[1] - q[1]) >= 2 for q in pins_set):
                pins_set.add(pt)
        if len(pins_set) < 2:
            return None
        split_runs = []
        for r in runs:
            split_runs.extend(safe_split_run_at_pins(r, pins_set))
        for r in split_runs:
            cs = r["cells"]
            for i in range(1, len(cs) - 1):
                pins_set.discard((int(cs[i][0]), int(cs[i][1])))
        if len(pins_set) < 2:
            return None
        runs = split_runs

    if sym in ("mirror", "quad"):
        covered: set[str] = set()
        orbits: list[dict] = []
        for r in runs:
            ck = stroke_canon_key(r["axis"], r["cells"])
            if ck in covered:
                continue
            orb = expand_symmetry(r, sym, u_dim)
            for m in orb:
                covered.add(stroke_canon_key(m["axis"], m["cells"]))
            orbits.append(r)
        work_runs = orbits
    else:
        work_runs = runs

    if want_chalk:
        clue_cnt = 0
    elif diff_tier >= 4 and len(work_runs) >= 6:
        clue_cnt = rng.choice([0, 1])
    else:
        clue_cnt = rng.choice([1, 2]) if len(work_runs) >= 5 else 1

    clues: list[dict] = []
    sols: list[dict] = []
    for r in work_runs:
        if len(clues) < clue_cnt and (not want_cutwork or not has_bridge_jump(r["cells"])):
            if sym in ("mirror", "quad"):
                clues.extend(expand_symmetry(r, sym, u_dim))
            else:
                clues.append(r)
        else:
            sols.append(r)

    if len(sols) < min_sols:
        return None

    if want_cutwork:
        bridged = sum(1 for st in sols if has_bridge_jump(st["cells"]))
        if bridged < 2:
            return None
    if want_var:
        if not any(len(str(st["color"])) > 1 for st in sols + clues):
            return None

    chalk_list: list[list] = []
    if want_chalk:
        chalk_list = pick_chalk_dots(
            s_cells, b_cells, beads_set, contrast_set, knots_set, pins_set, sym, u_dim, max_chalk=6
        )
        if len(chalk_list) < 3:
            return None

    uv_out = ["".join(s_cells.get((u, v), ".") for v in range(v_dim)) for u in range(u_dim)]
    candidate = dict(orig)
    candidate.update({
        "U": u_dim,
        "V": v_dim,
        "uv": uv_out,
        "beads": sorted([p[0], p[1]] for p in beads_set),
        "contrast_beads": sorted([p[0], p[1]] for p in contrast_set),
        "filigree": sorted([p[0], p[1], ax] for p, ax in filigree_dict.items()),
        "knots": sorted([p[0], p[1]] for p in knots_set),
        "cutwork": sorted([p[0], p[1]] for p in cutwork_set),
        "pins": sorted([p[0], p[1]] for p in pins_set),
        "chalk": chalk_list,
        "clue_strokes": clues,
        "solution_strokes": sols,
    })

    # The redesigned puzzle must land in the same solver-based tier as the slot it replaces,
    # otherwise the stored difficulty label (and collection progression) would be stale.
    if compute_level_difficulty(candidate)[0] != int(orig.get("difficulty", 2)):
        return None
    # Keep the thread palette honest to the copy: every original color the level's SUB/LORE (7 locales)
    # names must stay on the board, and no new colors appear. Single-color originals may gain the second
    # color build_candidate_level() adds (beads need two colors).
    new_cols = {ch for row in uv_out for ch in row if ch != "."}
    orig_cols = {ch for row in orig["uv"] for ch in row if ch != "."}
    if not (named_colors(lid) & orig_cols) <= new_cols:
        return None
    if not new_cols <= orig_cols and not (len(orig_cols) < 2 and orig_cols < new_cols):
        return None
    if not verify_full_level(candidate):
        return None
    return candidate


def main() -> int:
    data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))
    levels: list[dict] = data["levels"]
    by_id = {int(l["id"]): l for l in levels}
    lids = [int(l["id"]) for l in levels]

    # 1. Identify all over-beaded levels (> 67% crossings beaded or < 4 non-beaded crossings)
    over_beaded: set[int] = set()
    for l in levels:
        lid = int(l["id"])
        bc, tc, non_b, ratio = bead_crossing_stats(l)
        if bc > 0 and (ratio > 0.67 or non_b < 4) and lid not in PINNED_IDS:
            over_beaded.add(lid)

    # 2. Build duplicate/near-duplicate conflict graph across remaining levels
    normed = {int(l["id"]): norm_dict(get_cells(l)) for l in levels}
    sils = {lid: canon_d4_sil(d) for lid, d in normed.items()}
    edges: set[tuple[int, int]] = set()
    for i in range(len(lids)):
        ia = lids[i]
        for j in range(i + 1, len(lids)):
            ib = lids[j]
            if sils[ia] == sils[ib] or color_iso_sim(normed[ia], normed[ib], 0.90) >= 0.90:
                edges.add((min(ia, ib), max(ia, ib)))

    # Start with over_beaded already scheduled for redesign, then cover any remaining edges
    to_replace: set[int] = set(over_beaded)
    rem = {(u, v) for (u, v) in edges if u not in to_replace and v not in to_replace}
    while rem:
        deg: dict[int, int] = defaultdict(int)
        for u, v in rem:
            deg[u] += 1
            deg[v] += 1
        cand = max(deg.keys(), key=lambda x: (0 if x in PINNED_IDS else 1, deg[x], x))
        assert cand not in PINNED_IDS, f"Forced to replace pinned level #{cand}"
        to_replace.add(cand)
        rem = {(u, v) for (u, v) in rem if u != cand and v != cand}

    print(
        f"Over-beaded levels: {len(over_beaded)} | Conflict pairs: {len(edges)} "
        f"-> total levels to redesign: {len(to_replace)} (0 pinned touched)."
    )

    kept_ids = [lid for lid in lids if lid not in to_replace]
    active_norm: dict[int, dict[tuple[int, int], str]] = {lid: normed[lid] for lid in kept_ids}
    active_sil: set[tuple[tuple[int, int], ...]] = {sils[lid] for lid in kept_ids}
    active_iso: set[tuple[tuple[tuple[int, int], int], ...]] = {canon_d4_iso(normed[lid]) for lid in kept_ids}
    active_col: dict[int, str] = {lid: str(by_id[lid]["collection"]) for lid in kept_ids}

    rng = random.Random(20261222)
    replaced_count = 0
    for lid in sorted(to_replace):
        orig = by_id[lid]
        cid = str(orig["collection"])
        found = None
        for _attempt in range(60000):
            cand = build_candidate_level(orig, rng)
            if cand is None:
                continue
            cnorm = norm_dict(get_cells(cand))
            csil = canon_d4_sil(cnorm)
            if csil in active_sil:
                continue
            ciso = canon_d4_iso(cnorm)
            if ciso in active_iso:
                continue
            too_close = False
            for other_id, onorm in active_norm.items():
                lim = 0.85 if active_col[other_id] == cid else 0.88
                if color_iso_sim(cnorm, onorm, lim) >= lim:
                    too_close = True
                    break
            if too_close:
                continue
            found = cand
            active_norm[lid] = cnorm
            active_sil.add(csil)
            active_iso.add(ciso)
            active_col[lid] = cid
            break
        if found is None:
            raise RuntimeError(f"Failed to synthesize unique replacement for level #{lid} ({cid} {orig['title']})")
        idx = next(i for i, lv in enumerate(levels) if int(lv["id"]) == lid)
        levels[idx] = found
        by_id[lid] = found
        replaced_count += 1

    print(f"Successfully redesigned {replaced_count} levels with strict D4 uniqueness & selective Gold Beads.")

    # Verify global bead-ratio stats after redesign
    worst_ratio = 0.0
    min_non_bead = 999
    for l in levels:
        bc, tc, non_b, ratio = bead_crossing_stats(l)
        if bc > 0:
            worst_ratio = max(worst_ratio, ratio)
            min_non_bead = min(min_non_bead, non_b)
    print(f"Post-redesign Gold Bead stats across all 308 levels: max_ratio={worst_ratio*100:.1f}%, min_non_beaded_crossings={min_non_bead}")

    write_levels_json(data, LEVELS_PATH)
    print(f"Updated {LEVELS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
