extends SceneTree

## Pattern uniqueness & Gold Bead engagement audit for Folkstitch.
## Catches patterns that look "different" by name/palette/orientation but are structurally the same,
## and ensures Gold Bead puzzles always mix selective beads with real non-beaded color constraints:
##   1. Exact D4 silhouette duplicates (same shape up to 90/180/270 deg rotation, flip, or transpose)
##   2. Exact D4 color-isomorphic duplicates (same shape + color-zone partition up to D4 & palette swap)
##   3. Near-duplicate D4 color-isomorphic patterns (default >= 90% match under best D4 + color bijection)
##   4. Gold Bead engagement check (>= 4 non-beaded crossings & beaded crossing ratio <= 67%)
##
## Run headless:
##   godot --headless --path . --script res://tests/test_pattern_uniqueness.gd
## Optional env overrides:
##   NEAR_SIM_THRESHOLD=0.90  (default 0.90; set 1.0 to check exact D4 duplicates only)
##   MAX_REPORT=30            (max near-duplicate rows printed; summary always prints exact totals)

const D4_NAMES: Array[String] = ["id", "T", "flipU", "flipV", "rot180", "rot90", "rot270", "antiT"]
const COLOR_IDS := {"R": 0, "B": 1, "G": 2, "Y": 3, "K": 4, "T": 5, "W": 6}


func _initialize() -> void:
	call_deferred("_run_audit")


static func _transform_pt(u: int, v: int, tid: int) -> Vector2i:
	match tid:
		0: return Vector2i(u, v)
		1: return Vector2i(v, u)
		2: return Vector2i(-u, v)
		3: return Vector2i(u, -v)
		4: return Vector2i(-u, -v)
		5: return Vector2i(-v, u)
		6: return Vector2i(v, -u)
		_: return Vector2i(-v, -u)


static func _build_form(cells: Dictionary, tid: int) -> Dictionary:
	var min_u := 9999
	var min_v := 9999
	var pts: Array[Vector2i] = []
	var cols: Array[int] = []
	for cell: Vector2i in cells.keys():
		var tp := _transform_pt(cell.x, cell.y, tid)
		if tp.x < min_u:
			min_u = tp.x
		if tp.y < min_v:
			min_v = tp.y
		pts.append(tp)
		cols.append(int(COLOR_IDS.get(String(cells[cell]), 0)))

	var packed: Array[int] = []
	for i in range(pts.size()):
		var nu := pts[i].x - min_u
		var nv := pts[i].y - min_v
		packed.append(((nu * 32 + nv) << 4) | cols[i])
	packed.sort()

	var coords := PackedInt32Array()
	var cids := PackedInt32Array()
	coords.resize(packed.size())
	cids.resize(packed.size())
	var sil_parts := PackedStringArray()
	var iso_parts := PackedStringArray()
	var remap: Array[int] = [-1, -1, -1, -1, -1, -1, -1]
	var next_c := 0
	for i in range(packed.size()):
		var val := packed[i]
		var coord := val >> 4
		var cid := val & 0xF
		coords[i] = coord
		cids[i] = cid
		sil_parts.append(str(coord))
		if remap[cid] == -1:
			remap[cid] = next_c
			next_c += 1
		iso_parts.append("%d:%d" % [coord, remap[cid]])

	return {
		"tid": tid,
		"coords": coords,
		"cids": cids,
		"sil_sig": ",".join(sil_parts),
		"iso_sig": ",".join(iso_parts),
	}


static func _max_color_match(co: PackedInt32Array, used_a: Array[int], used_b: Array[int], idx: int, used_mask: int) -> int:
	if idx >= used_a.size():
		return 0
	var ca := used_a[idx]
	var best := _max_color_match(co, used_a, used_b, idx + 1, used_mask)
	for bi in range(used_b.size()):
		var bit := 1 << bi
		if (used_mask & bit) != 0:
			continue
		var cb := used_b[bi]
		var score := co[ca * 7 + cb] + _max_color_match(co, used_a, used_b, idx + 1, used_mask | bit)
		if score > best:
			best = score
	return best


static func _best_d4_color_sim(entry_a: Dictionary, entry_b: Dictionary, min_sim: float) -> Dictionary:
	var base_a: Dictionary = entry_a["forms"][0]
	var coords_a: PackedInt32Array = base_a["coords"]
	var cids_a: PackedInt32Array = base_a["cids"]
	var used_a: Array[int] = entry_a["used_colors"]
	var used_b: Array[int] = entry_b["used_colors"]
	var na := coords_a.size()
	var nb := int(entry_b["size"])

	var best_sim := 0.0
	var best_diff := 9999
	var best_t := "id"
	var forms_b: Array = entry_b["unique_forms"]

	for fb: Dictionary in forms_b:
		var coords_b: PackedInt32Array = fb["coords"]
		var cids_b: PackedInt32Array = fb["cids"]
		var ia := 0
		var ib := 0
		var inter := 0
		var co := PackedInt32Array()
		co.resize(49)
		while ia < na and ib < nb:
			var ka := coords_a[ia]
			var kb := coords_b[ib]
			if ka == kb:
				inter += 1
				var slot := cids_a[ia] * 7 + cids_b[ib]
				co[slot] = co[slot] + 1
				ia += 1
				ib += 1
			elif ka < kb:
				ia += 1
			else:
				ib += 1
		var union_sz := na + nb - inter
		var sil_sim := float(inter) / float(union_sz)
		if sil_sim < min_sim or sil_sim < best_sim:
			continue
		var matched := _max_color_match(co, used_a, used_b, 0, 0)
		var sim := float(matched) / float(union_sz)
		var diff := union_sz - matched
		if sim > best_sim or (is_equal_approx(sim, best_sim) and diff < best_diff):
			best_sim = sim
			best_diff = diff
			best_t = D4_NAMES[int(fb["tid"])]

	return {"sim": best_sim, "diff": best_diff, "transform": best_t}


static func bead_crossing_stats(lvl: Dictionary) -> Dictionary:
	var beads: Dictionary = lvl.get("beads", {})
	var cells: Dictionary = lvl["cells"]
	var filigree: Dictionary = lvl.get("filigree", {})
	var knots: Dictionary = lvl.get("knots", {})
	var crossings := 0
	var non_beaded := 0
	for cell: Variant in cells.keys():
		if filigree.has(cell) or knots.has(cell):
			continue
		crossings += 1
		if not beads.has(cell):
			non_beaded += 1
	var ratio := float(beads.size()) / float(crossings) if crossings > 0 else 0.0
	return {"beads": beads.size(), "crossings": crossings, "non_beaded": non_beaded, "ratio": ratio}


static func audit_levels(levels: Array[Dictionary], near_threshold: float = 0.90) -> Dictionary:
	var entries: Array[Dictionary] = []
	var by_d4_sil: Dictionary = {}
	var by_d4_iso: Dictionary = {}
	var over_beaded: Array[Dictionary] = []

	for lvl: Dictionary in levels:
		var cells: Dictionary = lvl["cells"]
		var forms: Array[Dictionary] = []
		var unique_forms: Array[Dictionary] = []
		var seen_iso: Dictionary = {}
		var min_sil := ""
		var min_iso := ""
		for tid in range(8):
			var f := _build_form(cells, tid)
			forms.append(f)
			var ss := String(f["sil_sig"])
			var isig := String(f["iso_sig"])
			if min_sil.is_empty() or ss < min_sil:
				min_sil = ss
			if min_iso.is_empty() or isig < min_iso:
				min_iso = isig
			if not seen_iso.has(isig):
				seen_iso[isig] = true
				unique_forms.append(f)
		var col_seen := {}
		var used_colors: Array[int] = []
		for ch: Variant in cells.values():
			var cid := int(COLOR_IDS.get(String(ch), 0))
			if not col_seen.has(cid):
				col_seen[cid] = true
				used_colors.append(cid)
		used_colors.sort()
		entries.append({
			"lvl": lvl,
			"size": cells.size(),
			"forms": forms,
			"unique_forms": unique_forms,
			"used_colors": used_colors,
		})
		if not by_d4_sil.has(min_sil):
			by_d4_sil[min_sil] = []
		(by_d4_sil[min_sil] as Array).append(lvl)
		if not by_d4_iso.has(min_iso):
			by_d4_iso[min_iso] = []
		(by_d4_iso[min_iso] as Array).append(lvl)

		var bstats := bead_crossing_stats(lvl)
		if int(bstats["beads"]) > 0 and (int(bstats["non_beaded"]) < 4 or float(bstats["ratio"]) > 0.67):
			over_beaded.append({"lvl": lvl, "stats": bstats})

	var sil_dups: Array[Array] = []
	for grp: Array in by_d4_sil.values():
		if grp.size() > 1:
			sil_dups.append(grp)
	var iso_dups: Array[Array] = []
	for grp: Array in by_d4_iso.values():
		if grp.size() > 1:
			iso_dups.append(grp)

	var near_pairs: Array[Dictionary] = []
	if near_threshold < 1.0:
		for i in range(entries.size()):
			var ea := entries[i]
			var sa := float(ea["size"])
			for j in range(i + 1, entries.size()):
				var eb := entries[j]
				var sb := float(eb["size"])
				if minf(sa, sb) / maxf(sa, sb) < near_threshold:
					continue
				var res := _best_d4_color_sim(ea, eb, near_threshold)
				if float(res["sim"]) >= near_threshold and int(res["diff"]) > 0:
					near_pairs.append({
						"sim": float(res["sim"]),
						"diff": int(res["diff"]),
						"t": String(res["transform"]),
						"a": ea["lvl"],
						"b": eb["lvl"],
					})
		near_pairs.sort_custom(func(x: Dictionary, y: Dictionary) -> bool:
			if not is_equal_approx(float(x["sim"]), float(y["sim"])):
				return float(x["sim"]) > float(y["sim"])
			return int(x["diff"]) < int(y["diff"])
		)

	return {
		"sil_dups": sil_dups,
		"iso_dups": iso_dups,
		"near_pairs": near_pairs,
		"over_beaded": over_beaded,
	}


static func _fmt_lvl(lvl: Dictionary) -> String:
	return "#%d %s:%02d '%s' [%s]" % [
		int(lvl["id"]), String(lvl["collection"]), int(lvl["num"]), String(lvl["title"]), String(lvl.get("mechanic", "classic"))
	]


func _run_audit() -> void:
	var thresh_env := OS.get_environment("NEAR_SIM_THRESHOLD")
	var near_threshold := float(thresh_env) if not thresh_env.is_empty() else 0.90
	var max_rep_env := OS.get_environment("MAX_REPORT")
	var max_report := int(max_rep_env) if not max_rep_env.is_empty() else 30

	var levels := LevelCatalog.get_all()
	print("=== FOLKSTITCH PATTERN UNIQUENESS & GOLD BEAD AUDIT (%d patterns, near-dup threshold=%.2f) ===" % [levels.size(), near_threshold])
	var res := audit_levels(levels, near_threshold)
	var sil_dups: Array = res["sil_dups"]
	var iso_dups: Array = res["iso_dups"]
	var near_pairs: Array = res["near_pairs"]
	var over_beaded: Array = res["over_beaded"]

	print("\n[1] Exact D4 Silhouette Duplicates:")
	for grp: Array in sil_dups:
		var names: PackedStringArray = []
		for l: Dictionary in grp:
			names.append(_fmt_lvl(l))
		print("  [FAIL] (%dx) %s" % [grp.size(), "  <==>  ".join(names)])
	print("  -> %d D4 silhouette duplicate group(s)" % sil_dups.size())

	print("\n[2] Exact D4 Color-Isomorphic Duplicates:")
	for grp: Array in iso_dups:
		var names: PackedStringArray = []
		for l: Dictionary in grp:
			names.append(_fmt_lvl(l))
		print("  [FAIL] (%dx) %s" % [grp.size(), "  <==>  ".join(names)])
	print("  -> %d D4 color-isomorphic duplicate group(s)" % iso_dups.size())

	print("\n[3] Near-Duplicate D4 Color-Isomorphic Pairs (sim >= %.2f, diff > 0):" % near_threshold)
	for idx in range(mini(max_report, near_pairs.size())):
		var p: Dictionary = near_pairs[idx]
		print("  [FAIL] sim=%.3f diff=%d (%s): %s  <==>  %s" % [
			float(p["sim"]), int(p["diff"]), String(p["t"]), _fmt_lvl(p["a"]), _fmt_lvl(p["b"])
		])
	if near_pairs.size() > max_report:
		print("  ... and %d more (set MAX_REPORT=%d)" % [near_pairs.size() - max_report, near_pairs.size()])
	print("  -> %d near-duplicate pair(s)" % near_pairs.size())

	print("\n[4] Gold Bead Engagement Audit (>= 4 non-beaded crossings & ratio <= 67%):")
	for item: Dictionary in over_beaded:
		var st: Dictionary = item["stats"]
		print("  [FAIL] Over-beaded %s -> %d/%d crossings beaded (%.0f%%, %d non-beaded)" % [
			_fmt_lvl(item["lvl"]), int(st["beads"]), int(st["crossings"]), float(st["ratio"]) * 100.0, int(st["non_beaded"])
		])
	print("  -> %d over-beaded level(s)" % over_beaded.size())

	var failures := sil_dups.size() + iso_dups.size() + near_pairs.size() + over_beaded.size()
	print("\n=== SUMMARY: d4_silhouette_dups=%d | d4_color_iso_dups=%d | near_dups=%d | over_beaded=%d ===" % [
		sil_dups.size(), iso_dups.size(), near_pairs.size(), over_beaded.size()
	])
	quit(0 if failures == 0 else 1)
