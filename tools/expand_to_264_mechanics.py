#!/usr/bin/env python3
"""Expand Folkstitch from 220 to 264 globally unique puzzles by adding two signature-mechanic
World Collections plus four Grandmaster combination puzzles in Master Loom:
  - Italy   (20 puzzles, IDs 1001..1020): Openwork Bridges (Cutwork / Ajur eyelets)
  - Hungary (20 puzzles, IDs 1101..1120): Brass Tack Pins (Bolduri / forced split endpoints)
  - Master Loom (+4 puzzles, IDs 525..528): Expert Cutwork + Brass Pins combination puzzles

Every generated puzzle is verified with the exact HoopBoard engine rules, rated by our
constraint-propagation + MRV backtracking solver, and sorted strictly monotonically with 0 drops.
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
    color_at,
    expand_symmetry,
    simplify_color,
    stroke_canon_key,
    verify_exact,
)
from expand_to_220 import (  # noqa: E402
    apply_palette,
    carve_silhouette,
    motif_lattice_weave,
    motif_stepped_medallion,
    silhouette_sig,
)

LEVELS_PATH = ROOT / "assets" / "data" / "levels.json"

NEW_IDS_SET = set(range(1001, 1021)) | set(range(1101, 1121)) | set(range(525, 529))

NEW_COLLECTIONS = [
    {
        "id": "italy",
        "name": "Italy",
        "craft": "Reticella & Punto Antico",
        "tagline": "Venetian cutwork eyelets, drawn-thread bridges & lace stars",
        "accent": "#9E2A22",
        "showcase_level_id": 1012,
    },
    {
        "id": "hungary",
        "name": "Hungary",
        "craft": "Matyó & Kalocsa",
        "tagline": "Kalocsa pinned borders, Matyó rosettes & festive silk",
        "accent": "#1D5B47",
        "showcase_level_id": 1112,
    },
]

NEW_CHAPTERS = {
    "italy": [
        "Venice · Reticella Lace",
        "Sicily · Sfilato & Ajur",
    ],
    "hungary": [
        "Kalocsa · Pinned Borders",
        "Mezőkövesd · Matyó Silk",
    ],
    "master": [
        "Master I · Split & Color Logic",
        "Master II · Grandmaster Loom",
        "Master III · Variegated Floss",
    ],
}


def extract_bridged_runs(
    cells: dict[tuple[int, int], str],
    axis: str,
    cutwork: set[tuple[int, int]],
    allow_variegated: bool,
    u_dim: int,
    v_dim: int,
) -> list[dict]:
    """Extract maximal diagonal runs along '/' (du=1) or '\\' (dv=1), transparently bridging
    across open cutwork eyelets without consuming a stitch on the hole."""
    du, dv = (1, 0) if axis == "slash" else (0, 1)
    vis: set[tuple[int, int]] = set()
    runs: list[dict] = []

    def step_prev(u: int, v: int) -> tuple[int, int] | None:
        cu, cv = u - du, v - dv
        while 0 <= cu < u_dim and 0 <= cv < v_dim and (cu, cv) in cutwork:
            cu -= du
            cv -= dv
        return (cu, cv) if (cu, cv) in cells else None

    def step_next(u: int, v: int) -> tuple[int, int] | None:
        cu, cv = u + du, v + dv
        while 0 <= cu < u_dim and 0 <= cv < v_dim and (cu, cv) in cutwork:
            cu += du
            cv += dv
        return (cu, cv) if (cu, cv) in cells else None

    for p in sorted(cells.keys()):
        if p in vis:
            continue
        sp = p
        while True:
            prv = step_prev(*sp)
            if prv is None:
                break
            if not allow_variegated and cells[prv] != cells[sp]:
                break
            sp = prv
        seg: list[list[int]] = []
        cols: list[str] = []
        cp: tuple[int, int] | None = sp
        while cp is not None:
            if cp in vis:
                break
            vis.add(cp)
            seg.append([cp[0], cp[1]])
            cols.append(cells[cp])
            nxt = step_next(*cp)
            if nxt is None:
                break
            if not allow_variegated and cells[nxt] != cells[cp]:
                break
            cp = nxt
        runs.append({"axis": axis, "color": simplify_color("".join(cols)), "len": len(seg), "cells": seg})
    return runs


def classify_cells_bridged(
    s_cells: dict[tuple[int, int], str],
    b_cells: dict[tuple[int, int], str],
    cutwork: set[tuple[int, int]],
    allow_variegated: bool,
    u_dim: int,
    v_dim: int,
) -> tuple[list[dict], dict[tuple[int, int], str], set[tuple[int, int]]]:
    raw_s = extract_bridged_runs(s_cells, "slash", cutwork, allow_variegated, u_dim, v_dim)
    raw_b = extract_bridged_runs(b_cells, "bslash", cutwork, allow_variegated, u_dim, v_dim)
    len_s = {tuple(c): r["len"] for r in raw_s for c in r["cells"]}
    len_b = {tuple(c): r["len"] for r in raw_b for c in r["cells"]}

    filigree: dict[tuple[int, int], str] = {}
    knots: set[tuple[int, int]] = set()
    knot_runs: list[dict] = []

    for p in sorted(s_cells.keys()):
        ls, lb = len_s[p], len_b[p]
        if ls == 1 and lb == 1:
            assert s_cells[p] == b_cells[p]
            knots.add(p)
            knot_runs.append({"axis": "knot", "color": s_cells[p], "len": 1, "cells": [[p[0], p[1]]]})
        elif ls == 1 and lb >= 2:
            assert s_cells[p] == b_cells[p]
            filigree[p] = "slash"
        elif lb == 1 and ls >= 2:
            assert s_cells[p] == b_cells[p]
            filigree[p] = "bslash"

    s_keep = [r for r in raw_s if r["len"] >= 2]
    b_keep = [r for r in raw_b if r["len"] >= 2]
    active: list[dict] = []
    for i in range(max(len(s_keep), len(b_keep))):
        if i < len(s_keep):
            active.append(s_keep[i])
        if i < len(b_keep):
            active.append(b_keep[i])
    active.extend(knot_runs)
    return active, filigree, knots


def split_run_at_pins(run: dict, pin_set: set[tuple[int, int]]) -> list[dict] | None:
    """Split a diagonal run cleanly so no pin sits at an interior index (0 < idx < len - 1).
    Returns None if splitting would force a trivial len=1 segment."""
    cells = run["cells"]
    L = len(cells)
    if L <= 2:
        return [run]
    interior = [i for i in range(1, L - 1) if tuple(cells[i]) in pin_set]
    if not interior:
        return [run]
    idx = interior[0]
    # Try ending first piece ON the pin (cells[:idx+1], len >= 2) and starting second piece after (cells[idx+1:], len >= 2)
    options = []
    if idx + 1 >= 2 and L - (idx + 1) >= 2:
        options.append((cells[: idx + 1], cells[idx + 1 :], 0, idx + 1))
    # Or ending first piece before pin (cells[:idx], len >= 2) and starting second piece ON the pin (cells[idx:], len >= 2)
    if idx >= 2 and L - idx >= 2:
        options.append((cells[:idx], cells[idx:], 0, idx))
    for left_c, right_c, off_l, off_r in options:
        col_l = simplify_color("".join(color_at(run["color"], off_l + k) for k in range(len(left_c))))
        col_r = simplify_color("".join(color_at(run["color"], off_r + k) for k in range(len(right_c))))
        r_left = {"axis": run["axis"], "color": col_l, "len": len(left_c), "cells": left_c}
        r_right = {"axis": run["axis"], "color": col_r, "len": len(right_c), "cells": right_c}
        res_l = split_run_at_pins(r_left, pin_set)
        if res_l is None:
            continue
        res_r = split_run_at_pins(r_right, pin_set)
        if res_r is None:
            continue
        return res_l + res_r
    return None


def has_bridge_jump(cells: list[list[int]]) -> bool:
    for a, b in zip(cells, cells[1:]):
        if max(abs(b[0] - a[0]), abs(b[1] - a[1])) > 1:
            return True
    return False


def choose_cutwork_holes(
    s_cells: dict[tuple[int, int], str],
    u_dim: int,
    v_dim: int,
    sym: str,
    max_holes: int = 5,
) -> set[tuple[int, int]]:
    """Find interior '.' cells that sit strictly between stitch cells on at least one axis
    so turning them into Cutwork Eyelets creates genuine bridged diagonal strokes."""
    cands: list[tuple[int, int]] = []
    for u in range(u_dim):
        for v in range(v_dim):
            if (u, v) in s_cells:
                continue
            u_bridge = (u - 1, v) in s_cells and (u + 1, v) in s_cells
            v_bridge = (u, v - 1) in s_cells and (u, v + 1) in s_cells
            if u_bridge or v_bridge:
                cands.append((u, v))
    if not cands:
        return set()
    # Prefer balanced, symmetric cutwork holes near the motif heart
    cu, cv = (u_dim - 1) / 2.0, (v_dim - 1) / 2.0
    cands.sort(key=lambda p: (abs(p[0] - cu) + abs(p[1] - cv), p))
    picked: set[tuple[int, int]] = set()
    for p in cands:
        if len(picked) >= max_holes:
            break
        orbit = {p}
        if sym in ("mirror", "quad"):
            orbit.add((p[1], p[0]))
        if sym == "quad":
            orbit.add((u_dim - 1 - p[1], u_dim - 1 - p[0]))
            orbit.add((u_dim - 1 - p[0], v_dim - 1 - p[1]))
        if all(q not in s_cells for q in orbit):
            if len(picked | orbit) <= max_holes + 2:
                picked |= orbit
    return picked


def choose_pin_cells(
    active_runs: list[dict],
    beads_set: set[tuple[int, int]],
    filigree: dict[tuple[int, int], str],
    knots: set[tuple[int, int]],
    sym: str,
    u_dim: int,
    max_pins: int = 4,
) -> set[tuple[int, int]]:
    """Select interior cells on long runs (len >= 4) across DISTINCT runs so every Brass Tack Pin
    creates a genuine forced split without producing len=1 segments or overlapping Gold Beads."""
    run_cands: dict[tuple[int, int], set[int]] = {}
    for ridx, r in enumerate(active_runs):
        if r["axis"] == "knot" or r["len"] < 4:
            continue
        cells = r["cells"]
        for idx in range(1, len(cells) - 1):
            if (idx + 1 >= 2 and len(cells) - (idx + 1) >= 2) or (idx >= 2 and len(cells) - idx >= 2):
                p = tuple(cells[idx])
                if p not in beads_set and p not in knots:
                    run_cands.setdefault(p, set()).add(ridx)
    if not run_cands:
        return set()

    picked: set[tuple[int, int]] = set()
    covered_runs: set[int] = set()
    while len(picked) < max_pins:
        best_p = None
        best_score = (-1, -1, -1)
        for p, rset in run_cands.items():
            if p in picked:
                continue
            orbit = {p}
            if sym in ("mirror", "quad"):
                orbit.add((p[1], p[0]))
            if sym == "quad":
                orbit.add((u_dim - 1 - p[1], u_dim - 1 - p[0]))
                orbit.add((u_dim - 1 - p[0], u_dim - 1 - p[1]))
            if any(q in beads_set or q in knots for q in orbit):
                continue
            if len(picked | orbit) > max_pins + (2 if sym != "none" else 0):
                continue
            orb_runs: set[int] = set()
            for q in orbit:
                orb_runs |= run_cands.get(q, set())
            new_runs = len(orb_runs - covered_runs)
            if new_runs == 0:
                continue
            non_fil = 1 if all(q not in filigree for q in orbit) else 0
            score = (new_runs, non_fil, len(orb_runs))
            if score > best_score:
                trial = picked | orbit
                ok = True
                for r in active_runs:
                    if r["axis"] == "knot":
                        continue
                    if split_run_at_pins(r, trial) is None:
                        ok = False
                        break
                if ok:
                    best_score = score
                    best_p = (orbit, orb_runs)
        if best_p is None:
            break
        orbit, orb_runs = best_p
        picked |= orbit
        covered_runs |= orb_runs
    return picked


def compile_mechanic_level(
    *,
    lid: int,
    collection: str,
    chapter: str,
    title: str,
    lore: str,
    kind: str,
    variegated: bool,
    use_cutwork: bool,
    use_pins: bool,
    uv: list[str] | None = None,
    slash_uv: list[str] | None = None,
    bslash_uv: list[str] | None = None,
    clue_count: int = 0,
    max_holes: int = 4,
    max_pins: int = 4,
) -> dict | None:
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

    beads_set = {tuple(b) for b in beads}
    cutwork_set: set[tuple[int, int]] = set()
    if use_cutwork:
        cutwork_set = choose_cutwork_holes(s_cells, U, V, sym, max_holes=max_holes)
        if not cutwork_set:
            return None

    try:
        active, filigree, knots = classify_cells_bridged(s_cells, b_cells, cutwork_set, variegated, U, V)
    except AssertionError:
        return None

    # Validate that cutwork eyelets actually produce >= 2 bridged strokes!
    if use_cutwork:
        bridged_runs = [r for r in active if r["axis"] != "knot" and has_bridge_jump(r["cells"])]
        if len(bridged_runs) < 2:
            return None
        # Keep only cutwork holes actually crossed by at least one bridged stroke!
        used_holes: set[tuple[int, int]] = set()
        for r in bridged_runs:
            for a, b in zip(r["cells"], r["cells"][1:]):
                du = 0 if b[0] == a[0] else (1 if b[0] > a[0] else -1)
                dv = 0 if b[1] == a[1] else (1 if b[1] > a[1] else -1)
                cu, cv = a[0] + du, a[1] + dv
                while (cu, cv) != (b[0], b[1]):
                    if (cu, cv) in cutwork_set:
                        used_holes.add((cu, cv))
                    cu += du
                    cv += dv
        if not used_holes:
            return None
        cutwork_set = used_holes

    # Select & apply Brass Tack Pins
    pin_set: set[tuple[int, int]] = set()
    if use_pins:
        pin_set = choose_pin_cells(active, beads_set, filigree, knots, sym, U, max_pins=max_pins)
        if len(pin_set) < 2:
            return None
        split_active: list[dict] = []
        splits_done = 0
        for r in active:
            if r["axis"] == "knot":
                split_active.append(r)
                continue
            pieces = split_run_at_pins(r, pin_set)
            if pieces is None:
                return None
            if len(pieces) > 1:
                splits_done += 1
            split_active.extend(pieces)
        if splits_done < 2:
            return None
        active = split_active

    # Symmetry orbit reduction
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

    # Pre-place ALL 1-stitch knots in clues (zero len=1 solution bobbins)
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

    # Optionally promote starting clues (prefer non-bridged strokes so player solves bridges!)
    solution = list(non_knots)
    if clue_count > 0:
        ranked_idx = sorted(
            range(len(solution)),
            key=lambda i: (1 if has_bridge_jump(solution[i]["cells"]) else 0, -solution[i]["len"], i),
        )
        pick = set(ranked_idx[: min(clue_count, max(0, len(solution) - 4))])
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
        counts = Counter(bobbin_key(r["color"], r["len"]) for r in solution)
        singletons = [
            i for i, r in enumerate(solution)
            if counts[bobbin_key(r["color"], r["len"])] == 1 and not has_bridge_jump(r["cells"])
        ]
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

    # Re-verify at least 2 bridged strokes remain in player solution_strokes for cutwork levels
    if use_cutwork:
        sol_bridges = sum(1 for r in solution if has_bridge_jump(r["cells"]))
        if sol_bridges < 2:
            return None

    # Verify zero interior pin violations in both clues and solution
    if pin_set:
        for r in clues + solution:
            expanded = expand_symmetry(r, sym, U) if sym != "none" else [r]
            for ex in expanded:
                if any(tuple(c) in pin_set for c in ex["cells"][1:-1]):
                    return None

    # Verify every solution stroke matches HoopBoard's exact walk-over-cutwork behavior!
    for r in solution:
        cs = r["cells"]
        if len(cs) < 2:
            return None
        du = 0 if cs[1][0] == cs[0][0] else (1 if cs[1][0] > cs[0][0] else -1)
        dv = 0 if cs[1][1] == cs[0][1] else (1 if cs[1][1] > cs[0][1] else -1)
        walked = []
        cu, cv = cs[0][0], cs[0][1]
        steps = 0
        while len(walked) < len(cs) and steps < U + V + len(cs) + 4:
            if steps > 0 and (cu, cv) in cutwork_set:
                cu += du
                cv += dv
                steps += 1
                continue
            walked.append([cu, cv])
            cu += du
            cv += dv
            steps += 1
        if walked != cs:
            return None

    has_var = any(len(r["color"]) > 1 for r in clues + solution)
    if variegated and not has_var:
        return None

    all_placed = list(clues)
    for sol in solution:
        all_placed.extend(expand_symmetry(sol, sym, U) if sym != "none" else [sol])
    try:
        verify_exact(title, s_cells, b_cells, all_placed, beads_set, filigree, knots, sym="none", n_dim=U)
    except AssertionError:
        return None

    if use_cutwork and not use_pins:
        mechanic = "cutwork"
    elif use_pins and not use_cutwork:
        mechanic = "pins"
    elif use_cutwork and use_pins:
        mechanic = "cutwork"
    else:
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
        "cutwork": sorted([[u, v] for (u, v) in cutwork_set]),
        "pins": sorted([[u, v] for (u, v) in pin_set]),
        "mirror": sym in ("mirror", "quad"),
        "symmetry": sym,
        "has_variegated": has_var,
        "clue_strokes": clues,
        "solution_strokes": solution,
    }


# ---------------------------------------------------------------------------
# Curated heritage catalogs for Italy (Cutwork), Hungary (Brass Pins), and Master Loom
# (zero em-dashes, zero banned terms, culturally grounded folk embroidery).
# ---------------------------------------------------------------------------

NEW_MECHANIC_CATALOG = {
    "italy": [
        # (id, title, lore, kind, variegated, pal, target_diff, max_holes)
        (1001, "Occhio di Venezia", "Introductory Venetian Reticella linen eyelet where crimson silk bridges a central cutwork opening.", "classic", False, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 1, 2),
        (1002, "Punto Antico", "Renaissance Tuscan drawn-thread diamond pairing ochre silk with twin openwork linen holes.", "classic", False, {"A": "R", "B": "Y", "C": "B", "D": "G"}, 1, 2),
        (1003, "Ponte di Burano", "Burano lagoon lace medallion carrying cobalt diagonals cleanly beneath two stitched eyelets.", "classic", False, {"A": "B", "B": "R", "C": "Y", "D": "W"}, 2, 3),
        (1004, "Finestra d'Assisi", "Umbrian Assisi-inspired openwork window framing warm crimson and olive linen bridges.", "mirror", False, {"A": "R", "B": "G", "C": "Y", "D": "B"}, 2, 4),
        (1005, "Reticella d'Oro", "Gilded Venetian needle-lace border woven across four balanced drawn-thread openings.", "classic", False, {"A": "Y", "B": "R", "C": "B", "D": "G"}, 2, 4),
        (1006, "Stella di Siena", "Tuscan palio star stitched in mulberry wine and terracotta across stepped cutwork gaps.", "classic", False, {"A": "W", "B": "R", "C": "Y", "D": "G"}, 2, 4),
        (1007, "Trina di Firenze", "Florentine linen trellis balancing deep indigo silk strands over openwork eyelets.", "classic", False, {"A": "B", "B": "G", "C": "Y", "D": "R"}, 2, 4),
        (1008, "Rosone di Parma", "Symmetric Emilian lace rosette mirroring twin silk bridges across drawn-thread windows.", "mirror", False, {"A": "R", "B": "B", "C": "Y", "D": "K"}, 2, 4),
        (1009, "Merletto di Chioggia", "Adriatic fishing-town lace motif uniting pine green, cobalt, and saffron cutwork bridges.", "classic", True, {"A": "B", "B": "G", "C": "Y", "D": "R"}, 3, 4),
        (1010, "Arco di Verona", "Stepped Veronese courtyard arch bridged by long variegated crimson and gold silk strokes.", "classic", True, {"A": "R", "B": "Y", "C": "W", "D": "B"}, 3, 4),
        (1011, "Sfilato Siciliano", "Classic Sicilian drawn-thread lattice weaving crimson and cobalt across golden beads and eyelets.", "beads", False, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 3, 4),
        (1012, "Fiore di Palermo", "Heirloom Palermo cutwork flower combining open linen bridges with vibrant Mediterranean silk.", "classic", True, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 3, 5),
        (1013, "Croce di Amalfi", "Amalfi coast geometric cross-lace pairing deep sea blue and lemon gold across cutwork gaps.", "beads", False, {"A": "B", "B": "Y", "C": "T", "D": "R"}, 3, 4),
        (1014, "Traforo di Orvieto", "Intricate Orvieto cutwork collar using twin-needle mirror symmetry over drawn-thread windows.", "mirror", True, {"A": "W", "B": "R", "C": "Y", "D": "B"}, 3, 4),
        (1015, "Lume di Siracusa", "Sunlit Syracuse openwork star studded with golden beads along bridged crimson diagonals.", "beads", False, {"A": "R", "B": "G", "C": "Y", "D": "B"}, 3, 5),
        (1016, "Corona di Catania", "Sicilian ceremonial crown testing long silk bridge deduction across variegated borders.", "classic", True, {"A": "R", "B": "K", "C": "Y", "D": "B"}, 3, 5),
        (1017, "Vela di Ragusa", "Baroque Ragusa drawn-thread tapestry crossing turquoise and crimson over cutwork holes.", "beads", True, {"A": "T", "B": "R", "C": "Y", "D": "B"}, 4, 5),
        (1018, "Giardino di Taormina", "Dense Taormina openwork medallion blending emerald, ruby, and saffron variegated silk.", "classic", True, {"A": "G", "B": "R", "C": "Y", "D": "B"}, 4, 6),
        (1019, "Palazzo di Noto", "Grand Sicilian baroque lace lattice combining dual-color beads, zero clues, and cutwork bridges.", "beads", True, {"A": "R", "B": "B", "C": "Y", "D": "W"}, 4, 5),
        (1020, "Gran Reticella Reale", "Master Venetian heirloom cutwork sampler uniting intricate linen bridges and gilded silk.", "classic", True, {"A": "R", "B": "B", "C": "Y", "D": "K"}, 4, 6),
    ],
    "hungary": [
        # (id, title, lore, kind, variegated, pal, target_diff, max_pins)
        (1101, "Kalocsai Tű", "Introductory Kalocsa border where antique brass pins mark crisp endpoints for paprika crimson silk.", "classic", False, {"A": "R", "B": "G", "C": "Y", "D": "K"}, 1, 2),
        (1102, "Bereg Kereszt", "Northeastern Bereg counted cross-stitch diamond segmented cleanly by twin brass tack pins.", "classic", False, {"A": "R", "B": "B", "C": "Y", "D": "K"}, 1, 2),
        (1103, "Rábaköz Csillag", "Western Hungarian folk star dividing crimson and indigo diagonals at balanced brass pins.", "classic", False, {"A": "R", "B": "B", "C": "G", "D": "Y"}, 2, 3),
        (1104, "Kalotaszeg Tükör", "Transylvanian-Hungarian Kalotaszeg mirror motif with symmetric brass pin split points.", "mirror", False, {"A": "R", "B": "K", "C": "Y", "D": "B"}, 2, 4),
        (1105, "Sárköz Szegély", "Danube Sárköz festive apron border anchored by four brass pins in wine, gold, and charcoal.", "classic", False, {"A": "W", "B": "K", "C": "Y", "D": "R"}, 2, 4),
        (1106, "Palóc Rombusz", "Northern highland Palóc linen diamond pairing forest green and scarlet split segments.", "classic", False, {"A": "R", "B": "G", "C": "K", "D": "Y"}, 2, 4),
        (1107, "Somogy Virág", "Transdanubian floral cross-stitch frame forcing exact thread stops at pinned intersections.", "classic", False, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 2, 4),
        (1108, "Kiskunság Csillag", "Great Plain shepherd star mirrored across twin needles with crisp brass tack pins.", "mirror", False, {"A": "B", "B": "R", "C": "Y", "D": "K"}, 2, 4),
        (1109, "Matyó Rózsa", "Iconic Mezőkövesd Matyó rose blending paprika red, charcoal, and variegated gold silk.", "classic", True, {"A": "R", "B": "K", "C": "Y", "D": "G"}, 3, 4),
        (1110, "Tiszai Fűzér", "Tisza riverfolk garland alternating pine green and crimson variegated splits at brass pins.", "classic", True, {"A": "G", "B": "R", "C": "Y", "D": "B"}, 3, 4),
        (1111, "Kalocsai Gyöngy", "Festive Kalocsa lattice combining golden bead crossings with brass pin split points.", "beads", False, {"A": "R", "B": "G", "C": "Y", "D": "B"}, 3, 4),
        (1112, "Mezőkövesdi Korona", "Ceremonial Matyó festive crown uniting crimson, cobalt, pine, and pinned split deduction.", "classic", True, {"A": "R", "B": "B", "C": "G", "D": "Y"}, 3, 5),
        (1113, "Buzsáki Rács", "Traditional Buzsák cross-stitch lattice pairing deep indigo and crimson with gold beads and pins.", "beads", False, {"A": "B", "B": "R", "C": "Y", "D": "K"}, 3, 4),
        (1114, "Hortobágyi Tükör", "Steppe heirloom medallion with twin-needle mirror symmetry and variegated pinned bands.", "mirror", True, {"A": "R", "B": "K", "C": "Y", "D": "G"}, 3, 4),
        (1115, "Eger Csillaga", "Baroque Eger textile star weaving gilded bead crossings alongside strict brass tack pins.", "beads", False, {"A": "W", "B": "B", "C": "Y", "D": "R"}, 3, 4),
        (1116, "Szegedi Paprika", "Rich southern Hungarian embroidery panel testing multi-segment variegated pin logic.", "classic", True, {"A": "R", "B": "G", "C": "Y", "D": "K"}, 3, 5),
        (1117, "Dunai Mozaik", "Dense Danube loom weave combining beaded crossings, variegated floss, and brass tack pins.", "beads", True, {"A": "B", "B": "R", "C": "Y", "D": "G"}, 4, 5),
        (1118, "Matyó Szőttes", "Heirloom Matyó tapestry demanding exact split planning across four festive folk dyes.", "classic", True, {"A": "K", "B": "R", "C": "Y", "D": "G"}, 4, 6),
        (1119, "Királyi Kalocsa", "Royal Kalocsa beadwork lattice with zero clues, variegated silk, and precision brass pins.", "beads", True, {"A": "R", "B": "B", "C": "G", "D": "Y"}, 4, 5),
        (1120, "Nagy Matyó Mester", "Grandmaster Hungarian celebration rosette uniting crimson, charcoal, emerald, and brass pins.", "classic", True, {"A": "R", "B": "K", "C": "G", "D": "Y"}, 4, 6),
    ],
    "master": [
        # (id, title, lore, kind, variegated, pal, target_diff, max_feat)
        (525, "Bridge & Pin Cipher", "Zero-clue grandmaster study uniting Venetian cutwork bridges with Hungarian brass tack pins.", "classic", False, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 4, 4),
        (526, "Loom of Openwork", "Variegated silk lattice where threads bridge drawn-thread eyelets yet halt cleanly at brass pins.", "classic", True, {"A": "R", "B": "K", "C": "Y", "D": "T"}, 4, 5),
        (527, "Gilded Ajur & Pins", "Interlaced beadwork combining Gold Beads, openwork linen bridges, and forced pin endpoints.", "beads", False, {"A": "B", "B": "R", "C": "B", "D": "R"}, 4, 4),
        (528, "Atelier Grand Finale", "Ultimate Folkstitch showcase weaving cutwork bridges, brass pins, and variegated silk without clues.", "classic", True, {"A": "W", "B": "B", "C": "Y", "D": "R"}, 4, 6),
    ],
}


# Compact introductory grids (5x5 / 6x6) for Italy #01..#02 and Hungary #01..#02 so Easy/Medium ramp is genuinely approachable!
INTRO_CUTWORK_GRIDS = [
    [
        "AAAAA",
        "A.B.A",
        "AB.BA",
        "A.B.A",
        "AAAAA",
    ],
    [
        ".AAAA.",
        "AA..AA",
        "A.BB.A",
        "A.BB.A",
        "AA..AA",
        ".AAAA.",
    ],
    [
        "AAAAAA",
        "A.BB.A",
        "AB..BA",
        "AB..BA",
        "A.BB.A",
        "AAAAAA",
    ],
    [
        ".AAAAA.",
        "AA.B.AA",
        "A.B.B.A",
        "AB...BA",
        "A.B.B.A",
        "AA.B.AA",
        ".AAAAA.",
    ],
]

INTRO_PIN_GRIDS = [
    [
        "AAAAA",
        "ABBBA",
        "ABCBA",
        "ABBBA",
        "AAAAA",
    ],
    [
        ".AAAA.",
        "AABBAA",
        "ABCCBA",
        "ABCCBA",
        "AABBAA",
        ".AAAA.",
    ],
    [
        "AAAAAA",
        "ABBBBA",
        "ABCCBA",
        "ABCCBA",
        "ABBBBA",
        "AAAAAA",
    ],
    [
        ".AAAAA.",
        "AABBBAA",
        "ABBCBBA",
        "ABCCCBA",
        "ABBCBBA",
        "AABBBAA",
        ".AAAAA.",
    ],
]


def generate_mechanic_entry(entry: tuple, collection: str, used_sigs: set[str], seed_idx: int) -> dict:
    lid, title, lore, kind, variegated, pal, target_diff, max_feat = entry
    chapter = NEW_CHAPTERS[collection][-1]
    use_cutwork = collection in ("italy", "master")
    use_pins = collection in ("hungary", "master")

    best_lv = None
    best_gap = 999.0

    # For Easy/Medium intro puzzles (target_diff <= 2, non-beads), try compact intro grids first!
    if target_diff <= 2 and kind != "beads" and not (use_cutwork and use_pins):
        intro_pool = INTRO_CUTWORK_GRIDS if use_cutwork else INTRO_PIN_GRIDS
        for g_off in range(len(intro_pool)):
            base_tpl = intro_pool[(seed_idx + g_off) % len(intro_pool)]
            for cm in [0, 1, 2, 3, 4, 6, 7, 12]:
                carved = carve_silhouette(base_tpl, cm, "C")
                uv = apply_palette(carved, pal)
                sig = silhouette_sig(uv)
                if sig in used_sigs:
                    continue
                for clue_cnt in (2, 1, 0):
                    lv = compile_mechanic_level(
                        lid=lid, collection=collection, chapter=chapter, title=title, lore=lore,
                        kind=kind, variegated=variegated, use_cutwork=use_cutwork, use_pins=use_pins,
                        uv=uv, clue_count=clue_cnt, max_holes=max_feat, max_pins=max_feat,
                    )
                    if lv is None:
                        continue
                    tier, score = compute_level_difficulty(lv)
                    if tier == target_diff:
                        lv["difficulty"] = tier
                        used_sigs.add(sig)
                        return lv
                    gap = abs(tier - target_diff) * 10.0 + (0.0 if tier >= target_diff else 5.0)
                    if gap < best_gap:
                        best_gap = gap
                        best_lv = (lv, tier, sig)

    if kind == "beads":
        bead_templates = [
            (7, 7, [0, 2, 4, 6], [0, 2, 4, 6], [(3, 3), (2, 1), (4, 5)], set()),
            (8, 8, [0, 2, 5, 7], [0, 2, 5, 7], [(3, 3), (4, 4), (2, 3), (5, 4)], set()),
            (9, 9, [0, 2, 4, 6, 8], [0, 2, 4, 6, 8], [(4, 4), (2, 3), (6, 5)], {(0, 0), (0, 8), (8, 0), (8, 8)}),
            (7, 9, [0, 2, 4, 6], [0, 2, 4, 6, 8], [(3, 4), (2, 3), (4, 5)], {(0, 0), (6, 8)}),
            (9, 7, [0, 2, 4, 6, 8], [0, 2, 4, 6], [(4, 3), (3, 2), (5, 4)], {(0, 6), (8, 0)}),
            (8, 9, [0, 2, 5, 7], [0, 2, 4, 6, 8], [(3, 4), (4, 4), (2, 3)], {(0, 8), (7, 0)}),
            (9, 8, [0, 2, 4, 6, 8], [0, 2, 5, 7], [(4, 3), (4, 4), (3, 2)], {(0, 0), (8, 7)}),
            (8, 10, [0, 2, 5, 7], [0, 2, 4, 7, 9], [(2, 3), (5, 6)], {(0, 0), (7, 9)}),
            (10, 8, [0, 2, 4, 7, 9], [0, 2, 5, 7], [(3, 2), (6, 5)], {(0, 7), (9, 0)}),
            (9, 10, [0, 2, 4, 6, 8], [0, 2, 5, 7, 9], [(4, 3), (4, 6)], {(0, 0), (0, 9), (8, 0), (8, 9)}),
            (10, 9, [0, 2, 5, 7, 9], [0, 2, 4, 6, 8], [(3, 4), (6, 4)], {(0, 0), (0, 8), (9, 0), (9, 8)}),
            (7, 10, [0, 2, 4, 6], [0, 3, 6, 9], [(2, 1), (4, 8)], {(0, 0), (6, 9)}),
            (10, 7, [0, 3, 6, 9], [0, 2, 4, 6], [(1, 2), (8, 4)], {(0, 6), (9, 0)}),
            (8, 8, [0, 1, 3, 5, 7], [0, 2, 4, 6, 7], [(4, 3), (3, 4), (1, 3)], {(0, 7), (7, 0)}),
            (9, 9, [1, 3, 5, 7], [0, 2, 4, 6, 8], [(0, 4), (8, 4), (4, 4), (3, 3)], {(1, 0), (7, 8)}),
            (10, 10, [0, 2, 4, 7, 9], [0, 2, 5, 7, 9], [(4, 5), (5, 4), (2, 3)], {(0, 0), (0, 9), (9, 0), (9, 9)}),
            (11, 11, [0, 2, 5, 8, 10], [0, 2, 5, 8, 10], [(5, 5), (2, 3), (8, 7)], {(0, 0), (0, 10), (10, 0), (10, 10)}),
        ]
        n_tpl = len(bead_templates)
        evals = 0
        for t_off in range(n_tpl):
            if evals >= 32 and best_lv is not None:
                break
            U, V, u_bars, v_bars, accents, base_cuts = bead_templates[(seed_idx + t_off) % n_tpl]
            for carve_mode in range(16):
                if evals >= 32 and best_lv is not None:
                    break
                extra_cuts = set(base_cuts)
                if carve_mode == 1: extra_cuts |= {(0, 0), (U - 1, V - 1)}
                elif carve_mode == 2: extra_cuts |= {(0, V - 1), (U - 1, 0)}
                elif carve_mode == 3: extra_cuts |= {(0, 0), (0, V - 1), (U - 1, 0), (U - 1, V - 1)}
                elif carve_mode == 4: extra_cuts |= {(0, V // 2), (U - 1, V // 2)}
                elif carve_mode == 5: extra_cuts |= {(U // 2, 0), (U // 2, V - 1)}
                elif carve_mode == 6: extra_cuts |= {(U // 2, V // 2)}
                elif carve_mode == 7: extra_cuts |= {(2, 2), (U - 3, V - 3)}
                elif carve_mode == 8: extra_cuts |= {(2, V - 3), (U - 3, 2)}
                elif carve_mode == 9: extra_cuts |= {(0, 2), (U - 1, V - 3)}
                elif carve_mode == 10: extra_cuts |= {(2, 0), (U - 3, V - 1)}
                elif carve_mode == 11: extra_cuts |= {(1, 2), (U - 2, V - 3)}
                elif carve_mode == 12: extra_cuts |= {(2, 1), (U - 3, V - 2)}
                elif carve_mode == 13: extra_cuts |= {(0, 0), (U // 2, V // 2), (U - 1, V - 1)}
                elif carve_mode == 14: extra_cuts |= {(0, V - 1), (U // 2, V // 2), (U - 1, 0)}
                elif carve_mode == 15: extra_cuts |= {(1, 1), (U - 2, V - 2), (U // 2, V // 2)}

                s_raw, b_raw = motif_lattice_weave(U, V, u_bars, v_bars, accents, extra_cuts)
                s_uv = apply_palette(s_raw, pal)
                b_uv = apply_palette(b_raw, pal)
                sig = silhouette_sig(s_uv)
                if sig in used_sigs:
                    continue
                clue_opts = (0,) if collection == "master" else ((0, 1) if target_diff >= 3 else (1, 2))
                for clue_cnt in clue_opts:
                    lv = compile_mechanic_level(
                        lid=lid, collection=collection, chapter=chapter, title=title, lore=lore,
                        kind="beads", variegated=variegated, use_cutwork=use_cutwork, use_pins=use_pins,
                        slash_uv=s_uv, bslash_uv=b_uv, clue_count=clue_cnt, max_holes=max_feat, max_pins=max_feat,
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
                    if evals >= 32:
                        break
    else:
        if kind == "mirror":
            variants = [3, 4, 5, 9, 10, 11, 14, 15]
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
            if evals >= 36 and best_lv is not None:
                break
            var_id = variants[(seed_idx + v_off) % nv]
            base_tpl = motif_stepped_medallion(var_id)
            for cm_off in range(len(carve_modes)):
                if evals >= 36 and best_lv is not None:
                    break
                cm = carve_modes[(seed_idx * 3 + cm_off) % len(carve_modes)]
                carved = carve_silhouette(base_tpl, cm, "C")
                # For cutwork + pins combos, also try carving an interior eyelet pair if needed
                carved_variants = [carved]
                if use_cutwork and kind != "mirror":
                    g2 = [list(r) for r in carved]
                    U2, V2 = len(g2), len(g2[0])
                    if U2 >= 7 and V2 >= 7:
                        g2[U2 // 2][V2 // 2] = "."
                        carved_variants.append(["".join(r) for r in g2])
                for cv_grid in carved_variants:
                    uv = apply_palette(cv_grid, pal)
                    sig = silhouette_sig(uv)
                    if sig in used_sigs:
                        continue
                    clue_opts = (0,) if collection == "master" else ((0, 1) if target_diff >= 3 else (2, 1, 0))
                    for clue_cnt in clue_opts:
                        lv = compile_mechanic_level(
                            lid=lid, collection=collection, chapter=chapter, title=title, lore=lore,
                            kind=kind, variegated=variegated, use_cutwork=use_cutwork, use_pins=use_pins,
                            uv=uv, clue_count=clue_cnt, max_holes=max_feat, max_pins=max_feat,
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
                        if evals >= 36:
                            break

    assert best_lv is not None, f"Failed to generate unique valid pattern for #{lid} {title}"
    lv, tier, sig = best_lv
    lv["difficulty"] = tier
    used_sigs.add(sig)
    return lv


def main() -> None:
    data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))

    # Idempotently strip any prior run's italy/hungary collections & new IDs
    base_cols = [c for c in data["collections"] if c["id"] not in ("italy", "hungary")]
    master_idx = next(i for i, c in enumerate(base_cols) if c["id"] == "master")
    data["collections"] = base_cols[:master_idx] + NEW_COLLECTIONS + base_cols[master_idx:]

    base_levels = [lv for lv in data["levels"] if lv["id"] not in NEW_IDS_SET]
    assert len(base_levels) == 220, f"Expected 220 base levels, found {len(base_levels)}"

    used_sigs = {silhouette_sig(lv["uv"]) for lv in base_levels}
    assert len(used_sigs) == 220, "Base 220 levels had duplicate silhouettes!"

    new_levels: list[dict] = []
    seed_idx = 100
    for cid, entries in NEW_MECHANIC_CATALOG.items():
        for entry in entries:
            lv = generate_mechanic_entry(entry, cid, used_sigs, seed_idx)
            new_levels.append(lv)
            seed_idx += 1

    assert len(new_levels) == 44, f"Expected 44 new levels, got {len(new_levels)}"

    # Rebuild levels grouped by collection order, sorting italy, hungary, and master strictly monotonically!
    by_col: dict[str, list[dict]] = {}
    for lv in base_levels + new_levels:
        by_col.setdefault(lv["collection"], []).append(lv)

    ordered_all: list[dict] = []
    for col in data["collections"]:
        cid = col["id"]
        cl = by_col[cid]
        if cid in ("italy", "hungary", "master"):
            scored = []
            for lv in cl:
                tier, score = compute_level_difficulty(lv)
                lv["difficulty"] = tier
                cell_cnt = sum(1 for row in lv["uv"] for ch in row if ch != ".")
                scored.append(((tier, score, cell_cnt, lv["id"]), lv))
            scored.sort(key=lambda x: x[0])
            cl = [x[1] for x in scored]
            chapters = NEW_CHAPTERS[cid]
            n = len(cl)
            k = len(chapters)
            for idx, lv in enumerate(cl):
                lv["chapter"] = chapters[min(k - 1, (idx * k) // n)]
                lv["num"] = idx + 1
            for a, b in zip(cl, cl[1:]):
                assert b["difficulty"] >= a["difficulty"], (
                    f"{cid} difficulty drop: #{a['num']}(d={a['difficulty']}) -> #{b['num']}(d={b['difficulty']})"
                )
        ordered_all.extend(cl)

    data["levels"] = ordered_all

    # Global uniqueness & invariants check across all 264 levels
    all_sigs = [silhouette_sig(lv["uv"]) for lv in data["levels"]]
    assert len(all_sigs) == 264 and len(set(all_sigs)) == 264, "Global silhouette uniqueness failed!"
    for lv in data["levels"]:
        non_knot_sols = [st for st in lv["solution_strokes"] if st["axis"] != "knot"]
        bkeys = {bobbin_key(st["color"], st["len"]) for st in non_knot_sols}
        assert len(bkeys) <= 7, f"Level {lv['id']} exceeds 7 bobbin groups ({len(bkeys)})"
        if lv["id"] in NEW_IDS_SET:
            for st in lv["solution_strokes"]:
                assert st["len"] >= 2 and st["axis"] != "knot", f"New level {lv['id']} has len=1/knot solution stroke!"

    LEVELS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"SUCCESS: Expanded to {len(data['levels'])} puzzles across {len(data['collections'])} collections!")
    for cid in ("italy", "hungary", "master"):
        cl = [lv for lv in data["levels"] if lv["collection"] == cid]
        diffs = Counter(lv["difficulty"] for lv in cl)
        drops = sum(1 for a, b in zip(cl, cl[1:]) if b["difficulty"] < a["difficulty"])
        cw_cnt = sum(1 for lv in cl if lv.get("cutwork"))
        pin_cnt = sum(1 for lv in cl if lv.get("pins"))
        print(f"  {cid:10s}: {len(cl):2d} lvls | diff={dict(sorted(diffs.items()))} | cutwork={cw_cnt} | pins={pin_cnt} | drops={drops}")


if __name__ == "__main__":
    main()
