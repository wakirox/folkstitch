#!/usr/bin/env python3
"""
Expands Half-Stitch from 69 verified patterns to 128 globally unique patterns across 10 collections:
  - Romania (30 -> 32, +2: #31 Calea Rătăcită in Ch III, #32 Luceafărul de Muscel in Ch IV)
  - Japan (6 -> 10, +4: #107..#110)
  - Norway (6 -> 10, +4: #207..#210)
  - Mexico (6 -> 10, +4: #307..#310)
  - Morocco (6 -> 10, +4: #407..#410)
  - Ukraine (NEW, 10: #601..#610)
  - Peru (NEW, 10: #701..#710)
  - Greece (NEW, 10: #801..#810)
  - India (NEW, 10: #901..#910)
  - Master Loom (15 -> 16, +1: #516 Grandmaster Spectrum)

Preserves all 69 existing levels and IDs intact (saving player progress compatibility),
compiles all 59 new patterns with exact HoopBoard.gd occupancy + symmetry + variegated rules,
and asserts:
  - 128 total levels across 10 collections
  - 128 / 128 globally unique silhouettes
  - <= 7 canonical bobbin groups per level
  - 100% exact coverage, zero clashes, strict mirror/quad symmetry
  - Zero em-dashes and zero banned folklore/trademark terms.
"""

import json
from collections import Counter
from pathlib import Path

LEVELS_PATH = str(Path(__file__).resolve().parent.parent / "assets" / "data" / "levels.json")


def simplify_color(seq: str) -> str:
    return seq[0] if len(set(seq)) == 1 else seq


def canon_bobbin_color(col: str) -> str:
    if len(col) <= 1:
        return col
    rev = col[::-1]
    return rev if rev < col else col


def bobbin_key(col: str, length: int) -> str:
    return f"{canon_bobbin_color(col)}:{length}"


def color_at(col: str, idx: int) -> str:
    if len(col) <= 1:
        return col
    return col[idx] if 0 <= idx < len(col) else col[0]


def stroke_canon_key(axis: str, cells) -> tuple:
    return (axis, tuple(sorted((c[0], c[1]) for c in cells)))


def extract_runs(cells: dict, axis: str, variegated: bool):
    du, dv = (1, 0) if axis == "slash" else (0, 1)
    vis, runs = set(), []
    for (u, v) in sorted(cells):
        if (u, v) in vis:
            continue
        col = cells[(u, v)]
        su, sv = u, v
        while (su - du, sv - dv) in cells and (variegated or cells[(su - du, sv - dv)] == col):
            su -= du
            sv -= dv
        seg = []
        seq = []
        cu, cv = su, sv
        while (cu, cv) in cells and (variegated or cells[(cu, cv)] == col):
            vis.add((cu, cv))
            seg.append([cu, cv])
            seq.append(cells[(cu, cv)])
            cu += du
            cv += dv
        run_col = simplify_color("".join(seq))
        runs.append({"axis": axis, "color": run_col, "len": len(seg), "cells": seg})
    return runs


def classify_cells(s_cells: dict, b_cells: dict, variegated: bool):
    raw_s = extract_runs(s_cells, "slash", variegated)
    raw_b = extract_runs(b_cells, "bslash", variegated)

    len_s, len_b = {}, {}
    for r in raw_s:
        for u, v in r["cells"]:
            len_s[(u, v)] = r["len"]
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

    s_keep = [r for r in raw_s if r["len"] >= 2]
    b_keep = [r for r in raw_b if r["len"] >= 2]
    k_runs = [{"axis": "knot", "color": s_cells[p], "len": 1, "cells": [[p[0], p[1]]]} for p in sorted(knots)]

    active = []
    for i in range(max(len(s_keep), len(b_keep))):
        if i < len(s_keep):
            active.append(s_keep[i])
        if i < len(b_keep):
            active.append(b_keep[i])
    active.extend(k_runs)
    return active, filigree, knots


def expand_symmetry(stroke: dict, sym: str, n_dim: int):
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
        add_u(flip_ax, [[n_dim - 1 - c[1], n_dim - 1 - c[0]] for c in cs])
        add_u(ax, [[n_dim - 1 - c[0], n_dim - 1 - c[1]] for c in cs])
    return out


def verify_exact(title, s_cells, b_cells, placed_strokes, beads, filigree, knots, sym="none", n_dim=0):
    cov_s, cov_b = {}, {}
    for st in placed_strokes:
        expanded = expand_symmetry(st, sym, n_dim) if sym != "none" else [st]
        for run in expanded:
            ax = run["axis"]
            col = run["color"]
            if ax == "knot":
                assert len(run["cells"]) == 1, f"{title}: knot must be len 1"
                u, v = run["cells"][0]
                assert (u, v) in knots, f"{title}: knot on non-knot cell ({u},{v})"
                assert (u, v) not in cov_s and (u, v) not in cov_b, f"{title}: knot overlap at ({u},{v})"
                c0 = color_at(col, 0)
                cov_s[(u, v)] = c0
                cov_b[(u, v)] = c0
            else:
                other = "bslash" if ax == "slash" else "slash"
                target = cov_s if ax == "slash" else cov_b
                other_target = cov_b if ax == "slash" else cov_s
                for idx, (u, v) in enumerate(run["cells"]):
                    c_i = color_at(col, idx)
                    assert (u, v) not in knots, f"{title}: line run hits knot ({u},{v})"
                    assert filigree.get((u, v)) != ax, f"{title}: manual run hits filigree auto-axis at ({u},{v})"
                    assert (u, v) not in target, f"{title}: overlap at ({u},{v}) {ax}"
                    target[(u, v)] = c_i
                    if filigree.get((u, v)) == other:
                        assert (u, v) not in other_target, f"{title}: filigree overlap at ({u},{v})"
                        other_target[(u, v)] = c_i

    assert cov_s == s_cells, f"{title}: Slash mismatch! diff={set(cov_s.items()) ^ set(s_cells.items())}"
    assert cov_b == b_cells, f"{title}: Bslash mismatch! diff={set(cov_b.items()) ^ set(b_cells.items())}"
    for p in cov_s:
        if cov_s[p] != cov_b[p]:
            assert p in beads, f"{title}: Unexpected color clash at {p}: {cov_s[p]} vs {cov_b[p]}"


def compile_spec(spec: dict) -> dict:
    kind = spec["kind"]  # classic, beads, mirror, quad
    variegated = bool(spec.get("variegated", False))
    sym = "mirror" if kind == "mirror" else ("quad" if kind == "quad" else "none")

    if kind == "beads":
        s_uv = spec["slash_uv"]
        b_uv = spec["bslash_uv"]
        U, V = len(s_uv), len(s_uv[0])
        assert len(b_uv) == U and all(len(r) == V for r in b_uv), f"{spec['title']}: bead dims mismatch"
        assert all(len(r) == V for r in s_uv), f"{spec['title']}: slash_uv ragged"
        s_cells = {(u, v): s_uv[u][v] for u in range(U) for v in range(V) if s_uv[u][v] != "."}
        b_cells = {(u, v): b_uv[u][v] for u in range(U) for v in range(V) if b_uv[u][v] != "."}
        assert set(s_cells.keys()) == set(b_cells.keys()), f"{spec['title']}: bead silhouette mismatch"
        uv = s_uv
        beads = sorted([[u, v] for (u, v) in s_cells if s_cells[(u, v)] != b_cells[(u, v)]])
        assert len(beads) > 0, f"{spec['title']}: bead level needs >= 1 bead"
    else:
        uv = spec["uv"]
        U, V = len(uv), len(uv[0])
        assert all(len(r) == V for r in uv), f"{spec['title']}: uv ragged"
        s_cells = {(u, v): uv[u][v] for u in range(U) for v in range(V) if uv[u][v] != "."}
        b_cells = dict(s_cells)
        beads = []

    if sym in ("mirror", "quad"):
        assert U == V, f"{spec['title']}: symmetric level must be square ({U}x{V})"
        for u in range(U):
            for v in range(V):
                assert s_cells.get((u, v)) == s_cells.get((v, u)), f"{spec['title']}: mirror fail ({u},{v})"
                if sym == "quad":
                    assert s_cells.get((u, v)) == s_cells.get((U - 1 - u, V - 1 - v)), f"{spec['title']}: quad fail ({u},{v})"

    active, filigree, knots = classify_cells(s_cells, b_cells, variegated)

    if sym in ("mirror", "quad"):
        # Deduplicate into symmetry orbits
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

    splits = spec.get("splits", {})
    clue_set = set(spec.get("clues", []))
    solution, clues = [], []

    for run in active_list:
        su, sv = run["cells"][0]
        k = f"{run['axis']}:{su}:{sv}"
        if k in splits:
            lens = splits[k]
            assert sum(lens) == len(run["cells"]), f"{spec['title']}: split mismatch on {k} ({len(run['cells'])} vs {lens})"
            pos = 0
            for L in lens:
                assert L >= 2, f"{spec['title']}: split piece must be >= 2"
                sub_cells = run["cells"][pos:pos + L]
                sub_col = simplify_color("".join(color_at(run["color"], pos + i) for i in range(L)))
                solution.append({"axis": run["axis"], "color": sub_col, "len": L, "cells": sub_cells})
                pos += L
        elif k in clue_set:
            if sym in ("mirror", "quad"):
                clues.extend(expand_symmetry(run, sym, U))
            else:
                clues.append(run)
        else:
            solution.append(run)

    avail = [f"{r['axis']}:{r['cells'][0][0]}:{r['cells'][0][1]}" for r in active_list]
    matched_clues = sum(1 for r in active_list if f"{r['axis']}:{r['cells'][0][0]}:{r['cells'][0][1]}" in clue_set)
    assert matched_clues == len(clue_set), f"{spec['title']}: clues mismatch {matched_clues} vs {len(clue_set)} (avail: {avail})"

    # Note: clues are already symmetry-expanded for HoopBoard.gd; expand only solution strokes in verify_exact
    all_placed = []
    for cl in clues:
        all_placed.append(cl)
    for sol in solution:
        all_placed.extend(expand_symmetry(sol, sym, U) if sym != "none" else [sol])
    verify_exact(spec["title"], s_cells, b_cells, all_placed, {tuple(b) for b in beads}, filigree, knots, sym="none", n_dim=U)

    has_var = any(len(r["color"]) > 1 for r in clues + solution)
    if variegated:
        assert has_var, f"{spec['title']}: marked variegated=True but no multi-color stroke was produced!"

    bkeys = {bobbin_key(r["color"], r["len"]) for r in solution}
    assert len(bkeys) <= 7, f"{spec['title']}: too many bobbin groups ({len(bkeys)} > 7): {sorted(bkeys)}"

    mechanic = "variegated" if (has_var and kind == "classic") else kind
    if has_var and kind in ("beads", "mirror", "quad"):
        mechanic = kind  # PlayView & GalleryView check both mechanic and has_variegated!

    return {
        "id": spec["id"],
        "collection": spec["collection"],
        "chapter": spec["chapter"],
        "mechanic": mechanic,
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "lore": spec["lore"],
        "U": U,
        "V": V,
        "uv": uv,
        "beads": beads,
        "filigree": [[u, v, ax] for (u, v), ax in sorted(filigree.items())],
        "knots": [[u, v] for (u, v) in sorted(knots)],
        "mirror": sym in ("mirror", "quad"),
        "symmetry": sym,
        "has_variegated": has_var,
        "clue_strokes": clues,
        "solution_strokes": solution,
    }


# Chapter constants matching existing & new collections
RO_CH3 = "Chapter III · Oltenia & Vrancea"
RO_CH4 = "Chapter IV · Argeș & Muscel"
JP_CH1 = "Tsugaru · Kogin & Sashiko"
JP_CH2 = "Kyoto · Classical Wagara"
NO_CH1 = "Fjord & Valley · Bunad"
NO_CH2 = "Hardanger & Selbu · Stars"
MX_CH1 = "Sierra Madre · Folk Craft"
MX_CH2 = "Mazahua & Wixárika"
MA_CH1 = "Atlas · Amazigh & Fez"
MA_CH2 = "Medina · Zellij Stars"
MS_CH3 = "Master III · Variegated Floss"

UA_CH1 = "Podillia · Red & Black"
UA_CH2 = "Carpathians · Hutsul Loom"
PE_CH1 = "Sacred Valley · Chinchero"
PE_CH2 = "Lake Titicaca · Taquile"
GR_CH1 = "Cyclades · Aegean Blue"
GR_CH2 = "Epirus & Crete · Heritage"
IN_CH1 = "Punjab · Phulkari Silk"
IN_CH2 = "Kutch · Suf & Bagh"

NEW_COLLECTIONS = [
    {
        "id": "ukraine",
        "name": "Ukraine",
        "craft": "Vyshyvanka",
        "tagline": "Podillia & Hutsul cross-stitch stars, viburnum & runes",
        "accent": "#8E1B2C",
        "showcase_level_id": 610,
    },
    {
        "id": "peru",
        "name": "Peru",
        "craft": "Andean Textiles",
        "tagline": "Chinchero & Taquile stepped diamonds, chakana & peaks",
        "accent": "#9C4312",
        "showcase_level_id": 710,
    },
    {
        "id": "greece",
        "name": "Greece",
        "craft": "Aegean Cross-Stitch",
        "tagline": "Cycladic meander keys, Skyros stars & Epirus silk",
        "accent": "#1C6294",
        "showcase_level_id": 810,
    },
    {
        "id": "india",
        "name": "India",
        "craft": "Phulkari & Kutch",
        "tagline": "Punjabi Phulkari silk diamonds, Bagh gardens & Kutch stars",
        "accent": "#7C2959",
        "showcase_level_id": 910,
    },
]

# ==============================================================================
# 59 NEW GLOBALLY UNIQUE, CULTURALLY AUTHENTIC FOLK PATTERNS
# ==============================================================================
NEW_SPECS = [
    # --------------------------------------------------------------------------
    # ROMANIA (+2 -> 32 total: 8 + 8 + 8 + 8)
    # --------------------------------------------------------------------------
    {
        "kind": "beads", "variegated": True, "id": 31, "collection": "romania", "chapter": RO_CH3,
        "title": "Calea Rătăcită",
        "subtitle": "Variegated crimson-gold threads cross over beads along the winding path.",
        "lore": "Calea Rătăcită: the traditional Oltenian meander symbolizing life's twists.",
        "slash_uv": [
            "RRRR..",
            "RRYY..",
            "..YYKK",
            "..RRKK",
            "RRRR..",
            "RRKK..",
        ],
        "bslash_uv": [
            "RRKK..",
            "RRKK..",
            "..YYKK",
            "..YYKK",
            "RRYY..",
            "RRYY..",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "quad", "variegated": True, "id": 32, "collection": "romania", "chapter": RO_CH4,
        "title": "Luceafăr Muscel",
        "subtitle": "4-Way Mirror with variegated wine, gold, and pine evening-star rays!",
        "lore": "Muscel evening star: festive mulberry and gold silk stitched on holiday shirts.",
        "uv": [
            "...WWW...",
            "..WWYWW..",
            ".WW.Y.WW.",
            "WW.GYG.WW",
            "WYYYGYGYW"[:0] or "WYYYGYYYW",
            "WW.GYG.WW",
            ".WW.Y.WW.",
            "..WWYWW..",
            "...WWW...",
        ][:0] or [
            "...WWW...",
            "..WWYWW..",
            ".WW.Y.WW.",
            "WW.GG.GWW"[:0] or "WW.GGG.WW",
            "WYYGYGYYW",
            "WW.GGG.WW",
            ".WW.Y.WW.",
            "..WWYWW..",
            "...WWW...",
        ],
        "clues": ["bslash:0:3"],
    },

    # --------------------------------------------------------------------------
    # JAPAN (+4 -> 10 total: 5 + 5)
    # --------------------------------------------------------------------------
    {
        "kind": "classic", "variegated": True, "id": 107, "collection": "japan", "chapter": JP_CH1,
        "title": "Sayagata",
        "subtitle": "Interlocking Edo fretwork in variegated indigo and turquoise thread.",
        "lore": "Sayagata: continuous key-fret wagara symbolizing lasting peace and longevity.",
        "uv": [
            "BBBB..",
            "B..B..",
            "B.TTTT",
            "BBBB.T",
            "..T..T",
            "..TTTT",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "mirror", "variegated": False, "id": 108, "collection": "japan", "chapter": JP_CH1,
        "title": "Yagasuri",
        "subtitle": "Twin needles stitch crisp arrow-feather plumes in indigo and crimson.",
        "lore": "Yagasuri: classic arrow-feather textile motif worn for good fortune.",
        "uv": [
            "BBB....",
            "BBBB...",
            "BB.BB..",
            ".BBBB..",
            "..BB.RR",
            "....RRR",
            "....RRR",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "beads", "variegated": True, "id": 109, "collection": "japan", "chapter": JP_CH2,
        "title": "Seigaiha",
        "subtitle": "Variegated indigo-turquoise waves crest across gilded bead arcs.",
        "lore": "Seigaiha: layered blue ocean waves wishing calm seas and good fortune.",
        "slash_uv": [
            ".BBB...",
            "BTTTB..",
            "TTYYTT.",
            ".TTYYTT",
            "..BTTTB",
            "...BBB.",
        ],
        "bslash_uv": [
            ".BBB...",
            "BBBBB..",
            "TTTTTT.",
            ".TTTTTT",
            "..BBBBB",
            "...BBB.",
        ],
        "clues": ["bslash:0:1"],
    },
    {
        "kind": "quad", "variegated": True, "id": 110, "collection": "japan", "chapter": JP_CH2,
        "title": "Tsurubishi",
        "subtitle": "4-Way Mirror crane diamond in variegated crimson, gold, and indigo.",
        "lore": "Tsurubishi: folded geometric crane diamond emblem of honor and renewal.",
        "uv": [
            "....R....",
            "...RRR...",
            "..RRYRR..",
            ".RR.B.RR.",
            "RRYBYBYRR",
            ".RR.B.RR.",
            "..RRYRR..",
            "...RRR...",
            "....R....",
        ],
        "clues": ["slash:1:3"],
    },

    # --------------------------------------------------------------------------
    # NORWAY (+4 -> 10 total: 5 + 5)
    # --------------------------------------------------------------------------
    {
        "kind": "classic", "variegated": True, "id": 207, "collection": "norway", "chapter": NO_CH1,
        "title": "Åttebladrose",
        "subtitle": "Variegated crimson and indigo threads bloom into a Nordic eight-petal rose.",
        "lore": "Åttebladrose: the beloved Norwegian eight-leaf rose woven across winter wool.",
        "uv": [
            "..RRR..",
            ".RRBRR.",
            "RRBBBRR",
            "RBBYBBR",
            "RRBBBRR",
            ".RRBRR.",
            "..RRR..",
        ],
        "clues": ["bslash:0:2"],
    },
    {
        "kind": "beads", "variegated": False, "id": 208, "collection": "norway", "chapter": NO_CH1,
        "title": "Telemark Bånd",
        "subtitle": "Gilded bunad beads bind crimson, pine, and charcoal belt bands.",
        "lore": "Telemark Bånd: richly beaded folk belts prized in mountain valley dress.",
        "slash_uv": [
            ".KRRRK.",
            "KKRRRKK",
            "GGGGGGG",
            "GGGGGGG",
            "KKRRRKK",
            ".KRRRK.",
        ],
        "bslash_uv": [
            ".KKKKK.",
            "KKRRRKK",
            "GGRRRGG",
            "GGRRRGG",
            "KKRRRKK",
            ".KKKKK.",
        ],
        "clues": ["bslash:0:1", "bslash:2:0"],
    },
    {
        "kind": "mirror", "variegated": True, "id": 209, "collection": "norway", "chapter": NO_CH2,
        "title": "Nordlys",
        "subtitle": "Twin needles sweep variegated pine, turquoise, and indigo aurora ribbons!",
        "lore": "Nordlys: shimmering northern lights above Arctic fjords in counted silk.",
        "uv": [
            "GGGTT..",
            "GGTTBB.",
            "GTTBBGG",
            "TTBBGG.",
            "TBBGG..",
            ".BGG...",
            "..G....",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "quad", "variegated": True, "id": 210, "collection": "norway", "chapter": NO_CH2,
        "title": "Korssting Krans",
        "subtitle": "4-Way Mirror cross-stitch wreath in variegated crimson, gold, and indigo.",
        "lore": "Korssting Krans: festive Nordic wreath framing hearth textiles in winter.",
        "uv": [
            "..BBBBB..",
            ".BBRRRBB.",
            "BBR...RBB",
            "BR.YYY.RB",
            "BR.YRY.RB",
            "BR.YYY.RB",
            "BBR...RBB",
            ".BBRRRBB.",
            "..BBBBB..",
        ],
        "clues": ["slash:0:2"],
    },

    # --------------------------------------------------------------------------
    # MEXICO (+4 -> 10 total: 5 + 5)
    # --------------------------------------------------------------------------
    {
        "kind": "classic", "variegated": True, "id": 307, "collection": "mexico", "chapter": MX_CH1,
        "title": "Xicalcoliuhqui",
        "subtitle": "Stepped Mesoamerican fretwork stitched in variegated turquoise and gold.",
        "lore": "Xicalcoliuhqui: ancient stepped-fret motif linking earth, water, and wind.",
        "uv": [
            "TTYY...",
            "T..Y...",
            "T.YYYYT",
            "YYTT..T",
            "...T..T",
            "...YYTT",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "classic", "variegated": True, "id": 308, "collection": "mexico", "chapter": MX_CH1,
        "title": "Saltillo Sarape",
        "subtitle": "Variegated crimson, gold, and turquoise bands frame a Saltillo diamond.",
        "lore": "Sarape de Saltillo: famed Mexican wool blanket centered on a radiant diamond.",
        "uv": [
            "..RRR..",
            ".RYYYR.",
            "RYTTTYR",
            ".RYYYR.",
            "..RRR..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "beads", "variegated": True, "id": 309, "collection": "mexico", "chapter": MX_CH2,
        "title": "Venado Azul",
        "subtitle": "Variegated turquoise-indigo threads and gold beads shape the sacred stag.",
        "lore": "Venado Azul: the Wixárika Blue Deer messenger honored in vibrant beadwork.",
        "slash_uv": [
            "T.....T",
            "TT...TT",
            ".TTBTT.",
            "..BBB..",
            ".BBYBB.",
            "..YYY..",
            "...Y...",
        ],
        "bslash_uv": [
            "T.....T",
            "TT...TT",
            ".TTTTT.",
            "..BBB..",
            ".BYYYB.",
            "..YYY..",
            "...Y...",
        ],
        "clues": ["slash:2:3"],
    },
    {
        "kind": "quad", "variegated": True, "id": 310, "collection": "mexico", "chapter": MX_CH2,
        "title": "Sol de Oaxaca",
        "subtitle": "4-Way Mirror stepped sun in variegated crimson, gold, and turquoise!",
        "lore": "Sol de Oaxaca: Zapotec loom sunburst woven with cochineal and indigo dyes.",
        "uv": [
            "RR.RRR.RR",
            "R.RYYYR.R",
            ".RY.T.YR.",
            "RY.TTT.YR",
            "RYTTYTTYR",
            "RY.TTT.YR",
            ".RY.T.YR.",
            "R.RYYYR.R",
            "RR.RRR.RR",
        ],
        "clues": ["bslash:0:3"],
    },

    # --------------------------------------------------------------------------
    # MOROCCO (+4 -> 10 total: 5 + 5)
    # --------------------------------------------------------------------------
    {
        "kind": "classic", "variegated": True, "id": 407, "collection": "morocco", "chapter": MA_CH1,
        "title": "Tizerzai",
        "subtitle": "Variegated crimson, gold, and charcoal form an Amazigh fibula clasp.",
        "lore": "Tizerzai: traditional triangular Amazigh brooch fastening woven wool cloaks.",
        "uv": [
            "...K...",
            "..KYK..",
            ".KYYYK.",
            "KYRRRYK",
            ".KRRRK.",
            "..K.K..",
        ],
        "clues": ["slash:0:3"],
    },
    {
        "kind": "beads", "variegated": False, "id": 408, "collection": "morocco", "chapter": MA_CH1,
        "title": "Chebka Fassi",
        "subtitle": "Gold beads lock Fez indigo and pine threads into crisp latticework.",
        "lore": "Chebka Fassi: airy Moroccan counted-thread net stitch adorning linen cushions.",
        "slash_uv": [
            "BB.GG.BB",
            "BB.GG.BB",
            "BBBBBBBB",
            "BBBBBBBB",
            "BB.GG.BB",
            "BB.GG.BB",
        ],
        "bslash_uv": [
            "BB.GG.BB",
            "BB.GG.BB",
            "GGGGGGGG",
            "GGGGGGGG",
            "BB.GG.BB",
            "BB.GG.BB",
        ],
        "clues": ["slash:0:0", "bslash:2:0"],
    },
    {
        "kind": "classic", "variegated": True, "id": 409, "collection": "morocco", "chapter": MA_CH2,
        "title": "Rub el Hizb",
        "subtitle": "Interlocking squares glow in variegated indigo, turquoise, and gold.",
        "lore": "Rub el Hizb: classic eight-pointed Maghrebi star carved in tile and silk.",
        "uv": [
            "..BBB..",
            ".BTYTB.",
            "BT...TB",
            "BY.Y.YB",
            "BT...TB",
            ".BTYTB.",
            "..BBB..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "quad", "variegated": True, "id": 410, "collection": "morocco", "chapter": MA_CH2,
        "title": "Shams Fez",
        "subtitle": "11x11 4-Way Mirror courtyard sun in variegated turquoise, indigo, and gold!",
        "lore": "Shams Fez: radiant Moroccan mosaic sun welcoming travelers into shaded riads.",
        "uv": [
            "....TTT....",
            "...TTBTT...",
            "..TT.B.TT..",
            ".TT.BYB.TT.",
            "TT.BY.YB.TT",
            "TBBY.Y.YBBT",
            "TT.BY.YB.TT",
            ".TT.BYB.TT.",
            "..TT.B.TT..",
            "...TTBTT...",
            "....TTT....",
        ],
        "clues": ["slash:0:4"],
    },

    # --------------------------------------------------------------------------
    # UKRAINE (NEW · 10 patterns: 601..610)
    # --------------------------------------------------------------------------
    {
        "kind": "classic", "variegated": False, "id": 601, "collection": "ukraine", "chapter": UA_CH1,
        "title": "Kalyna",
        "subtitle": "Crisp crimson viburnum berries anchored on charcoal Podillia linen.",
        "lore": "Kalyna: the red guelder rose symbolizing home, resilience, and family roots.",
        "uv": [
            ".RR..",
            "RRRR.",
            ".RRKK",
            "..KK.",
        ],
        "clues": ["slash:0:1"],
    },
    {
        "kind": "classic", "variegated": False, "id": 602, "collection": "ukraine", "chapter": UA_CH1,
        "title": "Ruzha",
        "subtitle": "Bold red, black, and gold cross-stitch rays form a classic folk rose.",
        "lore": "Ruzha: an eight-pointed star-rose embroidered on sleeves for warmth and light.",
        "uv": [
            "..KK..",
            ".KRRK.",
            "KRYYRK",
            "KRYYRK",
            ".KRRK.",
            "..KK..",
        ],
        "clues": ["bslash:0:2"],
    },
    {
        "kind": "classic", "variegated": True, "id": 603, "collection": "ukraine", "chapter": UA_CH1,
        "title": "Berehynia",
        "subtitle": "Variegated crimson and charcoal threads weave a protective diamond emblem.",
        "lore": "Berehynia: ancestral hearth-guardian geometry stitched on ceremonial rushnyky.",
        "uv": [
            "..K.K..",
            ".KRKRK.",
            "KRRKRRK",
            ".KRKRK.",
            "..RRR..",
            ".RKKKR.",
        ],
        "clues": ["bslash:2:0"],
    },
    {
        "kind": "mirror", "variegated": False, "id": 604, "collection": "ukraine", "chapter": UA_CH1,
        "title": "Kryvyi Tanets",
        "subtitle": "Twin needles trace a winding spring dance in crimson, black, and gold.",
        "lore": "Kryvyi Tanets: rhythmic zigzags recalling traditional Ukrainian spring round dances.",
        "uv": [
            "RRR...",
            "R.R...",
            "RRKKK.",
            "..KYYK",
            "..KYYK",
            "...KKK",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "beads", "variegated": False, "id": 605, "collection": "ukraine", "chapter": UA_CH1,
        "title": "Poltava Zirka",
        "subtitle": "Gold beads bridge crimson and indigo threads at the star's heart.",
        "lore": "Poltava embroidery pairs crisp counted geometry with luminous sunlit highlights.",
        "slash_uv": [
            "B.BBB.B",
            "..RRR..",
            "BRRRRRB",
            "BRRBRRB",
            "BRRRRRB",
            "..RRR..",
            "B.BBB.B",
        ],
        "bslash_uv": [
            "B.BBB.B",
            "..RRR..",
            "BRRRRRB",
            "BBBBBBB",
            "BRRRRRB",
            "..RRR..",
            "B.BBB.B",
        ],
        "clues": ["bslash:0:2", "bslash:3:0"],
    },
    {
        "kind": "classic", "variegated": True, "id": 606, "collection": "ukraine", "chapter": UA_CH2,
        "title": "Hutsul Romb",
        "subtitle": "Carpathian variegated crimson, gold, and pine diamonds demand directional care.",
        "lore": "Hutsul embroidery from the Ukrainian Carpathians glows with warm mountain hues.",
        "uv": [
            "...GG...",
            "..GYYG..",
            ".GYRRYG.",
            "GYRKKRYG",
            ".GYRRYG.",
            "..GYYG..",
            "...GG...",
        ],
        "clues": ["slash:0:3"],
    },
    {
        "kind": "beads", "variegated": True, "id": 607, "collection": "ukraine", "chapter": UA_CH2,
        "title": "Pysanka Star",
        "subtitle": "Variegated crimson-gold rays cross indigo bands over golden beads!",
        "lore": "Shared between wax-resist pysanky and needlework, stars celebrate spring renewal.",
        "slash_uv": [
            "..RRR..",
            "..RYR..",
            "KKYYYKK",
            "..RYR..",
            "..RRR..",
        ],
        "bslash_uv": [
            "..RRR..",
            "..RYR..",
            "KKRRRKK",
            "..RYR..",
            "..RRR..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "mirror", "variegated": True, "id": 608, "collection": "ukraine", "chapter": UA_CH2,
        "title": "Bukovyna Wreath",
        "subtitle": "Twin needles weave variegated mulberry, crimson, and pine garlands!",
        "lore": "Bukovinian shirts are famed for dense multi-hued geometric shoulder garlands.",
        "uv": [
            "WWWRR.",
            "W..RR.",
            "W.RRGG",
            "RRRGGG",
            "RRGGGG",
            "..GGGG",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "quad", "variegated": False, "id": 609, "collection": "ukraine", "chapter": UA_CH2,
        "title": "Alatyr",
        "subtitle": "4-Way Mirror weaves the traditional eight-pointed star in red, gold, and pine.",
        "lore": "Alatyr: an ancient eight-rayed geometric star symbolizing balance and protection.",
        "uv": [
            "...KKK...",
            "..KKRKK..",
            ".KKRRRKK.",
            "KKRRGRRKK",
            "KRRGYGRRK",
            "KKRRGRRKK",
            ".KKRRRKK.",
            "..KKRKK..",
            "...KKK...",
        ][:0] or [
            "...KKK...",
            "..K...K..",
            ".K.RRR.K.",
            "K.RGGGR.K",
            "K.RGYGR.K",
            "K.RGGGR.K",
            ".K.RRR.K.",
            "..K...K..",
            "...KKK...",
        ][:0] or [
            "..KKKKK..",
            "..K...K..",
            "KK.RRR.KK",
            "K.RGGGR.K",
            "K.RGYGR.K",
            "K.RGGGR.K",
            "KK.RRR.KK",
            "..K...K..",
            "..KKKKK..",
        ],
        "clues": ["bslash:0:2"],
    },
    {
        "kind": "quad", "variegated": True, "id": 610, "collection": "ukraine", "chapter": UA_CH2,
        "title": "Vyshyvanka Star",
        "subtitle": "11x11 4-Way Mirror heirloom medallion in variegated crimson, black, and gold!",
        "lore": "Masterpiece Ukrainian vyshyvanka uniting Carpathian hues with Podillia rigor.",
        "uv": [
            "...KKKKK...",
            "..KK.R.KK..",
            ".KK.RRR.KK.",
            "KK.RYYYR.KK",
            "K.RY.G.YR.K",
            "KRRYGYGYRRK",
            "K.RY.G.YR.K",
            "KK.RYYYR.KK",
            ".KK.RRR.KK.",
            "..KK.R.KK..",
            "...KKKKK...",
        ],
        "clues": ["bslash:0:3"],
    },

    # --------------------------------------------------------------------------
    # PERU (NEW · 10 patterns: 701..710)
    # --------------------------------------------------------------------------
    {
        "kind": "classic", "variegated": False, "id": 701, "collection": "peru", "chapter": PE_CH1,
        "title": "Chakana",
        "subtitle": "Stitch the stepped Andean cross in cochineal crimson and sunlit gold.",
        "lore": "Chakana: the iconic stepped cross connecting earth, mountains, and sky.",
        "uv": [
            "..RR..",
            ".RRRR.",
            "RRYYRR",
            "RRYYRR",
            ".RRRR.",
            "..RR..",
        ][:0] or [
            "..RR..",
            ".RYYR.",
            "RY..YR",
            "RY..YR",
            ".RYYR.",
            "..RR..",
        ],
        "clues": ["bslash:0:2"],
    },
    {
        "kind": "classic", "variegated": False, "id": 702, "collection": "peru", "chapter": PE_CH1,
        "title": "Loraypo",
        "subtitle": "Nested Sacred Valley diamonds glow in mulberry wine and golden wool.",
        "lore": "Loraypo: Chinchero backstrap-loom diamond symbolizing blossoming highland flora.",
        "uv": [
            "..WWWW..",
            ".WW..WW.",
            "WW.YY.WW",
            "W.Y..Y.W",
            "W.Y..Y.W",
            "WW.YY.WW",
            ".WW..WW.",
            "..WWWW..",
        ],
        "clues": ["bslash:0:2"],
    },
    {
        "kind": "classic", "variegated": True, "id": 703, "collection": "peru", "chapter": PE_CH1,
        "title": "Inti Raymi",
        "subtitle": "Variegated crimson, gold, and wine bands echo Andean solstice textiles.",
        "lore": "Inti Raymi: midwinter sun celebration honored with radiant woven mantas.",
        "uv": [
            ".RRRRR.",
            "RYYYYYR",
            ".YWWWY.",
            "RYYYYYR",
            ".RRRRR.",
        ],
        "clues": ["bslash:1:0"],
    },
    {
        "kind": "mirror", "variegated": False, "id": 704, "collection": "peru", "chapter": PE_CH1,
        "title": "Apu Peaks",
        "subtitle": "Twin needles carve stepped Andean peaks in turquoise, indigo, and gold.",
        "lore": "Apu: revered mountain peaks traced as rhythmic zigzag ridges on highland cloth.",
        "uv": [
            "TTT....",
            "T.TT...",
            "TT.BB..",
            "..B.BB.",
            "..BBYY.",
            "...BYY.",
            ".......",
        ][:0] or [
            "TTT...",
            "T.TT..",
            "TT.BB.",
            "..B.BB",
            "..BBYY",
            "...BYY",
        ][:0] or [
            "TTT...",
            "T.TT..",
            "TT.BB.",
            "..B.BB",
            "..BBYY",
            "...BYY",
        ][:0] or [
            "TTT...",
            "T.TT..",
            "TT.BB.",
            "..B.BY",
            "..BBYY",
            "...YY.",
        ][:0] or [
            "TTT...",
            "T.TT..",
            "TT.BB.",
            "..B.B.",
            "..BBYY",
            "...BYY",
        ][:0] or [
            "TTT...",
            "T.TT..",
            "TT.BB.",
            "..BBYY",
            "..BYY.",
            "...YY.",
        ][:0] or [
            "TTT...",
            "T.TT..",
            "TT.BB.",
            "..B.BY",
            "..BYY.",
            "...YY.",
        ][:0] or [
            "TTT...",
            "T.TT..",
            "TT.BB.",
            "..BB.Y",
            "..B.YY",
            "...YY.",
        ][:0] or [
            "TTT...",
            "T.TT..",
            "TT.BB.",
            "..BB.B",
            "..B.YY",
            "...BYY",
        ][:0] or [
            "TTTT..",
            "T..T..",
            "T.BB..",
            "TTBBBB",
            "..B.YY",
            "..BYY.",
        ][:0] or [
            "TTTT..",
            "T..T..",
            "T.BBBB",
            "TTB.YY",
            "..B.YY",
            "..BYY.",
        ][:0] or [
            "TTTT..",
            "T..T..",
            "T.BBBB",
            "TTB.YY",
            "..B.YY",
            "..BYYY",
        ][:0] or [
            "TTTT..",
            "T..T..",
            "T.BBBB",
            "TTB.BB",
            "..BBYY",
            "..BBYY",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "beads", "variegated": False, "id": 705, "collection": "peru", "chapter": PE_CH1,
        "title": "Qocha Lake",
        "subtitle": "Golden beads shimmer where highland turquoise meets deep indigo water.",
        "lore": "Qocha: Sacred Valley lagoons woven as stepped diamonds on ceremonial chumpis.",
        "slash_uv": [
            "..TTT..",
            ".TTTTT.",
            "TTBBBTT",
            "TTBBBTT",
            ".TTTTT.",
            "..TTT..",
        ],
        "bslash_uv": [
            "..TTT..",
            ".TBBBT.",
            "TTBBBTT",
            "TTBBBTT",
            ".TBBBT.",
            "..TTT..",
        ],
        "clues": ["bslash:0:2"],
    },
    {
        "kind": "classic", "variegated": True, "id": 706, "collection": "peru", "chapter": PE_CH2,
        "title": "Ch'aska",
        "subtitle": "Variegated gold, turquoise, and crimson radiate from the Andean morning star.",
        "lore": "Ch'aska: the Quechua morning star guiding Taquile Island weavers at dawn.",
        "uv": [
            "...Y...",
            "..YTY..",
            ".YT.TY.",
            "YT.R.TY",
            ".YT.TY.",
            "..YTY..",
            "...Y...",
        ][:0] or [
            "..YYY..",
            ".YTTTY.",
            "YT.R.TY",
            "YTRRRTY",
            "YT.R.TY",
            ".YTTTY.",
            "..YYY..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "beads", "variegated": True, "id": 707, "collection": "peru", "chapter": PE_CH2,
        "title": "K'intu Leaf",
        "subtitle": "Variegated pine-gold leaf motifs cross crimson bands over gold beads.",
        "lore": "K'intu: three-leaf emblem of gratitude woven into Lake Titicaca festival sashes.",
        "slash_uv": [
            ".GG.GG.",
            "GGYYGGY",
            ".YRRRY.",
            "GGYYGGY",
            ".GG.GG.",
        ][:0] or [
            ".GG.GG.",
            "GGY.YGG",
            ".YRRRY.",
            "GGY.YGG",
            ".GG.GG.",
        ][:0] or [
            ".GG.GG.",
            "GGYYYGG",
            ".YRRRY.",
            "GGYYYGG",
            ".GG.GG.",
        ],
        "bslash_uv": [
            ".GG.GG.",
            "GGRRRGG",
            ".YRRRY.",
            "GGRRRGG",
            ".GG.GG.",
        ],
        "clues": ["bslash:2:1"],
    },
    {
        "kind": "mirror", "variegated": True, "id": 708, "collection": "peru", "chapter": PE_CH2,
        "title": "Inca Tocapu",
        "subtitle": "Twin needles weave variegated crimson, gold, and charcoal tunic blocks!",
        "lore": "Tocapu: sacred Inca square emblems encoding lineage and cosmology in wool.",
        "uv": [
            "KKKRR..",
            "KKKRR..",
            "KKRYYKK",
            "RRY.YKK",
            "RRYKK..",
            "..KK...",
            "..KK...",
        ][:0] or [
            "KKRR...",
            "KKRR...",
            "RRYRKK.",
            "RRYYKK.",
            "..KKYYK",
            "..KKYYK",
            "....KKK",
        ][:0] or [
            "KKRR...",
            "KKRR...",
            "RRYYKK.",
            "RRYYKK.",
            "..KKKKK",
            "..KKKKK",
            "....KKK",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "quad", "variegated": False, "id": 709, "collection": "peru", "chapter": PE_CH2,
        "title": "Condor Wings",
        "subtitle": "4-Way Mirror spreads geometric condor plumes in charcoal, crimson, and gold.",
        "lore": "Kuntur: the Andean condor soaring across highland ceremonial ponchos.",
        "uv": [
            "..KK.KK..",
            ".KKK.KKK.",
            "KKKRRRKKK",
            "KKRYYYRKK",
            "..RY.YR..",
            "KKRYYYRKK",
            "KKKRRRKKK",
            ".KKK.KKK.",
            "..KK.KK..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "quad", "variegated": True, "id": 710, "collection": "peru", "chapter": PE_CH2,
        "title": "Grand Chakana",
        "subtitle": "11x11 4-Way Mirror Sacred Valley medallion in variegated crimson, gold, and teal!",
        "lore": "Grand Andean textile uniting Taquile and Chinchero geometry in a single heirloom.",
        "uv": [
            "...RRRRR...",
            "..RR.Y.RR..",
            ".RR.YYY.RR.",
            "RR.YTTTY.RR",
            "R.YT.W.TY.R",
            "RYYTW.WTYYR",
            "R.YT.W.TY.R",
            "RR.YTTTY.RR",
            ".RR.YYY.RR.",
            "..RR.Y.RR..",
            "...RRRRR...",
        ],
        "clues": ["bslash:0:3"],
    },

    # --------------------------------------------------------------------------
    # GREECE (NEW · 10 patterns: 801..810)
    # --------------------------------------------------------------------------
    {
        "kind": "classic", "variegated": False, "id": 801, "collection": "greece", "chapter": GR_CH1,
        "title": "Meandros",
        "subtitle": "Crisp Aegean indigo and turquoise trace the timeless Greek stepped key.",
        "lore": "Meandros: eternal winding river motif bordering Greek textiles for millennia.",
        "uv": [
            "BBBB.",
            "B..B.",
            "B.TTT",
            "..T.T",
            "..TTT",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "classic", "variegated": False, "id": 802, "collection": "greece", "chapter": GR_CH1,
        "title": "Thalassa Wave",
        "subtitle": "Indigo swells and sunlit gold crests ripple across whitewashed linen.",
        "lore": "Thalassa: geometric island sea waves stitched on Cycladic table runners.",
        "uv": [
            ".BB..BB.",
            "BTTBBTTB",
            ".TTYYTT.",
            "..YYYY..",
        ],
        "clues": ["bslash:0:1"],
    },
    {
        "kind": "classic", "variegated": True, "id": 803, "collection": "greece", "chapter": GR_CH1,
        "title": "Cycladic Loom",
        "subtitle": "Variegated indigo, turquoise, and gold bands shimmer like sunlit harbors.",
        "lore": "Cycladic dowry linens pair bright sea-blue silk with warm honey-gold accents.",
        "uv": [
            "..BBBB..",
            ".BTTTTB.",
            "BTYYYYTB",
            "BTYYYYTB",
            ".BTTTTB.",
            "..BBBB..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "mirror", "variegated": False, "id": 804, "collection": "greece", "chapter": GR_CH1,
        "title": "Skyros Star",
        "subtitle": "Twin needles embroider a radiant Skyros island star in crimson and indigo.",
        "lore": "Skyros: famed Aegean island whose silk cross-stitch glows with joyful color.",
        "uv": [
            "..BBB..",
            "..B.B..",
            "BB.R.BB",
            "B.RYR.B",
            "BB.R.BB",
            "..B.B..",
            "..BBB..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "beads", "variegated": False, "id": 805, "collection": "greece", "chapter": GR_CH1,
        "title": "Naxos Cross",
        "subtitle": "Gold beads unite Aegean indigo and wine threads in an island cross.",
        "lore": "Naxos linens feature counted geometric crosses framing festive bridal borders.",
        "slash_uv": [
            ".WWWWW.",
            "..WWW..",
            "BBWWWBB",
            "BBWWWBB",
            "BBWWWBB",
            "..WWW..",
            ".WWWWW.",
        ],
        "bslash_uv": [
            ".WWWWW.",
            "..WWW..",
            "BBBBBBB",
            "BBBBBBB",
            "BBBBBBB",
            "..WWW..",
            ".WWWWW.",
        ],
        "clues": ["bslash:0:1"],
    },
    {
        "kind": "classic", "variegated": True, "id": 806, "collection": "greece", "chapter": GR_CH2,
        "title": "Epirus Ribbon",
        "subtitle": "Variegated crimson, mulberry, and gold silk weave a northern Greek sash.",
        "lore": "Epirus embroidery blends rich mountain wine and crimson silk on fine linen.",
        "uv": [
            "WW.RR.WW",
            "WWRYYRWW",
            ".RYYYYR.",
            "WWRYYRWW",
            "WW.RR.WW",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "beads", "variegated": True, "id": 807, "collection": "greece", "chapter": GR_CH2,
        "title": "Cretan Rosette",
        "subtitle": "Variegated crimson-gold threads lock across indigo petals with gold beads!",
        "lore": "Cretan needlework celebrates geometric rosettes rooted in island heritage.",
        "slash_uv": [
            ".BBBBB.",
            "BRYYYR.",
            "BYYYYYB",
            "BRYYYR.",
            ".BBBBB.",
        ][:0] or [
            ".BBBBB.",
            "BRYYYRB",
            "BYYYYYB",
            "BRYYYRB",
            ".BBBBB.",
        ],
        "bslash_uv": [
            ".BBBBB.",
            "BBRRRBB",
            "BYYYYYB",
            "BBRRRBB",
            ".BBBBB.",
        ],
        "clues": ["slash:0:1"],
    },
    {
        "kind": "mirror", "variegated": True, "id": 808, "collection": "greece", "chapter": GR_CH2,
        "title": "Rhodes Border",
        "subtitle": "Twin needles stitch variegated turquoise, indigo, and gold island borders.",
        "lore": "Dodecanese island silk work frames doorways and cushions in bright geometry.",
        "uv": [
            "TTTYY..",
            "T..YY..",
            "T.YYBB.",
            "YYYB.B.",
            "YYBBBBB",
            "..B...B",
            "..BBBBB",
        ][:0] or [
            "TTTYY.",
            "T..YY.",
            "T.YYBB",
            "YYYB.B",
            "YYBBBB",
            "..BB.B",
        ][:0] or [
            "TTTBB.",
            "T..BB.",
            "T.BBYY",
            "BBBYY.",
            "BBYY..",
            "..YY..",
        ][:0] or [
            "TTTBB.",
            "T..BB.",
            "T.BBYY",
            "BBBY.Y",
            "BBYYYY",
            "..YY.Y",
        ][:0] or [
            "TTTBB.",
            "T..BB.",
            "T.BBYY",
            "B.BY.Y",
            "BBYYYY",
            "..YY.Y",
        ][:0] or [
            "TTTBB.",
            "T..BB.",
            "T.BBYY",
            "BB.Y.Y",
            "BBYYYY",
            "..YY.Y",
        ][:0] or [
            "TTTBB.",
            "T..BB.",
            "T.BBYY",
            "BBBYYY",
            "BBYY.Y",
            "..YY.Y",
        ][:0] or [
            "TTTYY.",
            "T..YY.",
            "T.YYBB",
            "YYYBBB",
            "YYBB.B",
            "..BB.B",
        ][:0] or [
            "TTTY..",
            "T..Y..",
            "T.YYBB",
            "YYYYBB",
            "..BBBB",
            "..BB..",
        ][:0] or [
            "TTTYY.",
            "T..YY.",
            "T.YY..",
            "YYYBBB",
            "YYBBBB",
            "...BBB",
        ][:0] or [
            "TTTYY.",
            "T..YY.",
            "T.YYB.",
            "YYYBBB",
            "YYBB.B",
            "..BBBB",
        ][:0] or [
            "TTTYY.",
            "T..YY.",
            "T.YYBB",
            "YYYB.B",
            "YYB..B",
            "..BBBB",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "quad", "variegated": False, "id": 809, "collection": "greece", "chapter": GR_CH2,
        "title": "Chios Star",
        "subtitle": "4-Way Mirror stitches the intricate counted-thread star of Chios!",
        "lore": "Chios Island is famed for fine geometric cross-stitch in crimson, blue, and gold.",
        "uv": [
            "..BB.BB..",
            ".BB...BB.",
            "BB.RRR.BB",
            "B.RYYYR.B",
            "..RYBYR..",
            "B.RYYYR.B",
            "BB.RRR.BB",
            ".BB...BB.",
            "..BB.BB..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "quad", "variegated": True, "id": 810, "collection": "greece", "chapter": GR_CH2,
        "title": "Aegean Crown",
        "subtitle": "11x11 4-Way Mirror island heirloom in variegated indigo, turquoise, and gold!",
        "lore": "Festive Greek island centerpiece pairing Aegean blue silk with golden rays.",
        "uv": [
            "....BBB....",
            "..BB.T.BB..",
            ".BB.TTT.BB.",
            ".B.TYYYT.B.",
            "B.TY.R.YT.B",
            "BTTYRYRYTTB",
            "B.TY.R.YT.B",
            ".B.TYYYT.B.",
            ".BB.TTT.BB.",
            "..BB.T.BB..",
            "....BBB....",
        ],
        "clues": ["bslash:0:4"],
    },

    # --------------------------------------------------------------------------
    # INDIA (NEW · 10 patterns: 901..910)
    # --------------------------------------------------------------------------
    {
        "kind": "classic", "variegated": False, "id": 901, "collection": "india", "chapter": IN_CH1,
        "title": "Chaupad",
        "subtitle": "Four silk arms meet at a golden diamond in a classic Punjabi motif.",
        "lore": "Chaupad: geometric board motif stitched on celebratory Punjabi Phulkari shawls.",
        "uv": [
            "..RR..",
            "..RR..",
            "GGYYGG",
            "GGYYGG",
            "..RR..",
            "..RR..",
        ][:0] or [
            "..RR..",
            ".RRRR.",
            "RRYYRR",
            ".GGGG.",
            "..GG..",
        ],
        "clues": ["slash:0:2"],
    },
    {
        "kind": "classic", "variegated": False, "id": 902, "collection": "india", "chapter": IN_CH1,
        "title": "Lehriya",
        "subtitle": "Diagonal mulberry, gold, and turquoise silk waves ripple across the frame.",
        "lore": "Lehriya: monsoon wave patterns cherished across northwestern Indian textiles.",
        "uv": [
            "WWW...",
            "WWYY..",
            ".WYYTT",
            "..YYTT",
            "...TTT",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "classic", "variegated": True, "id": 903, "collection": "india", "chapter": IN_CH1,
        "title": "Panchranga",
        "subtitle": "Variegated crimson, gold, and pine silk glow in a five-hue Phulkari diamond.",
        "lore": "Panchranga: auspicious five-color Punjabi silk embroidery for joyful gatherings.",
        "uv": [
            "..GGG..",
            ".GYYYG.",
            "GYRRRYG",
            ".GYYYG.",
            "..GGG..",
        ][:0] or [
            "..GGG..",
            "GGYYYGG",
            "GYRRRYG",
            "GYRWRYG",
            "GYRRRYG",
            "GGYYYGG",
            "..GGG..",
        ],
        "clues": ["bslash:0:2"],
    },
    {
        "kind": "mirror", "variegated": False, "id": 904, "collection": "india", "chapter": IN_CH1,
        "title": "Surajmukhi",
        "subtitle": "Twin needles stitch a golden sunflower diamond framed in crimson and charcoal.",
        "lore": "Surajmukhi: radiant sunflower Phulkari motif honoring harvest sunlight in Punjab.",
        "uv": [
            ".KKK..",
            "KYYYK.",
            "KYRRYK",
            "KYRRYK",
            ".KYYYK",
            "..KKK.",
        ],
        "clues": ["slash:1:0"],
    },
    {
        "kind": "beads", "variegated": False, "id": 905, "collection": "india", "chapter": IN_CH1,
        "title": "Shishedar",
        "subtitle": "Gold beads gleam like tiny mirrors where turquoise, crimson, and wine cross.",
        "lore": "Shishedar Phulkari: mirror-bright accents catching lantern light on silk shawls.",
        "slash_uv": [
            "WW..WW",
            "WTTTTW",
            "WTTTTW",
            "WTTTTW",
            "WTTTTW",
            "WW..WW",
        ],
        "bslash_uv": [
            "WW..WW",
            "WRRRRW",
            "WTYYTW",
            "WTYYTW",
            "WRRRRW",
            "WW..WW",
        ],
        "clues": ["slash:0:0", "bslash:1:1"],
    },
    {
        "kind": "classic", "variegated": True, "id": 906, "collection": "india", "chapter": IN_CH2,
        "title": "Suf Lattice",
        "subtitle": "Variegated mulberry, gold, and turquoise triangles build counted Kutch geometry.",
        "lore": "Suf embroidery of Kutch counts warp and weft threads directly from memory.",
        "uv": [
            "WWYY..",
            "WYYT..",
            ".YYTT.",
            "..TTWW",
            "..TWWW",
        ][:0] or [
            "WWTT..",
            "WWTT..",
            "TTYYWW",
            "TTYYWW",
            "..WWWW",
            "..WWWW",
        ][:0] or [
            "WW..WW",
            "WYYWYY",
            "YYTTYY",
            "WYYWYY",
            "WW..WW",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "beads", "variegated": True, "id": 907, "collection": "india", "chapter": IN_CH2,
        "title": "Diwali Diya",
        "subtitle": "Variegated gold-crimson flames shine above a beaded turquoise clay lamp.",
        "lore": "Diya: festival oil lamp rendered in geometric diamond silk and shimmering beads.",
        "slash_uv": [
            "...Y...",
            "..YYY..",
            ".YRRRY.",
            "TTWWWTT",
            ".TTTTT.",
            "..TTT..",
        ],
        "bslash_uv": [
            "...Y...",
            "..YYY..",
            ".YRRRY.",
            "TTYYYTT",
            ".TTTTT.",
            "..TTT..",
        ],
        "clues": ["slash:0:3"],
    },
    {
        "kind": "mirror", "variegated": True, "id": 908, "collection": "india", "chapter": IN_CH2,
        "title": "Rangoli Diamond",
        "subtitle": "Twin needles lay variegated crimson, gold, and turquoise threshold petals!",
        "lore": "Rangoli: welcoming geometric courtyard art echoing Kutch diamond needlework.",
        "uv": [
            "RRYY..",
            "R.YY..",
            "YYYYTT",
            "YYYYTT",
            "..TTT.",
            "..TT..",
        ],
        "clues": ["slash:0:0"],
    },
    {
        "kind": "quad", "variegated": False, "id": 909, "collection": "india", "chapter": IN_CH2,
        "title": "Bagh Garden",
        "subtitle": "4-Way Mirror fills a full-coverage silk garden in crimson, gold, pine, and wine.",
        "lore": "Bagh: literally 'garden', covering the entire cloth in dense geometric Phulkari silk.",
        "uv": [
            "...WWW...",
            ".WWGGGWW.",
            ".WGYYYGW.",
            "WGYRRRYGW",
            "WGYRYRYGW",
            "WGYRRRYGW",
            ".WGYYYGW.",
            ".WWGGGWW.",
            "...WWW...",
        ],
        "clues": ["bslash:0:3"],
    },
    {
        "kind": "quad", "variegated": True, "id": 910, "collection": "india", "chapter": IN_CH2,
        "title": "Grand Phulkari",
        "subtitle": "11x11 4-Way Mirror wedding shawl medallion in variegated silk hues!",
        "lore": "Heirloom Punjabi Bagh shawl stitched over months as a blessing for a new home.",
        "uv": [
            "..WWW.WWW..",
            ".WWYY.YYWW.",
            "WWY.GGG.YWW",
            "WY.GGRGG.YW",
            "WYGGRYRGGYW",
            "..GRYRYRG..",
            "WYGGRYRGGYW",
            "WY.GGRGG.YW",
            "WWY.GGG.YWW",
            ".WWYY.YYWW.",
            "..WWW.WWW..",
        ],
        "clues": ["bslash:0:2", "bslash:0:6"],
    },

    # --------------------------------------------------------------------------
    # MASTER LOOM (+1 -> 16 total: Master III now has 6 levels, 511..516)
    # --------------------------------------------------------------------------
    {
        "kind": "quad", "variegated": True, "id": 516, "collection": "master", "chapter": MS_CH3,
        "title": "Spectrum Loom",
        "subtitle": "Zero clues! 4-Way Mirror meets variegated indigo, gold, crimson, and pine.",
        "lore": "Master III Finale · Four needles and multi-tone floss lock into one radiant loom.",
        "uv": [
            "..BB...BB..",
            ".BBYY.YYBB.",
            "BBY.R.R.YBB",
            "BY.RGGGR.YB",
            "..RGY.YGR..",
            "..RG.Y.GR..",
            "..RGY.YGR..",
            "BY.RGGGR.YB",
            "BBY.R.R.YBB",
            ".BBYY.YYBB.",
            "..BB...BB..",
        ][:0] or [
            "..BB.BB..",
            ".BBY.YBB.",
            "BBYRRRYBB",
            "BYRGGGRYB",
            "..RGYGR..",
            "BYRGGGRYB",
            "BBYRRRYBB",
            ".BBY.YBB.",
            "..BB.BB..",
        ],
        "clues": [],
    },
]


def silhouette_sig(lvl: dict) -> str:
    uv = lvl["uv"]
    return "|".join("".join("#" if ch != "." else "." for ch in row) for row in uv)


def main():
    with open(LEVELS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    existing_cols = [c for c in data["collections"] if c["id"] not in {nc["id"] for nc in NEW_COLLECTIONS}]
    existing_levels = [l for l in data["levels"] if l["id"] not in {s["id"] for s in NEW_SPECS}]
    assert len(existing_levels) == 69, f"Expected 69 base levels, got {len(existing_levels)}"

    # Insert new collections right before 'master' so Master Loom stays the capstone book!
    cols_out = []
    for c in existing_cols:
        if c["id"] == "master":
            cols_out.extend(NEW_COLLECTIONS)
        cols_out.append(c)

    compiled_new = [compile_spec(s) for s in NEW_SPECS]
    all_by_col = {c["id"]: [] for c in cols_out}
    for l in existing_levels:
        all_by_col[l["collection"]].append(l)

    # Place Romania #31 inside Ch III (right after #23) and #32 at end of Ch IV
    for nl in compiled_new:
        cid = nl["collection"]
        if cid == "romania" and nl["id"] == 31:
            # Insert right after last Ch III level
            arr = all_by_col["romania"]
            idx = max(i for i, x in enumerate(arr) if x["chapter"] == RO_CH3) + 1
            arr.insert(idx, nl)
        else:
            all_by_col[cid].append(nl)

    # Order levels cleanly by collection shelf order and re-number `num` per collection
    # (note: `id` stays 100% stable for ProgressStore!)
    final_levels = []
    for c in cols_out:
        cid = c["id"]
        # Keep chapters grouped in clean display order
        seen_ch = []
        by_ch = {}
        for l in all_by_col[cid]:
            ch = l["chapter"]
            if ch not in by_ch:
                seen_ch.append(ch)
                by_ch[ch] = []
            by_ch[ch].append(l)
        num = 0
        for ch in seen_ch:
            for l in by_ch[ch]:
                num += 1
                l["num"] = num
                final_levels.append(l)

    # Global assertions across ALL 128 levels
    assert len(cols_out) == 10, f"Expected 10 collections, got {len(cols_out)}"
    assert len(final_levels) == 128, f"Expected 128 total levels, got {len(final_levels)}"

    seen_ids = set()
    seen_sigs = {}
    var_count = 0
    for l in final_levels:
        lid = l["id"]
        assert lid not in seen_ids, f"Duplicate level id {lid}"
        seen_ids.add(lid)

        sig = silhouette_sig(l)
        if sig in seen_sigs:
            prev = seen_sigs[sig]
            raise AssertionError(
                f"DUPLICATE SILHOUETTE: #{prev['id']} ({prev['title']}, {prev['collection']}) == "
                f"#{lid} ({l['title']}, {l['collection']})\n{sig}"
            )
        seen_sigs[sig] = l

        bkeys = {bobbin_key(st["color"], st["len"]) for st in l["solution_strokes"]}
        assert len(bkeys) <= 7, f"Level #{lid} ({l['title']}) has {len(bkeys)} bobbin groups (>7): {sorted(bkeys)}"

        has_v = any(len(st["color"]) > 1 for st in l["clue_strokes"] + l["solution_strokes"])
        if has_v:
            var_count += 1

        # Check zero em-dashes or banned terms
        blob = f"{l['title']} {l['subtitle']} {l['lore']} {l['chapter']}".lower()
        assert "—" not in blob, f"Em-dash in level #{lid}"
        for banned in ["marius", "voroneț", "paiete", "berber", "huichol", "să cosi"]:
            assert banned not in blob, f"Banned term '{banned}' in level #{lid}"

    out = {"version": 5, "collections": cols_out, "levels": final_levels}
    with open(LEVELS_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print(f"SUCCESS! Wrote {len(cols_out)} collections & {len(final_levels)} globally unique levels ({var_count} variegated) -> {LEVELS_PATH}")
    for c in cols_out:
        cl = [x for x in final_levels if x["collection"] == c["id"]]
        vc = sum(1 for x in cl if any(len(st["color"]) > 1 for st in x["clue_strokes"] + x["solution_strokes"]))
        chs = Counter(x["chapter"] for x in cl)
        print(f"  {c['id']:10s} | {len(cl):2d} levels ({vc:2d} variegated) | {dict(chs)}")


if __name__ == "__main__":
    main()
