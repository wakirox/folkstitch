#!/usr/bin/env python3
"""Compute solver-based puzzle difficulty (1=Easy, 2=Medium, 3=Hard, 4=Expert) for all levels in assets/data/levels.json.

Uses a constraint-propagation + MRV backtracking solver on the exact Half-Stitch rules
(including pre-placed decorative knots, filigree auto-cross, Gold Beads, variegated orientation,
and 2-way / 4-way mirror symmetries) so puzzle ratings reflect true logical solve effort rather
than raw stitch count.
"""

from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys

sys.path.insert(0, str(ROOT / "tools"))
from levels_io import write_levels_json  # noqa: E402

LEVELS_PATH = ROOT / "assets" / "data" / "levels.json"


def expand_sym(ax, cells, sym, n_dim):
    seen = set()
    out = []

    def add(a, cs):
        key = (a, tuple(sorted(cs)))
        if key not in seen:
            seen.add(key)
            out.append((a, cs))

    add(ax, cells)
    if sym in ("mirror", "quad"):
        fa = "bslash" if ax == "slash" else "slash"
        add(fa, [(v, u) for (u, v) in cells])
    if sym == "quad":
        fa = "bslash" if ax == "slash" else "slash"
        add(fa, [(n_dim - 1 - v, n_dim - 1 - u) for (u, v) in cells])
        add(ax, [(n_dim - 1 - u, n_dim - 1 - v) for (u, v) in cells])
    return out


def compute_level_difficulty(lv):
    u_dim, v_dim = lv["U"], lv["V"]
    cells = {(u, v) for u in range(u_dim) for v in range(v_dim) if lv["uv"][u][v] != "."}
    beads = {tuple(b) for b in lv.get("beads", [])}
    contrast_beads = {tuple(b) for b in lv.get("contrast_beads", [])}
    chalk = {(c[0], c[1]): c[2] for c in lv.get("chalk", [])}
    filigree = {(f[0], f[1]): f[2] for f in lv.get("filigree", [])}
    knots = {tuple(k) for k in lv.get("knots", [])}
    cutwork = {tuple(c) for c in lv.get("cutwork", [])}
    pins = {tuple(p) for p in lv.get("pins", [])}
    sym = lv.get("symmetry", "mirror" if lv.get("mirror") else "none")

    occ_s, occ_b = {}, {}
    for kn in knots:
        c = lv["uv"][kn[0]][kn[1]]
        occ_s[kn] = c
        occ_b[kn] = c

    for cl in lv.get("clue_strokes", []):
        ax, col = cl["axis"], cl["color"]
        for i, pt in enumerate(cl["cells"]):
            p = (pt[0], pt[1])
            ch = col if len(col) == 1 else col[i]
            if ax == "knot":
                occ_s[p] = ch
                occ_b[p] = ch
            elif ax == "slash":
                occ_s[p] = ch
                if filigree.get(p) == "bslash":
                    occ_b[p] = ch
            else:
                occ_b[p] = ch
                if filigree.get(p) == "slash":
                    occ_s[p] = ch

    sols = [s for s in lv["solution_strokes"] if s["axis"] != "knot" and s["len"] > 1]
    bobbins = Counter()
    for s in sols:
        c = s["color"]
        canon = min(c, c[::-1]) if len(c) > 1 else c
        bobbins[(canon, s["len"])] += 1

    def gen_candidates(bkey):
        canon, length = bkey
        colors = [canon] if (len(canon) == 1 or canon == canon[::-1]) else [canon, canon[::-1]]
        cands, seen_sig = [], set()
        for u, v in cells:
            for du, dv, ax in [(1, 0, "slash"), (-1, 0, "slash"), (0, 1, "bslash"), (0, -1, "bslash")]:
                if len(canon) == 1 and (du < 0 or dv < 0):
                    continue
                if cutwork:
                    path = []
                    cu, cv = u, v
                    steps = 0
                    max_walk = u_dim + v_dim + length + 2
                    while len(path) < length and steps < max_walk:
                        if steps > 0 and (cu, cv) in cutwork:
                            cu += du
                            cv += dv
                            steps += 1
                            continue
                        path.append((cu, cv))
                        cu += du
                        cv += dv
                        steps += 1
                    if len(path) < length:
                        continue
                else:
                    path = [(u + i * du, v + i * dv) for i in range(length)]
                if not all(p in cells and p not in knots for p in path):
                    continue
                if pins and any(p in pins for p in path[1:-1]):
                    continue
                for col in colors:
                    exp = expand_sym(ax, path, sym, u_dim)
                    ok = True
                    ws, wb = {}, {}
                    for eax, ecs in exp:
                        for idx, p in enumerate(ecs):
                            ch = col if len(col) == 1 else col[idx]
                            if p in chalk and chalk[p] != ch:
                                ok = False
                                break
                            if filigree.get(p) == eax:
                                ok = False
                                break
                            if eax == "slash":
                                if p in occ_s or p in ws:
                                    ok = False
                                    break
                                if p in occ_b:
                                    if p in contrast_beads:
                                        if occ_b[p] == ch:
                                            ok = False
                                            break
                                    elif p not in beads and occ_b[p] != ch:
                                        ok = False
                                        break
                                if p in wb:
                                    if p in contrast_beads:
                                        if wb[p] == ch:
                                            ok = False
                                            break
                                    elif p not in beads and wb[p] != ch:
                                        ok = False
                                        break
                                ws[p] = ch
                                if filigree.get(p) == "bslash":
                                    if p in occ_b or p in wb:
                                        ok = False
                                        break
                                    wb[p] = ch
                            else:
                                if p in occ_b or p in wb:
                                    ok = False
                                    break
                                if p in occ_s:
                                    if p in contrast_beads:
                                        if occ_s[p] == ch:
                                            ok = False
                                            break
                                    elif p not in beads and occ_s[p] != ch:
                                        ok = False
                                        break
                                if p in ws:
                                    if p in contrast_beads:
                                        if ws[p] == ch:
                                            ok = False
                                            break
                                    elif p not in beads and ws[p] != ch:
                                        ok = False
                                        break
                                wb[p] = ch
                                if filigree.get(p) == "slash":
                                    if p in occ_s or p in ws:
                                        ok = False
                                        break
                                    ws[p] = ch
                        if not ok:
                            break
                    if ok:
                        sig = (tuple(sorted(ws.items())), tuple(sorted(wb.items())))
                        if sig not in seen_sig:
                            seen_sig.add(sig)
                            cands.append((ws, wb))
        return cands

    all_cands = {bk: gen_candidates(bk) for bk in bobbins}
    s_index = {p: [] for p in cells}
    b_index = {p: [] for p in cells}
    for bk, cands in all_cands.items():
        for ws, wb in cands:
            for p in ws:
                s_index[p].append((bk, ws, wb))
            for p in wb:
                b_index[p].append((bk, ws, wb))
    avg_cands = sum(len(v) for v in all_cands.values()) / max(1, len(all_cands))
    need_s = {p for p in cells if p not in occ_s}
    need_b = {p for p in cells if p not in occ_b}
    nodes = [0]
    rem = dict(bobbins)

    def compat(ws, wb, cs, cb):
        for p, ch in ws.items():
            if p in cs:
                return False
            if p in cb:
                if p in contrast_beads:
                    if cb[p] == ch:
                        return False
                elif p not in beads and cb[p] != ch:
                    return False
        for p, ch in wb.items():
            if p in cb:
                return False
            if p in cs:
                if p in contrast_beads:
                    if cs[p] == ch:
                        return False
                elif p not in beads and cs[p] != ch:
                    return False
        return True

    def solve(cs, cb, ls, lb):
        if not ls and not lb:
            return True
        if nodes[0] >= 500:
            return False
        best = None
        for idx_map, slots in ((s_index, ls), (b_index, lb)):
            for p in slots:
                opts = []
                for bk, ws, wb in idx_map[p]:
                    if rem[bk] > 0 and compat(ws, wb, cs, cb):
                        opts.append((bk, ws, wb))
                if not opts:
                    return False
                if best is None or len(opts) < len(best):
                    best = opts
                    if len(best) == 1:
                        break
            if best is not None and len(best) == 1:
                break
        if best is None:
            return False
        if len(best) > 1:
            nodes[0] += 1
        for bk, ws, wb in best:
            rem[bk] -= 1
            for p, ch in ws.items():
                cs[p] = ch
            for p, ch in wb.items():
                cb[p] = ch
            if solve(cs, cb, ls - ws.keys(), lb - wb.keys()):
                return True
            for p in ws:
                del cs[p]
            for p in wb:
                del cb[p]
            rem[bk] += 1
            if nodes[0] >= 500:
                return False
        return False

    solve(dict(occ_s), dict(occ_b), need_s, need_b)
    has_var = any(len(bk[0]) > 1 for bk in bobbins)
    has_beads = len(beads) > 0
    has_contrast = len(contrast_beads) > 0
    has_chalk = len(chalk) > 0
    has_cutwork = len(cutwork) > 0
    has_pins = len(pins) > 0
    clue_cnt = len(lv.get("clue_strokes", []))
    score = (
        len(sols) * 1.15
        + len(bobbins) * 1.6
        + avg_cands * 0.45
        + (0.0 if nodes[0] == 0 else (3.5 + min(nodes[0], 500) ** 0.55 * 1.4))
        + (4.0 if clue_cnt == 0 else 0.0)
        + (3.0 if has_beads else 0.0)
        + (3.5 if has_contrast else 0.0)
        + (2.5 if has_chalk else 0.0)
        + (3.5 if has_var else 0.0)
        + (3.5 if has_cutwork else 0.0)
        + (3.0 if has_pins else 0.0)
    )
    tier = 1 if score < 21.0 else (2 if score < 33.0 else (3 if score < 50.0 else 4))
    return tier, round(score, 1)


def main():
    data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))
    counts = Counter()
    for lv in data["levels"]:
        tier, _score = compute_level_difficulty(lv)
        lv["difficulty"] = tier
        counts[tier] += 1
    write_levels_json(data, LEVELS_PATH)
    print("Stamped difficulty tiers across", len(data["levels"]), "levels:", sorted(counts.items()))


def check() -> int:
    """Exit non-zero if any stored difficulty tier disagrees with the solver-based score."""
    data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))
    stale = []
    for lv in data["levels"]:
        tier, score = compute_level_difficulty(lv)
        if tier != lv.get("difficulty"):
            stale.append(f"#{lv['id']} {lv['title']}: stored {lv.get('difficulty')}, computed {tier} (score {score})")
    if stale:
        print(f"FAIL: {len(stale)} stale difficulty tier(s) in {LEVELS_PATH.name}:")
        for line in stale:
            print("  " + line)
        return 1
    print(f"OK: all {len(data['levels'])} stored difficulty tiers match tools/compute_difficulty.py")
    return 0


if __name__ == "__main__":
    import sys

    if "--check" in sys.argv:
        raise SystemExit(check())
    main()
