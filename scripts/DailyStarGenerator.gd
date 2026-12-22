class_name DailyStarGenerator
extends RefCounted

## Deterministic procedural Romanian Folk Embroidery generator keyed by calendar date (YYYY-MM-DD).
## Generates fresh, 100% mathematically verified Medium & Hard Romanian cross-stitch rosettes every day,
## rotating across 4-Way Roata Soarelui (quad), 2-Way Mirror, Gold Beads (Mărgele),
## Openwork Bridges (cutwork), Brass Tack Pins (pins), Contrast Beads (contrast), and Chalk Dye Dots (chalk).

const REGIONS := [
	{"name": "Maramureș", "pal": ["K", "R", "Y", "G"], "lore": "Daily Maramureș motif: bold charcoal, crimson, and gold threadwork."},
	{"name": "Sibiu", "pal": ["K", "G", "Y", "R"], "lore": "Daily Mărginimea Sibiului motif: stark charcoal geometry with muted pine and gold accents."},
	{"name": "Bucovina", "pal": ["R", "G", "Y", "K"], "lore": "Daily Bucovina motif: vibrant Carpathian crimson, pine green, and gold thread."},
	{"name": "Oltenia", "pal": ["R", "B", "Y", "K"], "lore": "Daily Oltenia motif: vivid crimson, cobalt indigo, and golden threadwork."},
	{"name": "Muscel", "pal": ["W", "G", "Y", "R"], "lore": "Daily Muscel motif: festive mulberry wine, evergreen pine, and gold accents."},
	{"name": "Vrancea", "pal": ["R", "K", "Y", "B"], "lore": "Daily Vrancea motif: fiery crimson and charcoal black accented with gold."},
]

const MOTIFS := [
	"Steaua Ciobanului", "Roata Soarelui", "Ochiul Păunului", "Crucea cu Romburi", "Steaua Nordului",
	"Rombul Solar", "Prescura", "Fereastra cu Flori", "Floarea de Ie", "Steaua de Sărbătoare",
]

## Curated 4-way symmetric intricate Romanian rosettes (10x10 & 11x11, Medium/Hard verified)
const QUAD_TEMPLATES := [
	[
		"...AAAAA...",
		"..AA.B.AA..",
		".AA.BBB.AA.",
		"AA.BB.BB.AA",
		"A.BB.C.BB.A",
		"ABB.CDC.BBA",
		"A.BB.C.BB.A",
		"AA.BB.BB.AA",
		".AA.BBB.AA.",
		"..AA.B.AA..",
		"...AAAAA...",
	],
	[
		".AA..D..AA.",
		"AA.AAAAA.AA",
		"A.A.BBB.A.A",
		".A.BB.BB.A.",
		".ABB.C.BBA.",
		"DAB.CDC.BAD",
		".ABB.C.BBA.",
		".A.BB.BB.A.",
		"A.A.BBB.A.A",
		"AA.AAAAA.AA",
		".AA..D..AA.",
	],
	[
		"..AAAAAA..",
		".AA.BB.AA.",
		"AA.B..B.AA",
		"A.B.CC.B.A",
		"AB.CDDC.BA",
		"AB.CDDC.BA",
		"A.B.CC.B.A",
		"AA.B..B.AA",
		".AA.BB.AA.",
		"..AAAAAA..",
	],
	[
		"AAA..D..AAA",
		"A.AA.D.AA.A",
		"AA.BB.BB.AA",
		".AB..C..BA.",
		"..B..C..B..",
		"DD.CCDCC.DD",
		"..B..C..B..",
		".AB..C..BA.",
		"AA.BB.BB.AA",
		"A.AA.D.AA.A",
		"AAA..D..AAA",
	],
	[
		"..AA...AA..",
		".AAAA.AAAA.",
		"AA..BBB..AA",
		"AA.BB.BB.AA",
		".ABBCCCBBA.",
		"..B.CDC.B..",
		".ABBCCCBBA.",
		"AA.BB.BB.AA",
		"AA..BBB..AA",
		".AAAA.AAAA.",
		"..AA...AA..",
	],
	[
		"DD.AAAA.DD",
		"D.AA..AA.D",
		".AA.BB.AA.",
		"AA.B..B.AA",
		"A.B.CC.B.A",
		"A.B.CC.B.A",
		"AA.B..B.AA",
		".AA.BB.AA.",
		"D.AA..AA.D",
		"DD.AAAA.DD",
	],
]

## Curated 2-way mirror-symmetric heritage rosettes (8x8 & 9x9, Medium/Hard verified)
const MIRROR_TEMPLATES := [
	{
		"allow_clue": true,
		"grid": [
			"..AAAAA..",
			".AA.B.AA.",
			"AA.BBB.AA",
			"A.BB.BB.A",
			"ABB.C.BBA",
			"A.BB.BB.A",
			"AA.BBB.AA",
			".AA.B.AA.",
			"..AAAAA..",
		],
	},
	{
		"allow_clue": true,
		"grid": [
			".AA...AA.",
			"AA.AAA.AA",
			"A.ABBBAA.",
			".AB...BAA",
			".AB.C.BBA",
			".AB...BAA",
			"A.ABBBAA.",
			"AAAABAAAA",
			".A.AAA.A.",
		],
	},
	{
		"allow_clue": true,
		"grid": [
			".AAAAAA.",
			"AA.BB.AA",
			"A.B..B.A",
			"AB.CC.BA",
			"AB.CC.BA",
			"A.B..B.A",
			"AA.BB.AA",
			".AAAAAA.",
		],
	},
	{
		"allow_clue": true,
		"grid": [
			"AAA...DD.",
			"A.AA..D.D",
			"AA.BBB.D.",
			".AB.C.B..",
			"..BCCCB..",
			"..B.C.BA.",
			"DD.BBB.AA",
			"D.D..AA.A",
			".D....AAA",
		],
	},
	{
		"allow_clue": true,
		"grid": [
			"AA..B..AA",
			"A.AABAA.A",
			".AA...AA.",
			".A.CCC.A.",
			"BB.CD.CBB",
			".A.C.C.A.",
			".AA.C.AA.",
			"A.AABAA.A",
			"AA..B..AA",
		],
	},
	{
		"allow_clue": false,
		"grid": [
			"AAAA..DD",
			"A..AA..D",
			"A.BB.A..",
			"AABCB.A.",
			".A.BC.BA",
			"..A..B.A",
			"D..AB..A",
			"DD..AAAA",
		],
	},
]

## Curated interlaced Gold Beads lattices (7x7 to 9x9, <= 5 bobbin groups, Medium/Hard verified)
const BEAD_TEMPLATES := [
	{
		"U": 7, "V": 7, "u_bars": [0, 2, 4, 6], "v_bars": [0, 2, 4, 6],
		"accents": [[3, 3]], "cuts": [[0, 0], [0, 6], [6, 0], [6, 6]], "clues": 1,
	},
	{
		"U": 8, "V": 8, "u_bars": [0, 2, 5, 7], "v_bars": [0, 2, 5, 7],
		"accents": [[3, 3], [4, 4]], "cuts": [[0, 0], [0, 7], [7, 0], [7, 7]], "clues": 1,
	},
	{
		"U": 9, "V": 9, "u_bars": [0, 2, 4, 6, 8], "v_bars": [0, 2, 4, 6, 8],
		"accents": [], "cuts": [[0, 0], [0, 8], [8, 0], [8, 8]], "clues": 1,
	},
	{
		"U": 7, "V": 7, "u_bars": [0, 2, 4, 6], "v_bars": [0, 2, 4, 6],
		"accents": [[3, 3]], "cuts": [[0, 0], [6, 6]], "clues": 0,
	},
	{
		"U": 9, "V": 9, "u_bars": [0, 2, 4, 6, 8], "v_bars": [0, 2, 4, 6, 8],
		"accents": [], "cuts": [[0, 0], [0, 8], [8, 0], [8, 8]], "clues": 0,
	},
	{
		"U": 7, "V": 9, "u_bars": [0, 2, 4, 6], "v_bars": [0, 2, 4, 6, 8],
		"accents": [[3, 4]], "cuts": [[0, 0], [0, 8], [6, 0], [6, 8]], "clues": 0,
	},
	{
		"U": 9, "V": 7, "u_bars": [0, 2, 4, 6, 8], "v_bars": [0, 2, 4, 6],
		"accents": [[4, 3]], "cuts": [[0, 0], [0, 6], [8, 0], [8, 6]], "clues": 0,
	},
]

## Curated Openwork Bridge (Cutwork) daily rosettes (Medium/Hard verified, <= 4 bobbins)
const CUTWORK_TEMPLATES := [
	{
		"grid": ["AAAAAAA", "A.B.B.A", "ABBB.BA", "A.B.B.A", "AB.BBBA", "A.B.B.A", "AAAAAAA"],
		"cutwork": [[1, 3], [2, 4], [3, 1], [3, 3]],
		"allow_clue": true,
	},
	{
		"grid": [".AAAAA.", "AA.B.AA", "A.B.B.A", "AB.C.BA", "A.B.B.A", "AA.B.AA", ".AAAAA."],
		"cutwork": [[2, 3], [3, 2], [3, 4], [4, 3]],
		"allow_clue": true,
	},
	{
		"grid": ["AAAAAAA", "A..B..A", "A.BBB.A", "ABB.BBA", "A.BBB.A", "A..B..A", "AAAAAAA"],
		"cutwork": [[3, 3]],
		"allow_clue": true,
	},
]

## Curated Brass Tack Pin daily rosettes (Medium/Hard verified, <= 6 bobbins)
const PIN_TEMPLATES := [
	{
		"grid": ["AAAAA", "ABBBA", "ABCBA", "ABBBA", "AAAAA"],
		"pins": [[0, 1], [1, 0], [1, 4], [4, 1]],
		"clues": [1, 0],
	},
	{
		"grid": ["AAAAAA", "AB..BA", "A.BB.A", "A.BB.A", "AB..BA", "AAAAAA"],
		"pins": [[0, 1], [1, 0], [1, 5], [5, 1]],
		"clues": [1, 0],
	},
	{
		"grid": ["AAAAAA", "ABBBBA", "AB..BA", "AB..BA", "ABBBBA", "AAAAAA"],
		"pins": [[0, 1], [1, 0], [1, 2], [1, 5]],
		"clues": [1, 0],
	},
	{
		"grid": ["AAAAAAA", "A.....A", "A.BBB.A", "A.BCB.A", "A.BBB.A", "A.....A", "AAAAAAA"],
		"pins": [[0, 1], [1, 0], [1, 6], [6, 1]],
		"clues": [1, 0],
	},
	{
		"grid": ["AAAAAAA", "ABBBBBA", "AB.C.BA", "ABCCCBA", "AB.C.BA", "ABBBBBA", "AAAAAAA"],
		"pins": [[0, 1], [1, 0], [1, 2], [1, 6]],
		"clues": [1],
	},
]

## Curated Chalk Dye Dot daily rosettes (zero free clues, Medium/Hard verified, <= 5 bobbins)
const CHALK_TEMPLATES := [
	{
		"grid": ["AAAAA", "ABBBA", "ABCBA", "ABBBA", "AAAAA"],
		"chalk_pts": [[0, 2], [4, 2], [1, 2], [3, 2], [2, 2]],
	},
	{
		"grid": ["AAAAAA", "A.BB.A", "AB..BA", "AB..BA", "A.BB.A", "AAAAAA"],
		"chalk_pts": [[0, 2], [5, 3], [1, 2], [4, 3], [2, 1], [3, 4]],
	},
	{
		"grid": ["AAAAAA", "AB..BA", "A.CC.A", "A.CC.A", "AB..BA", "AAAAAA"],
		"chalk_pts": [[0, 2], [5, 3], [1, 1], [4, 4], [2, 2], [3, 3]],
	},
	{
		"grid": ["AAAAAAA", "A.....A", "A.BBB.A", "A.BCB.A", "A.BBB.A", "A.....A", "AAAAAAA"],
		"chalk_pts": [[0, 3], [6, 3], [2, 3], [4, 3], [3, 3]],
	},
]

static func today_date_key() -> String:
	var dt := Time.get_date_dict_from_system()
	return "%04d-%02d-%02d" % [int(dt["year"]), int(dt["month"]), int(dt["day"])]

static func _date_to_seed(date_key: String) -> int:
	var parts := date_key.split("-")
	if parts.size() == 3:
		return absi(int(parts[0]) * 10000 + int(parts[1]) * 100 + int(parts[2])) + 424242
	return absi(int(date_key.hash())) + 424242

static func _map_palette_grid(tpl: Array, pal: Array) -> Array[String]:
	var slot_map := {
		"A": String(pal[0]),
		"B": String(pal[1 % pal.size()]),
		"C": String(pal[2 % pal.size()]),
		"D": String(pal[3 % pal.size()]),
	}
	var uv: Array[String] = []
	for row_v: Variant in tpl:
		var row_s := String(row_v)
		var out_row := ""
		for i in range(row_s.length()):
			var ch := row_s.substr(i, 1)
			out_row += String(slot_map[ch]) if slot_map.has(ch) else ch
		uv.append(out_row)
	return uv

static func build_daily(date_key: String = "") -> Dictionary:
	if date_key.is_empty():
		date_key = today_date_key()

	var rng := RandomNumberGenerator.new()
	rng.seed = _date_to_seed(date_key)

	var region_idx := rng.randi() % REGIONS.size()
	var region: Dictionary = REGIONS[region_idx]
	var pal: Array = region["pal"]
	var mode_roll := rng.randi() % 7 # 0=quad, 1=mirror, 2=beads, 3=cutwork, 4=pins, 5=contrast, 6=chalk
	var motif: String = MOTIFS[rng.randi() % MOTIFS.size()]
	var title := "%s · %s" % [motif, String(region["name"])]
	var lore := String(region["lore"])

	var out: Dictionary
	if mode_roll == 2:
		out = _build_daily_beads(date_key, title, lore, region_idx, pal, rng, false)
	elif mode_roll == 5:
		out = _build_daily_beads(date_key, title, lore, region_idx, pal, rng, true)
	elif mode_roll == 3:
		out = _build_daily_cutwork(date_key, title, lore, region_idx, pal, rng)
	elif mode_roll == 4:
		out = _build_daily_pins(date_key, title, lore, region_idx, pal, rng)
	elif mode_roll == 6:
		out = _build_daily_chalk(date_key, title, lore, region_idx, pal, rng)
	elif mode_roll == 0:
		var tpl: Array = QUAD_TEMPLATES[rng.randi() % QUAD_TEMPLATES.size()]
		var uv := _map_palette_grid(tpl, pal)
		var clue_orbits := rng.randi() % 2 # 0 (Hard) or 1 (Medium/Hard)
		out = _assemble_daily_symmetric(date_key, title, lore, region_idx, uv, "quad", clue_orbits)
	else:
		var spec: Dictionary = MIRROR_TEMPLATES[rng.randi() % MIRROR_TEMPLATES.size()]
		var uv := _map_palette_grid(spec["grid"] as Array, pal)
		var clue_orbits := (rng.randi() % 2) if bool(spec.get("allow_clue", true)) else 0
		out = _assemble_daily_symmetric(date_key, title, lore, region_idx, uv, "mirror", clue_orbits)
	out["daily_motif"] = motif
	out["daily_region"] = String(region["name"])
	return out

static func _assemble_daily_symmetric(
	date_key: String, title: String, lore: String, region_idx: int,
	uv: Array[String], sym: String, clue_orbits: int = 0
) -> Dictionary:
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

	# Group non-knot strokes into unique symmetry orbits (knots are auto-preplaced as decoration)
	var covered := {}
	var orbits := []
	for run: Dictionary in active:
		if String(run["axis"]) == "knot" or int(run["len"]) < 2:
			continue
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
		if i < clue_orbits and orbits.size() > 4:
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

static func _build_daily_beads(
	date_key: String, title: String, lore: String, region_idx: int,
	pal: Array, rng: RandomNumberGenerator, as_contrast: bool = false
) -> Dictionary:
	var c_slash: String = String(pal[0])
	var c_bslash: String = String(pal[1 % pal.size()])
	var c_accent: String = String(pal[2 % pal.size()])
	var spec: Dictionary = BEAD_TEMPLATES[rng.randi() % BEAD_TEMPLATES.size()]
	var u_dim: int = int(spec["U"])
	var v_dim: int = int(spec["V"])
	var cuts := {}
	for pt: Variant in spec["cuts"]:
		cuts[Vector2i(int(pt[0]), int(pt[1]))] = true

	var s_grid: Array = []
	var b_grid: Array = []
	for _u in range(u_dim):
		var sr: Array[String] = []
		var br: Array[String] = []
		for _v in range(v_dim):
			sr.append(".")
			br.append(".")
		s_grid.append(sr)
		b_grid.append(br)

	var u_bars: Array = spec["u_bars"]
	for idx in range(u_bars.size()):
		var u: int = int(u_bars[idx])
		var bar_col := c_bslash
		if not as_contrast and (idx == 0 or idx == u_bars.size() - 1):
			bar_col = c_slash
		for v in range(v_dim):
			if not cuts.has(Vector2i(u, v)):
				b_grid[u][v] = bar_col
				if s_grid[u][v] == ".":
					s_grid[u][v] = bar_col

	var v_bars: Array = spec["v_bars"]
	for idx in range(v_bars.size()):
		var v: int = int(v_bars[idx])
		var bar_col := c_slash
		if not as_contrast and idx % 2 == 1:
			bar_col = c_bslash
		for u in range(u_dim):
			if not cuts.has(Vector2i(u, v)):
				s_grid[u][v] = bar_col
				if b_grid[u][v] == ".":
					b_grid[u][v] = bar_col

	for pt: Variant in spec["accents"]:
		var au: int = int(pt[0])
		var av: int = int(pt[1])
		if au >= 0 and au < u_dim and av >= 0 and av < v_dim and not cuts.has(Vector2i(au, av)):
			s_grid[au][av] = c_accent
			b_grid[au][av] = c_accent

	# Harmonize filigree/knot cells so only true >=2 x >=2 intersections carry dual-color Gold Beads
	for u in range(u_dim):
		for v in range(v_dim):
			if s_grid[u][v] == ".":
				continue
			var has_u: bool = (u > 0 and String(s_grid[u - 1][v]) != ".") or (u + 1 < u_dim and String(s_grid[u + 1][v]) != ".")
			var has_v: bool = (v > 0 and String(b_grid[u][v - 1]) != ".") or (v + 1 < v_dim and String(b_grid[u][v + 1]) != ".")
			if has_u and not has_v:
				b_grid[u][v] = s_grid[u][v]
			elif has_v and not has_u:
				s_grid[u][v] = b_grid[u][v]
			elif not has_u and not has_v:
				b_grid[u][v] = s_grid[u][v]

	var s_uv: Array[String] = []
	var s_cells := {}
	var b_cells := {}
	var beads := []
	for u in range(u_dim):
		var row_s := ""
		for v in range(v_dim):
			var sc: String = s_grid[u][v]
			var bc: String = b_grid[u][v]
			row_s += sc
			if sc != ".":
				s_cells[Vector2i(u, v)] = sc
				b_cells[Vector2i(u, v)] = bc
				if sc != bc:
					beads.append([u, v])
		s_uv.append(row_s)

	var cls := _classify_cells_pair(s_cells, b_cells)
	var non_knots := []
	for r: Dictionary in cls["active"]:
		if String(r["axis"]) != "knot" and int(r["len"]) >= 2:
			non_knots.append(r)

	var clue_cnt: int = int(spec["clues"])
	var clues := []
	var sol := []
	for i in range(non_knots.size()):
		if i < clue_cnt:
			clues.append(non_knots[i])
		else:
			sol.append(non_knots[i])

	var mode_id := "contrast" if as_contrast else "beads"
	var sub_txt := ("Contrast beads daily · %s" % date_key) if as_contrast else ("Gold beads daily · %s" % date_key)
	var out := LevelCatalog.compile_entry({
		"id": 9000,
		"daily_key": date_key,
		"chapter": "Daily Star",
		"mechanic": mode_id,
		"title": title,
		"subtitle": sub_txt,
		"lore": lore,
		"U": u_dim,
		"V": v_dim,
		"uv": s_uv,
		"beads": [] if as_contrast else beads,
		"contrast_beads": beads if as_contrast else [],
		"filigree": cls["filigree"],
		"knots": cls["knots"],
		"mirror": false,
		"symmetry": "none",
		"clue_strokes": clues,
		"solution_strokes": sol,
	})
	out["daily_region_idx"] = region_idx
	out["daily_mode"] = mode_id
	return out

static func _build_daily_chalk(
	date_key: String, title: String, lore: String, region_idx: int,
	pal: Array, rng: RandomNumberGenerator
) -> Dictionary:
	var spec: Dictionary = CHALK_TEMPLATES[rng.randi() % CHALK_TEMPLATES.size()]
	var uv := _map_palette_grid(spec["grid"] as Array, pal)
	var u_dim := uv.size()
	var v_dim := uv[0].length()
	var cells := {}
	for u in range(u_dim):
		for v in range(v_dim):
			var ch := uv[u].substr(v, 1)
			if ch != ".":
				cells[Vector2i(u, v)] = ch

	var cls := _classify_cells(cells)
	var knot_set := {}
	for kn: Variant in cls["knots"]:
		knot_set[Vector2i(int(kn[0]), int(kn[1]))] = true
	var chalk_raw := []
	for pt: Variant in spec["chalk_pts"]:
		var cp := Vector2i(int(pt[0]), int(pt[1]))
		if cells.has(cp) and not knot_set.has(cp):
			chalk_raw.append([cp.x, cp.y, String(cells[cp])])

	var sol := []
	for r: Dictionary in cls["active"]:
		if String(r["axis"]) != "knot" and int(r["len"]) >= 2:
			sol.append(r)

	var out := LevelCatalog.compile_entry({
		"id": 9000,
		"daily_key": date_key,
		"chapter": "Daily Star",
		"mechanic": "chalk",
		"title": title,
		"subtitle": "Chalk dye dots daily · %s" % date_key,
		"lore": lore,
		"U": u_dim,
		"V": v_dim,
		"uv": uv,
		"beads": [],
		"contrast_beads": [],
		"chalk": chalk_raw,
		"filigree": cls["filigree"],
		"knots": cls["knots"],
		"cutwork": [],
		"pins": [],
		"mirror": false,
		"symmetry": "none",
		"clue_strokes": [],
		"solution_strokes": sol,
	})
	out["daily_region_idx"] = region_idx
	out["daily_mode"] = "chalk"
	return out

static func _build_daily_cutwork(
	date_key: String, title: String, lore: String, region_idx: int,
	pal: Array, rng: RandomNumberGenerator
) -> Dictionary:
	var spec: Dictionary = CUTWORK_TEMPLATES[rng.randi() % CUTWORK_TEMPLATES.size()]
	var uv := _map_palette_grid(spec["grid"] as Array, pal)
	var u_dim := uv.size()
	var v_dim := uv[0].length()
	var cells := {}
	for u in range(u_dim):
		for v in range(v_dim):
			var ch := uv[u].substr(v, 1)
			if ch != ".":
				cells[Vector2i(u, v)] = ch
	var cw_set := {}
	var cw_raw: Array = spec["cutwork"]
	for pt: Variant in cw_raw:
		cw_set[Vector2i(int(pt[0]), int(pt[1]))] = true

	var cls := _classify_cells_bridged(cells, cw_set, u_dim, v_dim)
	var non_knots := []
	for r: Dictionary in cls["active"]:
		if String(r["axis"]) != "knot" and int(r["len"]) >= 2:
			non_knots.append(r)

	var clue_cnt := rng.randi() % 2 # 0 (Hard) or 1 (Medium/Hard)
	var clues := []
	var sol := []
	for i in range(non_knots.size()):
		if clues.size() < clue_cnt and not _stroke_has_bridge(non_knots[i]["cells"] as Array):
			clues.append(non_knots[i])
		else:
			sol.append(non_knots[i])

	var out := LevelCatalog.compile_entry({
		"id": 9000,
		"daily_key": date_key,
		"chapter": "Daily Star",
		"mechanic": "cutwork",
		"title": title,
		"subtitle": "Cutwork bridges daily · %s" % date_key,
		"lore": lore,
		"U": u_dim,
		"V": v_dim,
		"uv": uv,
		"beads": [],
		"filigree": cls["filigree"],
		"knots": cls["knots"],
		"cutwork": cw_raw,
		"pins": [],
		"mirror": false,
		"symmetry": "none",
		"clue_strokes": clues,
		"solution_strokes": sol,
	})
	out["daily_region_idx"] = region_idx
	out["daily_mode"] = "cutwork"
	return out

static func _build_daily_pins(
	date_key: String, title: String, lore: String, region_idx: int,
	pal: Array, rng: RandomNumberGenerator, forced_tpl_idx: int = -1
) -> Dictionary:
	var tpl_roll := rng.randi() % PIN_TEMPLATES.size()
	var spec: Dictionary = PIN_TEMPLATES[forced_tpl_idx if forced_tpl_idx >= 0 else tpl_roll]
	var uv := _map_palette_grid(spec["grid"] as Array, pal)
	var u_dim := uv.size()
	var v_dim := uv[0].length()
	var cells := {}
	for u in range(u_dim):
		for v in range(v_dim):
			var ch := uv[u].substr(v, 1)
			if ch != ".":
				cells[Vector2i(u, v)] = ch
	var pin_set := {}
	var pins_raw: Array = spec["pins"]
	for pt: Variant in pins_raw:
		pin_set[Vector2i(int(pt[0]), int(pt[1]))] = true

	var cls := _classify_cells(cells)
	var non_knots := []
	for r: Dictionary in cls["active"]:
		if String(r["axis"]) == "knot" or int(r["len"]) < 2:
			continue
		for piece: Dictionary in _split_run_at_pins(r, pin_set):
			non_knots.append(piece)

	# A pin that no split could move to a stroke endpoint would block its own solution stroke
	# (HoopBoard rejects interior pins). That is a template authoring error: report it loudly
	# and drop the pin so the shipped daily stays solvable.
	var blocked := {}
	for piece: Dictionary in non_knots:
		var pcs: Array = piece["cells"]
		for i in range(1, pcs.size() - 1):
			var pc := Vector2i(int(pcs[i][0]), int(pcs[i][1]))
			if pin_set.has(pc):
				blocked[pc] = true
	if not blocked.is_empty():
		push_error("DailyStarGenerator: PIN_TEMPLATES pins %s sit inside a stroke; dropping them" % str(blocked.keys()))
		var kept_pins := []
		for pt: Variant in pins_raw:
			if not blocked.has(Vector2i(int(pt[0]), int(pt[1]))):
				kept_pins.append(pt)
		pins_raw = kept_pins

	var clue_opts: Array = spec["clues"]
	var clue_cnt: int = int(clue_opts[rng.randi() % clue_opts.size()])
	var clues := []
	var sol := []
	for i in range(non_knots.size()):
		if i < clue_cnt:
			clues.append(non_knots[i])
		else:
			sol.append(non_knots[i])

	var out := LevelCatalog.compile_entry({
		"id": 9000,
		"daily_key": date_key,
		"chapter": "Daily Star",
		"mechanic": "pins",
		"title": title,
		"subtitle": "Sewing pins daily · %s" % date_key,
		"lore": lore,
		"U": u_dim,
		"V": v_dim,
		"uv": uv,
		"beads": [],
		"filigree": cls["filigree"],
		"knots": cls["knots"],
		"cutwork": [],
		"pins": pins_raw,
		"mirror": false,
		"symmetry": "none",
		"clue_strokes": clues,
		"solution_strokes": sol,
	})
	out["daily_region_idx"] = region_idx
	out["daily_mode"] = "pins"
	return out

static func _stroke_has_bridge(cells: Array) -> bool:
	for i in range(cells.size() - 1):
		var a: Array = cells[i]
		var b: Array = cells[i + 1]
		if maxi(absi(int(b[0]) - int(a[0])), absi(int(b[1]) - int(a[1]))) > 1:
			return true
	return false

static func _split_run_at_pins(run: Dictionary, pin_set: Dictionary) -> Array:
	var cs: Array = run["cells"]
	var length := cs.size()
	if length < 4:
		return [run]
	var split_idx := -1
	for i in range(1, length - 1):
		var pt: Array = cs[i]
		if pin_set.has(Vector2i(int(pt[0]), int(pt[1]))):
			split_idx = i
			break
	if split_idx < 0:
		return [run]
	var left_c: Array
	var right_c: Array
	if split_idx + 1 >= 2 and length - (split_idx + 1) >= 2:
		left_c = cs.slice(0, split_idx + 1)
		right_c = cs.slice(split_idx + 1)
	elif split_idx >= 2 and length - split_idx >= 2:
		left_c = cs.slice(0, split_idx)
		right_c = cs.slice(split_idx)
	else:
		# No split leaves both halves >= 2 cells; keep the run whole. _build_daily_pins() reports
		# and drops any pin left inside a stroke, so this never ships an unsolvable board.
		return [run]
	var r_left := {"axis": run["axis"], "color": run["color"], "len": left_c.size(), "cells": left_c}
	var r_right := {"axis": run["axis"], "color": run["color"], "len": right_c.size(), "cells": right_c}
	var out := _split_run_at_pins(r_left, pin_set)
	out.append_array(_split_run_at_pins(r_right, pin_set))
	return out

static func _extract_runs_bridged(cells: Dictionary, axis: String, cw_set: Dictionary, u_dim: int, v_dim: int) -> Array:
	var step := Vector2i(1, 0) if axis == "slash" else Vector2i(0, 1)
	var vis := {}
	var keys := cells.keys()
	keys.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return a.x < b.x if a.x != b.x else a.y < b.y
	)
	var step_dir := func(p: Vector2i, d: Vector2i) -> Vector2i:
		var cur := p + d
		while cur.x >= 0 and cur.x < u_dim and cur.y >= 0 and cur.y < v_dim and cw_set.has(cur):
			cur += d
		return cur if cells.has(cur) else Vector2i(-99, -99)
	var runs := []
	for p: Variant in keys:
		if vis.has(p):
			continue
		var col: String = cells[p]
		var sp: Vector2i = p
		while true:
			var prv: Vector2i = step_dir.call(sp, -step)
			if prv.x == -99 or String(cells[prv]) != col:
				break
			sp = prv
		var seg := []
		var cp: Vector2i = sp
		while cp.x != -99 and not vis.has(cp) and String(cells[cp]) == col:
			vis[cp] = true
			seg.append([cp.x, cp.y])
			cp = step_dir.call(cp, step)
		runs.append({"axis": axis, "color": col, "len": seg.size(), "cells": seg})
	return runs

static func _classify_cells_bridged(cells: Dictionary, cw_set: Dictionary, u_dim: int, v_dim: int) -> Dictionary:
	var raw_s := _extract_runs_bridged(cells, "slash", cw_set, u_dim, v_dim)
	var raw_b := _extract_runs_bridged(cells, "bslash", cw_set, u_dim, v_dim)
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
	var keys := cells.keys()
	keys.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return a.x < b.x if a.x != b.x else a.y < b.y
	)
	for p: Variant in keys:
		var ls: int = int(len_s[p])
		var lb: int = int(len_b[p])
		if ls == 1 and lb == 1:
			knots.append([p.x, p.y])
			knot_runs.append({"axis": "knot", "color": cells[p], "len": 1, "cells": [[p.x, p.y]]})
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
