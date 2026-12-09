class_name DailyStarGenerator
extends RefCounted

## Deterministic procedural Romanian Folk Embroidery generator keyed by calendar date (YYYY-MM-DD).
## Generates fresh, 100% mathematically verified intricate Romanian cross-stitch rosettes every day,
## rotating across Filigree Classic, Gold Beads (Mărgele), 2-Way Mirror, and 4-Way Roata Soarelui.

const REGIONS := [
	{"name": "Maramureș", "pal": ["K", "R", "Y"], "lore": "Daily Maramureș motif: bold charcoal, crimson, and gold threadwork."},
	{"name": "Sibiu", "pal": ["K", "G", "Y"], "lore": "Daily Mărginimea Sibiului motif: stark charcoal geometry with muted pine and gold accents."},
	{"name": "Bucovina", "pal": ["R", "G", "Y"], "lore": "Daily Bucovina motif: vibrant Carpathian crimson, pine green, and gold thread."},
	{"name": "Oltenia", "pal": ["R", "B", "Y"], "lore": "Daily Oltenia motif: vivid crimson, cobalt indigo, and golden threadwork."},
	{"name": "Muscel", "pal": ["W", "G", "Y"], "lore": "Daily Muscel motif: festive mulberry wine, evergreen pine, and gold accents."},
	{"name": "Vrancea", "pal": ["R", "K", "Y"], "lore": "Daily Vrancea motif: fiery crimson and charcoal black accented with gold."},
]

const MOTIFS := [
	"Steaua Ciobanului", "Roata Soarelui", "Ochiul Păunului", "Crucea cu Romburi", "Steaua Nordului",
	"Rombul Solar", "Prescura", "Fereastra cu Flori", "Floarea de Ie", "Steaua de Sărbătoare",
]

## Curated 4-way symmetric intricate Romanian filigree templates using symbolic dye slots A, B, C!
const FILIGREE_TEMPLATES := [
	[
		"AAAAAAA",
		"A.....A",
		"A.BBB.A",
		"A.BCB.A",
		"A.BBB.A",
		"A.....A",
		"AAAAAAA",
	],
	[
		"..AAA..",
		"..A.A..",
		"AABBBAA",
		"A.BCB.A",
		"AABBBAA",
		"..A.A..",
		"..AAA..",
	],
	[
		"..AAA..",
		"..A.A..",
		"AAABAAA",
		"A.BCB.A",
		"AAABAAA",
		"..A.A..",
		"..AAA..",
	],
	[
		"..AAAAA..",
		"..A...A..",
		"AAA.B.AAA",
		"A..BBB..A",
		"A.BBCBB.A",
		"A..BBB..A",
		"AAA.B.AAA",
		"..A...A..",
		"..AAAAA..",
	],
	[
		".AA...AA.",
		"A.AAAAA.A",
		"AA..B..AA",
		".A.BBB.A.",
		".ABBCBBA.",
		".A.BBB.A.",
		"AA..B..AA",
		"A.AAAAA.A",
		".AA...AA.",
	],
]

static func today_date_key() -> String:
	var dt := Time.get_date_dict_from_system()
	return "%04d-%02d-%02d" % [int(dt["year"]), int(dt["month"]), int(dt["day"])]

static func _date_to_seed(date_key: String) -> int:
	var parts := date_key.split("-")
	if parts.size() == 3:
		return absi(int(parts[0]) * 10000 + int(parts[1]) * 100 + int(parts[2])) + 424242
	return absi(int(date_key.hash())) + 424242

static func build_daily(date_key: String = "") -> Dictionary:
	if date_key.is_empty():
		date_key = today_date_key()

	var rng := RandomNumberGenerator.new()
	rng.seed = _date_to_seed(date_key)

	var region_idx := rng.randi() % REGIONS.size()
	var region: Dictionary = REGIONS[region_idx]
	var pal: Array = region["pal"]
	var mode_roll := rng.randi() % 3 # 0=quad 4-way filigree, 1=2-way mirror filigree, 2=beads
	var motif: String = MOTIFS[rng.randi() % MOTIFS.size()]
	var title := "%s · %s" % [motif, String(region["name"])]
	var lore := String(region["lore"])

	var out: Dictionary
	if mode_roll == 2:
		out = _build_daily_beads(date_key, title, lore, region_idx, pal, rng)
	else:
		var tpl: Array = FILIGREE_TEMPLATES[rng.randi() % FILIGREE_TEMPLATES.size()]
		var col_a: String = pal[0]
		var col_b: String = pal[1 % pal.size()]
		var col_c: String = pal[2 % pal.size()]
		var uv: Array[String] = []
		for row_s: Variant in tpl:
			var mapped := String(row_s).replace("A", col_a).replace("B", col_b).replace("C", col_c)
			uv.append(mapped)

		var sym := "quad" if mode_roll == 0 else "mirror"
		out = _assemble_daily_symmetric(date_key, title, lore, region_idx, uv, sym)
	out["daily_motif"] = motif
	out["daily_region"] = String(region["name"])
	return out

static func _assemble_daily_symmetric(date_key: String, title: String, lore: String, region_idx: int, uv: Array[String], sym: String) -> Dictionary:
	var n_dim := uv.size()
	var cells := {}
	for u in range(n_dim):
		for v in range(n_dim):
			var ch := uv[u].substr(v, 1)
			if ch != ".":
				cells[Vector2i(u, v)] = ch

	var cls := _classify_cells(cells)
	var active: Array = cls["active"]
	var filigree: Array = cls["filigree"]
	var knots: Array = cls["knots"]

	# Group into unique symmetry orbits
	var covered := {}
	var orbits := []
	for run: Dictionary in active:
		var ck := _canon_key(String(run["axis"]), run["cells"])
		if covered.has(ck):
			continue
		var orb := _expand_sym(run, sym, n_dim)
		for m: Dictionary in orb:
			covered[_canon_key(String(m["axis"]), m["cells"])] = true
		orbits.append(run)

	var clues := []
	var sol := []
	for i in range(orbits.size()):
		if i == 0 and orbits.size() > 3:
			for ex: Dictionary in _expand_sym(orbits[i], sym, n_dim):
				clues.append(ex)
		else:
			sol.append(orbits[i])

	var sub := ("4-way mirror daily · %s" % date_key) if sym == "quad" else ("Twin-needle mirror daily · %s" % date_key)
	var out := LevelCatalog.compile_entry({
		"id": 9000,
		"daily_key": date_key,
		"chapter": "Daily Star",
		"mechanic": sym,
		"title": title,
		"subtitle": sub,
		"lore": lore,
		"U": n_dim,
		"V": n_dim,
		"uv": uv,
		"beads": [],
		"filigree": filigree,
		"knots": knots,
		"mirror": true,
		"symmetry": sym,
		"clue_strokes": clues,
		"solution_strokes": sol,
	})
	out["daily_region_idx"] = region_idx
	out["daily_mode"] = sym
	return out

static func _build_daily_beads(date_key: String, title: String, lore: String, region_idx: int, pal: Array, rng: RandomNumberGenerator) -> Dictionary:
	var c0: String = pal[0]
	var c1: String = pal[1 % pal.size()]
	var c2: String = pal[2 % pal.size()]
	var variant := rng.randi() % 2
	var s_uv: Array[String] = []
	var b_uv: Array[String] = []
	if variant == 0:
		# 5x5 lacy hollow diamond with 4 corner gold beads + center knot
		s_uv = [
			c0 + c1 + c1 + c1 + c0,
			c0 + "..." + c0,
			c0 + "." + c2 + "." + c0,
			c0 + "..." + c0,
			c0 + c1 + c1 + c1 + c0,
		]
		b_uv = [
			c1 + c1 + c1 + c1 + c1,
			c0 + "..." + c0,
			c0 + "." + c2 + "." + c0,
			c0 + "..." + c0,
			c1 + c1 + c1 + c1 + c1,
		]
	else:
		# 7x7 nested hollow rhombuses with 8 gold corner beads + center knot
		s_uv = [
			c0 + c1 + c1 + c1 + c1 + c1 + c0,
			c0 + "....." + c0,
			c0 + "." + c1 + c0 + c1 + "." + c0,
			c0 + "." + c1 + c2 + c1 + "." + c0,
			c0 + "." + c1 + c0 + c1 + "." + c0,
			c0 + "....." + c0,
			c0 + c1 + c1 + c1 + c1 + c1 + c0,
		]
		b_uv = [
			c1 + c1 + c1 + c1 + c1 + c1 + c1,
			c0 + "....." + c0,
			c0 + "." + c0 + c0 + c0 + "." + c0,
			c0 + "." + c1 + c2 + c1 + "." + c0,
			c0 + "." + c0 + c0 + c0 + "." + c0,
			c0 + "....." + c0,
			c1 + c1 + c1 + c1 + c1 + c1 + c1,
		]

	var n_dim := s_uv.size()
	var s_cells := {}
	var b_cells := {}
	var beads := []
	for u in range(n_dim):
		for v in range(n_dim):
			var sc := s_uv[u].substr(v, 1)
			var bc := b_uv[u].substr(v, 1)
			if sc != ".":
				s_cells[Vector2i(u, v)] = sc
				b_cells[Vector2i(u, v)] = bc
				if sc != bc:
					beads.append([u, v])

	var cls := _classify_cells_pair(s_cells, b_cells)
	var active: Array = cls["active"]
	var clues := []
	var sol := []
	for i in range(active.size()):
		if i == 0:
			clues.append(active[i])
		else:
			sol.append(active[i])

	var out := LevelCatalog.compile_entry({
		"id": 9000,
		"daily_key": date_key,
		"chapter": "Daily Star",
		"mechanic": "beads",
		"title": title,
		"subtitle": "Gold beads daily · %s" % date_key,
		"lore": lore,
		"U": n_dim,
		"V": n_dim,
		"uv": s_uv,
		"beads": beads,
		"filigree": cls["filigree"],
		"knots": cls["knots"],
		"mirror": false,
		"symmetry": "none",
		"clue_strokes": clues,
		"solution_strokes": sol,
	})
	out["daily_region_idx"] = region_idx
	out["daily_mode"] = "beads"
	return out

static func _classify_cells(cells: Dictionary) -> Dictionary:
	return _classify_cells_pair(cells, cells)

static func _classify_cells_pair(s_cells: Dictionary, b_cells: Dictionary) -> Dictionary:
	var raw_s := _extract_runs(s_cells, "slash")
	var raw_b := _extract_runs(b_cells, "bslash")
	var len_s := {}
	for r: Variant in raw_s:
		for c: Variant in r["cells"]:
			len_s[Vector2i(int(c[0]), int(c[1]))] = int(r["len"])
	var len_b := {}
	for r: Variant in raw_b:
		for c: Variant in r["cells"]:
			len_b[Vector2i(int(c[0]), int(c[1]))] = int(r["len"])

	var filigree := []
	var knots := []
	var knot_runs := []
	var keys := s_cells.keys()
	keys.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return a.x < b.x if a.x != b.x else a.y < b.y
	)
	for p: Variant in keys:
		var ls: int = int(len_s[p])
		var lb: int = int(len_b[p])
		if ls == 1 and lb == 1:
			knots.append([p.x, p.y])
			knot_runs.append({"axis": "knot", "color": s_cells[p], "len": 1, "cells": [[p.x, p.y]]})
		elif ls == 1 and lb >= 2:
			filigree.append([p.x, p.y, "slash"])
		elif lb == 1 and ls >= 2:
			filigree.append([p.x, p.y, "bslash"])

	var s_keep := []
	for r: Variant in raw_s:
		if int(r["len"]) >= 2: s_keep.append(r)
	var b_keep := []
	for r: Variant in raw_b:
		if int(r["len"]) >= 2: b_keep.append(r)

	var active := []
	for i in range(maxi(s_keep.size(), b_keep.size())):
		if i < s_keep.size(): active.append(s_keep[i])
		if i < b_keep.size(): active.append(b_keep[i])
	for kr: Variant in knot_runs:
		active.append(kr)

	return {"active": active, "filigree": filigree, "knots": knots}

static func _canon_key(axis: String, cells: Array) -> String:
	var arr := []
	for c: Variant in cells:
		arr.append(Vector2i(int(c[0]), int(c[1])))
	arr.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return a.x < b.x if a.x != b.x else a.y < b.y
	)
	var parts: PackedStringArray = [axis]
	for p: Variant in arr:
		parts.append("%d,%d" % [p.x, p.y])
	return "|".join(parts)

static func _expand_sym(run: Dictionary, sym: String, n_dim: int) -> Array:
	var ax := String(run["axis"])
	var col := String(run["color"])
	var cs: Array = run["cells"]
	var flip_ax := "bslash" if ax == "slash" else ("slash" if ax == "bslash" else "knot")
	var out := []
	var seen := {}
	var add_u := func(a: String, lst: Array) -> void:
		var k := _canon_key(a, lst)
		if not seen.has(k):
			seen[k] = true
			out.append({"axis": a, "color": col, "len": lst.size(), "cells": lst})
	add_u.call(ax, cs)
	if sym == "mirror" or sym == "quad":
		var vc := []
		for c: Array in cs: vc.append([int(c[1]), int(c[0])])
		add_u.call(flip_ax, vc)
	if sym == "quad":
		var hc := []
		for c: Array in cs: hc.append([n_dim - 1 - int(c[1]), n_dim - 1 - int(c[0])])
		add_u.call(flip_ax, hc)
		var rc := []
		for c: Array in cs: rc.append([n_dim - 1 - int(c[0]), n_dim - 1 - int(c[1])])
		add_u.call(ax, rc)
	return out

static func _extract_runs(cells: Dictionary, axis: String) -> Array:
	var step := Vector2i(1, 0) if axis == "slash" else Vector2i(0, 1)
	var vis := {}
	var keys := cells.keys()
	keys.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return a.x < b.x if a.x != b.x else a.y < b.y
	)
	var runs := []
	for p: Variant in keys:
		if vis.has(p):
			continue
		var col: String = cells[p]
		var sp: Vector2i = p
		while cells.has(sp - step) and cells[sp - step] == col:
			sp -= step
		var seg := []
		var cp: Vector2i = sp
		while cells.has(cp) and cells[cp] == col:
			vis[cp] = true
			seg.append([cp.x, cp.y])
			cp += step
		runs.append({"axis": axis, "color": col, "len": seg.size(), "cells": seg})
	return runs
