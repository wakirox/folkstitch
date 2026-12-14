#!/usr/bin/env python3
"""Expand Folkstitch from 264 to 308 globally unique puzzles by adding Phase 2 signature mechanics
(Contrast Beads & Chalk Dye Dots) as two new World Collections plus 4 Grandmaster combination puzzles:
  - Scotland (20 puzzles, IDs 1201..1220): Contrast Beads (forced different colors at crossings)
  - Portugal (20 puzzles, IDs 1301..1320): Chalk Dye Dots (zero-clue Sudoku color propagation)
  - Master Loom (+4 puzzles, IDs 529..532): Expert multi-mechanic Grandmaster combinations

Every generated puzzle is verified with exact HoopBoard rules, rated by our MRV solver,
and sorted strictly monotonically with 0 difficulty drops.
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
    expand_symmetry,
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
from expand_to_264_mechanics import (  # noqa: E402
    choose_cutwork_holes,
    choose_pin_cells,
    classify_cells_bridged,
    has_bridge_jump,
    split_run_at_pins,
)

LEVELS_PATH = ROOT / "assets" / "data" / "levels.json"

NEW_IDS_SET = set(range(1201, 1221)) | set(range(1301, 1321)) | set(range(529, 533))

NEW_COLLECTIONS = [
    {
        "id": "scotland",
        "name": "Scotland",
        "craft": "Highland Tartan",
        "tagline": "Obsidian contrast beads, woven clan tartans & highland crossings",
        "accent": "#1E4D3B",
        "showcase_level_id": 1212,
    },
    {
        "id": "portugal",
        "name": "Portugal",
        "craft": "Azulejo & Viana",
        "tagline": "Chalk dye dots, Viana heart linen & cobalt Azulejo tiles",
        "accent": "#1B4E8A",
        "showcase_level_id": 1312,
    },
]

NEW_CHAPTERS = {
    "scotland": [
        "Highlands · Tartan Weave",
        "Isles · Clans & Loom",
    ],
    "portugal": [
        "Viana · Chalk Stencils",
        "Lisbon · Azulejo Tile",
    ],
    "master": [
        "Master I · Split & Color Logic",
        "Master II · Grandmaster Loom",
        "Master III · Variegated Floss",
    ],
}


def pick_chalk_dots(
    s_cells: dict[tuple[int, int], str],
    b_cells: dict[tuple[int, int], str],
    beads_set: set[tuple[int, int]],
    contrast_set: set[tuple[int, int]],
    knots: set[tuple[int, int]],
    pins_set: set[tuple[int, int]],
    sym: str,
    u_dim: int,
    max_chalk: int = 6,
) -> list[list]:
    """Select well-distributed single-color cells across all dye colors for Tailor's Chalk Dye Dots,
    avoiding beads, contrast beads, knots, and brass pins so visual readability stays crisp."""
    by_col: dict[str, list[tuple[int, int]]] = {}
    for p in sorted(s_cells.keys()):
        if s_cells[p] != b_cells[p]:
            continue
        if p in beads_set or p in contrast_set or p in knots or p in pins_set:
            continue
        by_col.setdefault(s_cells[p], []).append(p)
    if not by_col:
        return []

    picked: dict[tuple[int, int], str] = {}
    colors = sorted(by_col.keys())
    round_idx = 0
    while len(picked) < max_chalk and round_idx < 6:
        added_any = False
        for col in colors:
            if len(picked) >= max_chalk:
                break
            cands = by_col[col]
            if not cands:
                continue
            # Spread picks nicely across the motif (outer, middle, opposite flank)
            pick_i = (round_idx * max(1, len(cands) // 3) + round_idx) % len(cands)
            # Find first unpicked candidate starting at pick_i
            chosen = None
            for off in range(len(cands)):
                cand = cands[(pick_i + off) % len(cands)]
                if cand not in picked:
                    # Prefer spacing >= 2 away from already-picked chalk dots
                    if all(abs(cand[0] - q[0]) + abs(cand[1] - q[1]) >= 2 for q in picked):
                        chosen = cand
                        break
            if chosen is None:
                continue
            orbit = {chosen}
            if sym in ("mirror", "quad"):
                orbit.add((chosen[1], chosen[0]))
            if sym == "quad":
                orbit.add((u_dim - 1 - chosen[1], u_dim - 1 - chosen[0]))
                orbit.add((u_dim - 1 - chosen[0], u_dim - 1 - chosen[1]))
            if all(
                q in s_cells and s_cells[q] == col and b_cells[q] == col
                and q not in beads_set and q not in contrast_set and q not in knots and q not in pins_set
                for q in orbit
            ):
                if len(picked) + len(orbit - picked.keys()) <= max_chalk + 2:
                    for q in orbit:
                        picked[q] = col
                    added_any = True
        if not added_any:
            break
        round_idx += 1
    return sorted([[u, v, col] for (u, v), col in picked.items()])


def compile_phase2_level(
    *,
    lid: int,
    collection: str,
    chapter: str,
    title: str,
    lore: str,
    kind: str,
    variegated: bool,
    use_contrast: bool,
    use_gold_beads: bool,
    use_chalk: bool,
    use_cutwork: bool,
    use_pins: bool,
    uv: list[str] | None = None,
    slash_uv: list[str] | None = None,
    bslash_uv: list[str] | None = None,
    clue_count: int = 0,
    max_chalk: int = 6,
    max_holes: int = 4,
    max_pins: int = 4,
) -> dict | None:
    sym = "mirror" if kind == "mirror" else ("quad" if kind == "quad" else "none")
    if slash_uv is not None and bslash_uv is not None:
        U, V = len(slash_uv), len(slash_uv[0])
        s_cells = {(u, v): slash_uv[u][v] for u in range(U) for v in range(V) if slash_uv[u][v] != "."}
        b_cells = {(u, v): bslash_uv[u][v] for u in range(U) for v in range(V) if bslash_uv[u][v] != "."}
        if not s_cells or set(s_cells.keys()) != set(b_cells.keys()):
            return None
        diff_cells = sorted([(u, v) for (u, v) in s_cells if s_cells[(u, v)] != b_cells[(u, v)]])
        if not diff_cells:
            return None
        if use_contrast and use_gold_beads:
            # Split dual-color crossings cleanly between Contrast Beads and Gold Beads!
            contrast_beads = [[u, v] for i, (u, v) in enumerate(diff_cells) if i % 2 == 0]
            gold_beads = [[u, v] for i, (u, v) in enumerate(diff_cells) if i % 2 == 1]
            if not contrast_beads or not gold_beads:
                return None
        elif use_contrast:
            contrast_beads = [[u, v] for (u, v) in diff_cells]
            gold_beads = []
        else:
            contrast_beads = []
            gold_beads = [[u, v] for (u, v) in diff_cells]
        uv_out = slash_uv
    else:
        assert uv is not None
        U, V = len(uv), len(uv[0])
        s_cells = {(u, v): uv[u][v] for u in range(U) for v in range(V) if uv[u][v] != "."}
        if not s_cells:
            return None
        b_cells = dict(s_cells)
        contrast_beads = []
        gold_beads = []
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

    beads_set = {tuple(b) for b in gold_beads}
    contrast_set = {tuple(b) for b in contrast_beads}
    all_dual_set = beads_set | contrast_set

    cutwork_set: set[tuple[int, int]] = set()
    if use_cutwork:
        cutwork_set = choose_cutwork_holes(s_cells, U, V, sym, max_holes=max_holes)
        if not cutwork_set:
            return None

    try:
        active, filigree, knots = classify_cells_bridged(s_cells, b_cells, cutwork_set, variegated, U, V)
    except AssertionError:
        return None

    if use_cutwork:
        bridged_runs = [r for r in active if r["axis"] != "knot" and has_bridge_jump(r["cells"])]
        if len(bridged_runs) < 2:
            return None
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

    pin_set: set[tuple[int, int]] = set()
    if use_pins:
        pin_set = choose_pin_cells(active, all_dual_set, filigree, knots, sym, U, max_pins=max_pins)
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

    chalk_list: list[list] = []
    if use_chalk:
        chalk_list = pick_chalk_dots(s_cells, b_cells, beads_set, contrast_set, knots, pin_set, sym, U, max_chalk=max_chalk)
        if len(chalk_list) < 3:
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

    if use_cutwork:
        if sum(1 for r in solution if has_bridge_jump(r["cells"])) < 2:
            return None

    if pin_set:
        for r in clues + solution:
            expanded = expand_symmetry(r, sym, U) if sym != "none" else [r]
            for ex in expanded:
                if any(tuple(c) in pin_set for c in ex["cells"][1:-1]):
                    return None

    # Exact HoopBoard walk verification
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

    # Verify contrast_beads truly have different colors & chalk cells truly match color!
    for u, v in contrast_set:
        if s_cells[(u, v)] == b_cells[(u, v)]:
            return None
    for u, v, col in chalk_list:
        if s_cells[(u, v)] != col or b_cells[(u, v)] != col:
            return None

    has_var = any(len(r["color"]) > 1 for r in clues + solution)
    if variegated and not has_var:
        return None

    all_placed = list(clues)
    for sol in solution:
        all_placed.extend(expand_symmetry(sol, sym, U) if sym != "none" else [sol])
    try:
        verify_exact(title, s_cells, b_cells, all_placed, all_dual_set, filigree, knots, sym="none", n_dim=U)
    except AssertionError:
        return None

    if use_contrast and not use_chalk and not use_cutwork and not use_pins:
        mechanic = "contrast"
    elif use_chalk and not use_contrast and not use_cutwork and not use_pins:
        mechanic = "chalk"
    elif use_cutwork:
        mechanic = "cutwork"
    else:
        mechanic = "contrast"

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
        "beads": gold_beads,
        "contrast_beads": contrast_beads,
        "chalk": chalk_list,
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
# Curated heritage catalogs for Scotland (Contrast Beads), Portugal (Chalk Dots), & Master Loom
# ---------------------------------------------------------------------------

PHASE2_CATALOG = {
    "scotland": [
        # (id, title, lore, variegated, pal, target_diff)
        (1201, "Stewart Sett", "Introductory Highland tartan square where obsidian contrast beads require crimson and forest green to cross.", False, {"A": "R", "B": "G", "C": "R", "D": "G"}, 1),
        (1202, "Black Watch Check", "Classic dark navy and pine tartan weave introducing crisp two-color contrast crossings.", False, {"A": "B", "B": "G", "C": "B", "D": "G"}, 1),
        (1203, "Glen Coe Lattice", "Highland valley tartan pairing deep crimson warps with charcoal wefts across obsidian clasps.", False, {"A": "R", "B": "K", "C": "R", "D": "K"}, 2),
        (1204, "Skye Weave", "Isle of Skye woven check contrasting sea cobalt and warm heather gold at every crossing.", False, {"A": "B", "B": "Y", "C": "B", "D": "Y"}, 2),
        (1205, "Loch Lomond Plaid", "Lakeside plaid tartan balancing pine green, burgundy wine, and crisp contrast crossings.", False, {"A": "G", "B": "W", "C": "G", "D": "W"}, 2),
        (1206, "Cairngorm Check", "Mountain wool tartan intersecting ruby crimson, navy blue, and golden overchecks.", False, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 2),
        (1207, "Hebrides Loom", "Outer Hebrides tweed lattice weaving teal, charcoal, and rust across obsidian contrast beads.", False, {"A": "T", "B": "K", "C": "R", "D": "Y"}, 2),
        (1208, "Kintyre Tartan", "Peninsula heritage plaid forcing contrasting forest, navy, and gold crossing pairs.", False, {"A": "G", "B": "B", "C": "Y", "D": "R"}, 2),
        (1209, "Royal Highland", "Festive ceremonial tartan weaving scarlet, pine, and gold variegated bands through contrast beads.", True, {"A": "R", "B": "G", "C": "Y", "D": "B"}, 3),
        (1210, "Stirling Banner", "Historic Stirling wool weave locking deep indigo and madder crimson at silver-rimmed beads.", False, {"A": "B", "B": "R", "C": "Y", "D": "K"}, 3),
        (1211, "Orkney Sett", "Northern island tartan contrasting peat charcoal, sea teal, and sunlit ochre floss.", True, {"A": "K", "B": "T", "C": "Y", "D": "R"}, 3),
        (1212, "Clan Crest Loom", "Iconic Highland tartan centerpiece pairing crimson, forest green, cobalt, and obsidian beads.", False, {"A": "R", "B": "G", "C": "B", "D": "Y"}, 3),
        (1213, "Inverness Plaid", "Highland capital woven tartan testing four-dye contrast crossings across long diagonals.", True, {"A": "B", "B": "G", "C": "R", "D": "Y"}, 3),
        (1214, "Mull Weaver", "Isle of Mull heather tartan interlocking mulberry wine, emerald, and gilded checks.", False, {"A": "W", "B": "G", "C": "Y", "D": "B"}, 3),
        (1215, "Aberdeen Check", "Northeastern granite-and-crimson plaid with dense obsidian contrast bead matrices.", True, {"A": "K", "B": "R", "C": "Y", "D": "G"}, 3),
        (1216, "Eilean Donan", "Lochside fortress weave layering cobalt, scarlet, and pine across dual contrast rows.", False, {"A": "B", "B": "R", "C": "G", "D": "Y"}, 3),
        (1217, "Shetland Fair Loom", "Northern island grand lattice combining variegated yarn bands with zero-clue contrast logic.", True, {"A": "B", "B": "R", "C": "Y", "D": "T"}, 4),
        (1218, "Ben Nevis Tartan", "Lofty Highland master tartan demanding strict opposite-color deduction across nine bars.", False, {"A": "G", "B": "R", "C": "B", "D": "Y"}, 4),
        (1219, "Edinburgh Royal Sett", "Capital ceremonial tartan weaving four clan dyes through obsidian contrast beads without clues.", True, {"A": "R", "B": "B", "C": "G", "D": "Y"}, 4),
        (1220, "Grand Clan Tapestry", "Pinnacle Scottish heirloom tartan uniting scarlet, forest, indigo, and gold contrast weaves.", True, {"A": "R", "B": "G", "C": "B", "D": "Y"}, 4),
    ],
    "portugal": [
        # (id, title, lore, kind, variegated, pal, target_diff, max_chalk)
        (1301, "Coração de Viana", "Introductory Viana do Castelo linen motif where tailor's chalk dots guide crimson and cobalt dyes.", "classic", False, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 1, 4),
        (1302, "Estrela do Minho", "Northern Minho embroidery diamond solved by propagating color from four crisp chalk dots.", "classic", False, {"A": "B", "B": "R", "C": "Y", "D": "G"}, 1, 4),
        (1303, "Azulejo do Porto", "Classic Porto ceramic tile star anchored by cobalt blue and warm ochre chalk transfer marks.", "classic", False, {"A": "B", "B": "Y", "C": "T", "D": "R"}, 2, 5),
        (1304, "Espelho de Braga", "Symmetric Braga linen medallion mirroring chalk-anchored indigo and crimson threads.", "mirror", False, {"A": "B", "B": "R", "C": "Y", "D": "K"}, 2, 6),
        (1305, "Lenço de Namorados", "Traditional Minho sweetheart handkerchief diamond with ruby, pine, and gold chalk clues.", "classic", False, {"A": "R", "B": "G", "C": "Y", "D": "B"}, 2, 5),
        (1306, "Flor de Coimbra", "University-city glazed tile motif propagating turquoise, navy, and gold from chalk dots.", "classic", False, {"A": "B", "B": "T", "C": "Y", "D": "W"}, 2, 5),
        (1307, "Trama de Guimarães", "Historic northern linen weave solved purely by matching scattered tailor's chalk spots.", "classic", False, {"A": "R", "B": "K", "C": "Y", "D": "B"}, 2, 6),
        (1308, "Roseta de Aveiro", "Coastal Aveiro mirrored rosette combining twin needles with cobalt and saffron chalk anchors.", "mirror", False, {"A": "B", "B": "T", "C": "Y", "D": "R"}, 2, 6),
        (1309, "Tapete de Arraiolos", "Alentejo wool-stitch tapestry blending emerald, terracotta, and gold variegated floss via chalk dots.", "classic", True, {"A": "G", "B": "R", "C": "Y", "D": "B"}, 3, 6),
        (1310, "Renda de Bilros", "Vila do Conde lace-inspired geometric star guided by sparse indigo and crimson chalk spots.", "classic", True, {"A": "B", "B": "R", "C": "Y", "D": "T"}, 3, 6),
        (1311, "Azulejo de Sintra", "Palace tile lattice pairing golden bead crossings with cobalt and ochre chalk anchors.", "beads", False, {"A": "B", "B": "Y", "C": "T", "D": "R"}, 3, 6),
        (1312, "Estrela de Lisboa", "Iconic Lisbon glazed azulejo star propagating deep blue, turquoise, and gold without free strokes.", "classic", True, {"A": "B", "B": "T", "C": "Y", "D": "R"}, 3, 7),
        (1313, "Mosaico do Tejo", "Tagus riverfront tilework uniting beaded intersections and crimson-blue chalk transfer dots.", "beads", False, {"A": "B", "B": "R", "C": "Y", "D": "G"}, 3, 6),
        (1314, "Claustro de Belém", "Twin-needle mirrored Jerónimos cloister pattern anchored by gilded variegated chalk dots.", "mirror", True, {"A": "B", "B": "Y", "C": "R", "D": "T"}, 3, 6),
        (1315, "Jardim do Algarve", "Southern Algarve mosaic combining turquoise, ruby, and sunlit gold beads with chalk spots.", "beads", False, {"A": "T", "B": "R", "C": "Y", "D": "B"}, 3, 6),
        (1316, "Fado de Alfama", "Intricate Lisbon hillside rosette testing multi-band variegated deduction from chalk anchors.", "classic", True, {"A": "W", "B": "B", "C": "Y", "D": "R"}, 3, 7),
        (1317, "Azulejo Real", "Royal palace ceramic panel uniting dual-color beads, variegated silk, and chalk color anchors.", "beads", True, {"A": "B", "B": "R", "C": "Y", "D": "T"}, 4, 7),
        (1318, "Bordado da Madeira", "Refined Madeira island masterwork propagating four luminous dyes from minimal chalk dots.", "classic", True, {"A": "B", "B": "G", "C": "Y", "D": "R"}, 4, 8),
        (1319, "Palácio da Pena", "Colorful Sintra hilltop mosaic combining gold beads, variegated bands, and tailor's chalk.", "beads", True, {"A": "R", "B": "B", "C": "Y", "D": "G"}, 4, 7),
        (1320, "Grande Azulejo Lusitano", "Master Portuguese heirloom tile tapestry uniting cobalt, turquoise, crimson, and gold chalk logic.", "classic", True, {"A": "B", "B": "T", "C": "R", "D": "Y"}, 4, 8),
    ],
    "master": [
        # (id, title, lore, mode, variegated, pal)
        (529, "Tartan Chalk Cipher", "Zero-clue deduction uniting Scottish obsidian contrast beads with Portuguese tailor's chalk dots.", "contrast_chalk", False, {"A": "R", "B": "B", "C": "G", "D": "Y"}),
        (530, "Obsidian & Gold Weave", "Interlaced master lattice mixing permissive Gold Beads, strict Contrast Beads, and chalk anchors.", "gold_contrast_chalk", False, {"A": "B", "B": "R", "C": "Y", "D": "G"}),
        (531, "Azulejo Bridge & Pin", "Grand synthesis combining Venetian cutwork bridges, Hungarian brass pins, and chalk dye dots.", "cutwork_pins_chalk", True, {"A": "B", "B": "R", "C": "Y", "D": "T"}),
        (532, "Four-Craft Grandmaster", "Pinnacle Folkstitch triumph uniting cutwork bridges, brass pins, contrast beads, and chalk dots.", "all_four", False, {"A": "R", "B": "B", "C": "R", "D": "B"}),
    ],
}

INTRO_CHALK_GRIDS = [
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
        "AB..BA",
        "A.CC.A",
        "A.CC.A",
        "AB..BA",
        "AAAAAA",
    ],
    [
        ".AAAAA.",
        "AABBBAA",
        "AB.C.BA",
        "ABCCCBA",
        "AB.C.BA",
        "AABBBAA",
        ".AAAAA.",
    ],
]


def make_tartan_templates() -> list[tuple]:
    """Rich library of distinct tartan lattice specs from compact 5x5 up to grand 11x11."""
    return [
        # Compact 5x5 / 6x6 for Easy & Medium
        (5, 5, [0, 2, 4], [0, 2, 4], [], set()),
        (5, 6, [0, 2, 4], [0, 2, 5], [], set()),
        (6, 5, [0, 2, 5], [0, 2, 4], [], set()),
        (6, 6, [0, 2, 5], [0, 2, 5], [], set()),
        (6, 6, [0, 3, 5], [0, 2, 5], [(2, 3)], set()),
        (7, 6, [0, 2, 4, 6], [0, 2, 5], [], set()),
        (6, 7, [0, 2, 5], [0, 2, 4, 6], [], set()),
        # Medium & Hard 7x7 .. 9x9
        (7, 7, [0, 2, 4, 6], [0, 2, 4, 6], [(3, 3), (2, 1), (4, 5)], set()),
        (7, 8, [0, 2, 4, 6], [0, 2, 5, 7], [(3, 3), (2, 3)], set()),
        (8, 7, [0, 2, 5, 7], [0, 2, 4, 6], [(3, 3), (3, 2)], set()),
        (8, 8, [0, 2, 5, 7], [0, 2, 5, 7], [(3, 3), (4, 4), (2, 3)], set()),
        (8, 8, [0, 3, 5, 7], [0, 2, 4, 7], [(2, 3), (5, 4)], set()),
        (7, 9, [0, 2, 4, 6], [0, 2, 4, 6, 8], [(3, 4), (2, 3)], {(0, 0), (6, 8)}),
        (9, 7, [0, 2, 4, 6, 8], [0, 2, 4, 6], [(4, 3), (3, 2)], {(0, 6), (8, 0)}),
        (8, 9, [0, 2, 5, 7], [0, 2, 4, 6, 8], [(3, 4), (2, 3)], {(0, 8), (7, 0)}),
        (9, 8, [0, 2, 4, 6, 8], [0, 2, 5, 7], [(4, 3), (3, 2)], {(0, 0), (8, 7)}),
        (9, 9, [0, 2, 4, 6, 8], [0, 2, 4, 6, 8], [(4, 4), (2, 3), (6, 5)], {(0, 0), (0, 8), (8, 0), (8, 8)}),
        # Grand 8x10 .. 11x11 for Hard & Expert
        (8, 10, [0, 2, 5, 7], [0, 2, 4, 7, 9], [(2, 3), (5, 6)], {(0, 0), (7, 9)}),
        (10, 8, [0, 2, 4, 7, 9], [0, 2, 5, 7], [(3, 2), (6, 5)], {(0, 7), (9, 0)}),
        (9, 10, [0, 2, 4, 6, 8], [0, 2, 5, 7, 9], [(4, 3), (4, 6)], {(0, 0), (0, 9), (8, 0), (8, 9)}),
        (10, 9, [0, 2, 5, 7, 9], [0, 2, 4, 6, 8], [(3, 4), (6, 4)], {(0, 0), (0, 8), (9, 0), (9, 8)}),
        (7, 10, [0, 2, 4, 6], [0, 3, 6, 9], [(2, 1), (4, 8)], {(0, 0), (6, 9)}),
        (10, 7, [0, 3, 6, 9], [0, 2, 4, 6], [(1, 2), (8, 4)], {(0, 6), (9, 0)}),
        (10, 10, [0, 2, 4, 7, 9], [0, 2, 5, 7, 9], [(4, 5), (5, 4), (2, 3)], {(0, 0), (0, 9), (9, 0), (9, 9)}),
        (11, 11, [0, 2, 5, 8, 10], [0, 2, 5, 8, 10], [(5, 5), (2, 3), (8, 7)], {(0, 0), (0, 10), (10, 0), (10, 10)}),
    ]


def apply_lattice_carve(U: int, V: int, base_cuts: set, carve_mode: int) -> set:
    extra_cuts = set(base_cuts)
    if carve_mode == 1: extra_cuts |= {(0, 0), (U - 1, V - 1)}
    elif carve_mode == 2: extra_cuts |= {(0, V - 1), (U - 1, 0)}
    elif carve_mode == 3: extra_cuts |= {(0, 0), (0, V - 1), (U - 1, 0), (U - 1, V - 1)}
    elif carve_mode == 4: extra_cuts |= {(0, V // 2), (U - 1, V // 2)}
    elif carve_mode == 5: extra_cuts |= {(U // 2, 0), (U // 2, V - 1)}
    elif carve_mode == 6: extra_cuts |= {(U // 2, V // 2)}
    elif carve_mode == 7: extra_cuts |= {(0, 1), (U - 1, V - 2)}
    elif carve_mode == 8: extra_cuts |= {(1, 0), (U - 2, V - 1)}
    elif carve_mode == 9: extra_cuts |= {(0, 2), (U - 1, V - 3)}
    elif carve_mode == 10: extra_cuts |= {(2, 0), (U - 3, V - 1)}
    elif carve_mode == 11: extra_cuts |= {(0, 0), (0, 1), (U - 1, V - 1)}
    elif carve_mode == 12: extra_cuts |= {(0, V - 1), (1, V - 1), (U - 1, 0)}
    elif carve_mode == 13: extra_cuts |= {(0, 0), (U // 2, V // 2), (U - 1, V - 1)}
    elif carve_mode == 14: extra_cuts |= {(0, V - 1), (U // 2, V // 2), (U - 1, 0)}
    elif carve_mode == 15: extra_cuts |= {(1, 1), (U - 2, V - 2)}
    elif carve_mode == 16: extra_cuts |= {(0, 0)}
    elif carve_mode == 17: extra_cuts |= {(U - 1, 0)}
    elif carve_mode == 18: extra_cuts |= {(0, V - 1)}
    elif carve_mode == 19: extra_cuts |= {(U - 1, V - 1)}
    return extra_cuts


def generate_scotland_entry(entry: tuple, used_sigs: set[str], seed_idx: int) -> dict:
    lid, title, lore, variegated, pal, target_diff = entry
    chapter = NEW_CHAPTERS["scotland"][-1]
    templates = make_tartan_templates()
    if target_diff <= 1:
        ordered = sorted(templates, key=lambda x: x[0] * x[1])
    elif target_diff >= 4:
        ordered = sorted(templates, key=lambda x: -(x[0] * x[1]))
    else:
        ordered = templates[4:] + templates[:4]

    best_lv = None
    best_gap = 999.0
    evals = 0
    n_tpl = len(ordered)
    for t_off in range(n_tpl):
        if evals >= 32 and best_lv is not None:
            break
        U, V, u_bars, v_bars, accents, base_cuts = ordered[(seed_idx + t_off) % n_tpl]
        for cm in range(20):
            if evals >= 32 and best_lv is not None:
                break
            cuts = apply_lattice_carve(U, V, base_cuts, (seed_idx * 3 + cm) % 20)
            s_raw, b_raw = motif_lattice_weave(U, V, u_bars, v_bars, accents if variegated else [], cuts)
            s_uv = apply_palette(s_raw, pal)
            b_uv = apply_palette(b_raw, pal)
            sig = silhouette_sig(s_uv)
            if sig in used_sigs:
                continue
            clue_opts = (0,) if target_diff >= 4 else ((0, 1) if target_diff == 3 else (2, 1, 0))
            for cl in clue_opts:
                lv = compile_phase2_level(
                    lid=lid, collection="scotland", chapter=chapter, title=title, lore=lore,
                    kind="contrast", variegated=variegated,
                    use_contrast=True, use_gold_beads=False, use_chalk=False, use_cutwork=False, use_pins=False,
                    slash_uv=s_uv, bslash_uv=b_uv, clue_count=cl,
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
    assert best_lv is not None, f"Failed to generate Scotland #{lid} {title}"
    lv, tier, sig = best_lv
    lv["difficulty"] = tier
    used_sigs.add(sig)
    return lv


def generate_portugal_entry(entry: tuple, used_sigs: set[str], seed_idx: int) -> dict:
    lid, title, lore, kind, variegated, pal, target_diff, max_chalk = entry
    chapter = NEW_CHAPTERS["portugal"][-1]
    best_lv = None
    best_gap = 999.0

    # Compact intro grids for Easy/Medium Portugal
    if target_diff <= 2 and kind != "beads":
        for g_off in range(len(INTRO_CHALK_GRIDS)):
            base_tpl = INTRO_CHALK_GRIDS[(seed_idx + g_off) % len(INTRO_CHALK_GRIDS)]
            for cm in range(16):
                carved = carve_silhouette(base_tpl, cm, "C")
                uv = apply_palette(carved, pal)
                sig = silhouette_sig(uv)
                if sig in used_sigs:
                    continue
                lv = compile_phase2_level(
                    lid=lid, collection="portugal", chapter=chapter, title=title, lore=lore,
                    kind=kind, variegated=variegated,
                    use_contrast=False, use_gold_beads=False, use_chalk=True, use_cutwork=False, use_pins=False,
                    uv=uv, clue_count=0, max_chalk=max_chalk,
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
        templates = [t for t in make_tartan_templates() if t[0] >= 7 and t[1] >= 7]
        n_tpl = len(templates)
        evals = 0
        for t_off in range(n_tpl):
            if evals >= 32 and best_lv is not None:
                break
            U, V, u_bars, v_bars, accents, base_cuts = templates[(seed_idx + t_off) % n_tpl]
            for cm in range(20):
                if evals >= 32 and best_lv is not None:
                    break
                cuts = apply_lattice_carve(U, V, base_cuts, (seed_idx * 5 + cm) % 20)
                s_raw, b_raw = motif_lattice_weave(U, V, u_bars, v_bars, accents, cuts)
                s_uv = apply_palette(s_raw, pal)
                b_uv = apply_palette(b_raw, pal)
                sig = silhouette_sig(s_uv)
                if sig in used_sigs:
                    continue
                lv = compile_phase2_level(
                    lid=lid, collection="portugal", chapter=chapter, title=title, lore=lore,
                    kind="beads", variegated=variegated,
                    use_contrast=False, use_gold_beads=True, use_chalk=True, use_cutwork=False, use_pins=False,
                    slash_uv=s_uv, bslash_uv=b_uv, clue_count=0, max_chalk=max_chalk,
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
            variants = [9, 14, 4, 11, 12, 13, 5, 7, 3, 6, 8, 10, 1, 2, 0, 15] if target_diff >= 4 else list(range(16))
            carve_modes = list(range(16))
        nv = len(variants)
        evals = 0
        for v_off in range(nv):
            if evals >= 36 and best_lv is not None:
                break
            base_tpl = motif_stepped_medallion(variants[(seed_idx + v_off) % nv])
            for cm_off in range(len(carve_modes)):
                if evals >= 36 and best_lv is not None:
                    break
                cm = carve_modes[(seed_idx * 3 + cm_off) % len(carve_modes)]
                carved = carve_silhouette(base_tpl, cm, "C")
                # Also try subtle 2-cell corner notch for fresh silhouette uniqueness if base is taken
                candidates_uv = [apply_palette(carved, pal)]
                if kind != "mirror":
                    g2 = [list(r) for r in carved]
                    if len(g2) >= 7 and len(g2[0]) >= 7:
                        g2[0][len(g2[0]) // 2] = "."
                        g2[len(g2) - 1][1] = "."
                        candidates_uv.append(apply_palette(["".join(r) for r in g2], pal))
                for uv in candidates_uv:
                    sig = silhouette_sig(uv)
                    if sig in used_sigs:
                        continue
                    lv = compile_phase2_level(
                        lid=lid, collection="portugal", chapter=chapter, title=title, lore=lore,
                        kind=kind, variegated=variegated,
                        use_contrast=False, use_gold_beads=False, use_chalk=True, use_cutwork=False, use_pins=False,
                        uv=uv, clue_count=0, max_chalk=max_chalk,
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
    assert best_lv is not None, f"Failed to generate Portugal #{lid} {title}"
    lv, tier, sig = best_lv
    lv["difficulty"] = tier
    used_sigs.add(sig)
    return lv


def generate_master_combo(entry: tuple, used_sigs: set[str], seed_idx: int) -> dict:
    lid, title, lore, mode, variegated, pal = entry
    chapter = NEW_CHAPTERS["master"][-1]
    use_contrast = mode in ("contrast_chalk", "gold_contrast_chalk", "all_four")
    use_gold = mode in ("gold_contrast_chalk",)
    use_chalk = True
    use_cutwork = mode in ("cutwork_pins_chalk", "all_four")
    use_pins = mode in ("cutwork_pins_chalk", "all_four")

    best_lv = None
    best_gap = 999.0
    if use_contrast:
        templates = [t for t in make_tartan_templates() if t[0] >= 8 and t[1] >= 8]
        for t_off in range(len(templates)):
            U, V, u_bars, v_bars, accents, base_cuts = templates[(seed_idx + t_off) % len(templates)]
            for cm in range(20):
                cuts = apply_lattice_carve(U, V, base_cuts, (seed_idx * 7 + cm) % 20)
                if use_cutwork:
                    # Carve an extra interior lattice crossing so cutwork bridge jumps across it!
                    cuts = cuts | {(u_bars[1], v_bars[1]), (u_bars[-2], v_bars[-2])}
                s_raw, b_raw = motif_lattice_weave(U, V, u_bars, v_bars, accents if variegated else [], cuts)
                s_uv = apply_palette(s_raw, pal)
                b_uv = apply_palette(b_raw, pal)
                sig = silhouette_sig(s_uv)
                if sig in used_sigs:
                    continue
                lv = compile_phase2_level(
                    lid=lid, collection="master", chapter=chapter, title=title, lore=lore,
                    kind="contrast", variegated=variegated,
                    use_contrast=use_contrast, use_gold_beads=use_gold, use_chalk=use_chalk,
                    use_cutwork=use_cutwork, use_pins=use_pins,
                    slash_uv=s_uv, bslash_uv=b_uv, clue_count=0, max_chalk=5, max_holes=4, max_pins=4,
                )
                if lv is None:
                    continue
                tier, score = compute_level_difficulty(lv)
                if tier == 4:
                    lv["difficulty"] = tier
                    used_sigs.add(sig)
                    return lv
                gap = abs(tier - 4) * 10.0
                if gap < best_gap:
                    best_gap = gap
                    best_lv = (lv, tier, sig)
    else:
        for v_off in [9, 14, 4, 11, 12, 13, 5, 7, 3, 6, 8, 10]:
            base_tpl = motif_stepped_medallion(v_off)
            for cm in range(16):
                carved = carve_silhouette(base_tpl, cm, "C")
                g2 = [list(r) for r in carved]
                U2, V2 = len(g2), len(g2[0])
                g2[U2 // 2][V2 // 2] = "."
                g2[0][1] = "."
                uv = apply_palette(["".join(r) for r in g2], pal)
                sig = silhouette_sig(uv)
                if sig in used_sigs:
                    continue
                lv = compile_phase2_level(
                    lid=lid, collection="master", chapter=chapter, title=title, lore=lore,
                    kind="classic", variegated=variegated,
                    use_contrast=False, use_gold_beads=False, use_chalk=True,
                    use_cutwork=True, use_pins=True,
                    uv=uv, clue_count=0, max_chalk=6, max_holes=4, max_pins=4,
                )
                if lv is None:
                    continue
                tier, score = compute_level_difficulty(lv)
                if tier == 4:
                    lv["difficulty"] = tier
                    used_sigs.add(sig)
                    return lv
                gap = abs(tier - 4) * 10.0
                if gap < best_gap:
                    best_gap = gap
                    best_lv = (lv, tier, sig)

    assert best_lv is not None, f"Failed to generate Master combo #{lid} {title}"
    lv, tier, sig = best_lv
    lv["difficulty"] = tier
    used_sigs.add(sig)
    return lv


def main() -> None:
    data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))

    # Idempotently insert scotland & portugal right before master
    base_cols = [c for c in data["collections"] if c["id"] not in ("scotland", "portugal")]
    master_idx = next(i for i, c in enumerate(base_cols) if c["id"] == "master")
    data["collections"] = base_cols[:master_idx] + NEW_COLLECTIONS + base_cols[master_idx:]

    base_levels = [lv for lv in data["levels"] if lv["id"] not in NEW_IDS_SET]
    assert len(base_levels) == 264, f"Expected 264 base levels, found {len(base_levels)}"

    used_sigs = {silhouette_sig(lv["uv"]) for lv in base_levels}
    assert len(used_sigs) == 264, "Base 264 levels had duplicate silhouettes!"

    new_levels: list[dict] = []
    seed_idx = 200
    for entry in PHASE2_CATALOG["scotland"]:
        new_levels.append(generate_scotland_entry(entry, used_sigs, seed_idx))
        seed_idx += 1
    for entry in PHASE2_CATALOG["portugal"]:
        new_levels.append(generate_portugal_entry(entry, used_sigs, seed_idx))
        seed_idx += 1
    for entry in PHASE2_CATALOG["master"]:
        new_levels.append(generate_master_combo(entry, used_sigs, seed_idx))
        seed_idx += 1

    assert len(new_levels) == 44, f"Expected 44 new levels, got {len(new_levels)}"

    by_col: dict[str, list[dict]] = {}
    for lv in base_levels + new_levels:
        by_col.setdefault(lv["collection"], []).append(lv)

    ordered_all: list[dict] = []
    for col in data["collections"]:
        cid = col["id"]
        cl = by_col[cid]
        if cid in ("scotland", "portugal", "master"):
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

    all_sigs = [silhouette_sig(lv["uv"]) for lv in data["levels"]]
    assert len(all_sigs) == 308 and len(set(all_sigs)) == 308, "Global silhouette uniqueness failed!"
    for lv in data["levels"]:
        non_knot_sols = [st for st in lv["solution_strokes"] if st["axis"] != "knot"]
        bkeys = {bobbin_key(st["color"], st["len"]) for st in non_knot_sols}
        assert len(bkeys) <= 7, f"Level {lv['id']} exceeds 7 bobbin groups ({len(bkeys)})"
        if lv["id"] in NEW_IDS_SET:
            for st in lv["solution_strokes"]:
                assert st["len"] >= 2 and st["axis"] != "knot", f"New level {lv['id']} has len=1/knot stroke!"

    LEVELS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"SUCCESS: Expanded to {len(data['levels'])} puzzles across {len(data['collections'])} collections!")
    for cid in ("scotland", "portugal", "master"):
        cl = [lv for lv in data["levels"] if lv["collection"] == cid]
        diffs = Counter(lv["difficulty"] for lv in cl)
        drops = sum(1 for a, b in zip(cl, cl[1:]) if b["difficulty"] < a["difficulty"])
        cb_cnt = sum(1 for lv in cl if lv.get("contrast_beads"))
        ch_cnt = sum(1 for lv in cl if lv.get("chalk"))
        print(f"  {cid:10s}: {len(cl):2d} lvls | diff={dict(sorted(diffs.items()))} | contrast={cb_cnt} | chalk={ch_cnt} | drops={drops}")


if __name__ == "__main__":
    main()
