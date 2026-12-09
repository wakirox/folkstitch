class_name LevelCatalog
extends RefCounted

## Loads all World Folk Embroidery collections and verified cross-stitch levels from
## res://assets/data/levels.json (v4) and provides shared compilation utilities for Daily Stars.

const LEVELS_JSON_PATH := "res://assets/data/levels.json"
const COLOR_ORDER := {"R": 0, "W": 1, "B": 2, "T": 3, "G": 4, "Y": 5, "K": 6}

static var _cache: Array[Dictionary] = []
static var _collections_cache: Array[Dictionary] = []
static var _loaded: bool = false

static func is_variegated(color_spec: String) -> bool:
	return color_spec.length() > 1

static func color_at(color_spec: String, idx: int) -> String:
	if color_spec.length() <= 1:
		return color_spec if color_spec.length() == 1 else "R"
	return color_spec.substr(clampi(idx, 0, color_spec.length() - 1), 1)

static func reverse_color(color_spec: String) -> String:
	var n := color_spec.length()
	if n <= 1:
		return color_spec
	var out := ""
	for i in range(n - 1, -1, -1):
		out += color_spec.substr(i, 1)
	return out

static func canon_bobbin_color(color_spec: String) -> String:
	if color_spec.length() <= 1:
		return color_spec
	var rev := reverse_color(color_spec)
	return color_spec if color_spec <= rev else rev

static func bobbin_key(color_spec: String, length: int) -> String:
	return "%s:%d" % [canon_bobbin_color(color_spec), length]

static func _ensure_loaded() -> void:
	if _loaded:
		return
	var f := FileAccess.open(LEVELS_JSON_PATH, FileAccess.READ)
	assert(f != null, "Missing res://assets/data/levels.json")
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	assert(typeof(parsed) == TYPE_DICTIONARY and parsed.has("levels"), "Invalid levels.json")

	_collections_cache.clear()
	for raw_col: Variant in parsed.get("collections", []):
		_collections_cache.append({
			"id": String(raw_col["id"]),
			"name": String(raw_col["name"]),
			"craft": String(raw_col["craft"]),
			"tagline": String(raw_col.get("tagline", "")),
			"accent": Color(String(raw_col.get("accent", "#A8231E"))),
			"showcase_level_id": int(raw_col.get("showcase_level_id", 1)),
		})
	if _collections_cache.is_empty():
		_collections_cache.append({
			"id": "romania",
			"name": "Romania",
			"craft": "Ia Românească",
			"tagline": "Traditional Romanian folk embroidery",
			"accent": Color("#A8231E"),
			"showcase_level_id": 30,
		})

	_cache.clear()
	var idx := 0
	for raw: Variant in parsed["levels"]:
		var entry := compile_entry(raw)
		entry["global_idx"] = idx
		_cache.append(entry)
		idx += 1
	_loaded = true

static func get_all() -> Array[Dictionary]:
	_ensure_loaded()
	return _cache

static func get_collections() -> Array[Dictionary]:
	_ensure_loaded()
	return _collections_cache

static func get_collection(col_id: String) -> Dictionary:
	_ensure_loaded()
	for c in _collections_cache:
		if String(c["id"]) == col_id:
			return c
	return _collections_cache[0]

static func get_collection_levels(col_id: String) -> Array[Dictionary]:
	_ensure_loaded()
	var out: Array[Dictionary] = []
	for lvl in _cache:
		if String(lvl["collection"]) == col_id:
			out.append(lvl)
	return out

static func get_level(idx: int) -> Dictionary:
	var all := get_all()
	return all[clampi(idx, 0, all.size() - 1)]

static func get_level_by_id(level_id: int) -> Dictionary:
	var all := get_all()
	for lvl in all:
		if int(lvl["id"]) == level_id:
			return lvl
	return all[0]

static func next_index_in_collection(global_idx: int) -> int:
	var all := get_all()
	if global_idx < 0 or global_idx >= all.size():
		return -1
	var col_id := String(all[global_idx]["collection"])
	for i in range(global_idx + 1, all.size()):
		if String(all[i]["collection"]) == col_id:
			return i
	return -1

static func count() -> int:
	return get_all().size()

static func compile_entry(raw: Dictionary) -> Dictionary:
	var uv: Array = raw["uv"]
	var u_size: int = int(raw["U"])
	var v_size: int = int(raw["V"])
	var cells: Dictionary = {}
	for u in range(u_size):
		var row_str: String = uv[u]
		for v in range(v_size):
			var ch := row_str.substr(v, 1)
			if ch != ".":
				cells[Vector2i(u, v)] = ch

	var beads: Dictionary = {}
	for b: Variant in raw.get("beads", []):
		beads[Vector2i(int(b[0]), int(b[1]))] = true

	var filigree: Dictionary = {}
	for fl: Variant in raw.get("filigree", []):
		filigree[Vector2i(int(fl[0]), int(fl[1]))] = String(fl[2])

	var knots: Dictionary = {}
	for kn: Variant in raw.get("knots", []):
		knots[Vector2i(int(kn[0]), int(kn[1]))] = true

	var sym: String = String(raw.get("symmetry", "mirror" if bool(raw.get("mirror", false)) else "none"))

	var clue_strokes: Array[Dictionary] = []
	for s: Variant in raw.get("clue_strokes", []):
		clue_strokes.append(_convert_stroke(s))

	var solution_strokes: Array[Dictionary] = []
	for s: Variant in raw.get("solution_strokes", []):
		solution_strokes.append(_convert_stroke(s))

	# Group bobbin tray counts by canonical "color:len" (supports both solid "R" and variegated "RRYY")
	var counts: Dictionary = {}
	var has_variegated := false
	for c_st in clue_strokes:
		if is_variegated(String(c_st["color"])):
			has_variegated = true
	for s in solution_strokes:
		var c_str := String(s["color"])
		if is_variegated(c_str):
			has_variegated = true
		var bkey := bobbin_key(c_str, int(s["len"]))
		counts[bkey] = int(counts.get(bkey, 0)) + 1

	var bobbin_groups: Array[Dictionary] = []
	for bkey: Variant in counts.keys():
		var parts: PackedStringArray = String(bkey).split(":")
		bobbin_groups.append({
			"key": bkey,
			"color": parts[0],
			"len": int(parts[1]),
			"total": int(counts[bkey]),
		})
	bobbin_groups.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var va := is_variegated(String(a["color"]))
		var vb := is_variegated(String(b["color"]))
		if va != vb:
			return not va
		var ca: int = COLOR_ORDER.get(color_at(String(a["color"]), 0), 99)
		var cb: int = COLOR_ORDER.get(color_at(String(b["color"]), 0), 99)
		if ca != cb:
			return ca < cb
		if int(a["len"]) != int(b["len"]):
			return int(a["len"]) > int(b["len"])
		return String(a["color"]) < String(b["color"])
	)

	return {
		"id": int(raw["id"]),
		"num": int(raw.get("num", raw["id"])),
		"collection": String(raw.get("collection", "romania")),
		"daily_key": String(raw.get("daily_key", "")),
		"chapter": String(raw["chapter"]),
		"mechanic": String(raw.get("mechanic", "classic")),
		"title": String(raw["title"]),
		"subtitle": String(raw["subtitle"]),
		"lore": String(raw.get("lore", "")),
		"U": u_size,
		"V": v_size,
		"cells": cells,
		"beads": beads,
		"filigree": filigree,
		"knots": knots,
		"mirror": sym != "none",
		"symmetry": sym,
		"clue_strokes": clue_strokes,
		"solution_strokes": solution_strokes,
		"bobbin_groups": bobbin_groups,
		"has_variegated": has_variegated,
	}

static func _convert_stroke(s: Dictionary) -> Dictionary:
	var vec_cells: Array[Vector2i] = []
	for p: Variant in s["cells"]:
		if p is Vector2i:
			vec_cells.append(p)
		else:
			vec_cells.append(Vector2i(int(p[0]), int(p[1])))
	return {
		"axis": String(s["axis"]),
		"color": String(s["color"]),
		"len": int(s["len"]),
		"cells": vec_cells,
	}
