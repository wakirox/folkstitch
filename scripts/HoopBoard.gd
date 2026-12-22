class_name HoopBoard
extends Control

## Stylized 3D cozy craft embroidery hoop supporting all Half-Stitch mechanics:
## 1. Classic Diagonal Cross-Lock (same-color '/' and '\' lock into plump 'X's)
## 2. Filigree Thin-Line Auto-Cross (delicate 1-stitch-wide Romanian borders lock cleanly in 1 swipe!)
## 3. 1-Stitch Accent Knots (tap-to-knot isolated star tips & golden center pearls!)
## 4. Gold Beads / Mărgele (gleaming golden beads allow TWO DIFFERENT colors to cross!)
## 5. 2-Way Twin Mirror & 4-Way Roata Soarelui Symmetry (2 or 4 brass needles stitching in unison!)

signal stroke_placed(bobbin_key: String, lock_count: int, total_locked: int, total_cells: int)
signal stroke_unpicked(bobbin_key: String, total_locked: int, total_cells: int)
signal stroke_rejected(reason: String)
signal level_completed(level_id: int, total_cells: int)

const MAX_HINTS := 3

var level: Dictionary = {}
var remaining: Dictionary = {}
var selected_key: String = ""
## Each placed item is a move: { key, color, len, strokes: [{axis, cells}], anim_t }
var placed_moves: Array[Dictionary] = []
var hints_remaining: int = MAX_HINTS
var won: bool = false

var _undo_available: bool = false

var _drag_active: bool = false
var _active_touch_idx: int = -1
var _drag_start_pt: Vector2 = Vector2.ZERO
var _drag_curr_pt: Vector2 = Vector2.ZERO
var _drag_start_cell: Vector2i = Vector2i(-99, -99)
var _drag_moved: bool = false
var _drag_preview: Dictionary = {}

var _particles: Array[Dictionary] = []
var _win_wave_t: float = -1.0
var _time_sec: float = 0.0
var _session_token: int = 0
var _audio: StitchAudio = null
var _haptics_enabled: bool = true

var _occ_cache: Dictionary = {}
var _occ_dirty: bool = true
var _callout_sb: StyleBoxFlat = null
var _oct_unit: PackedVector2Array = PackedVector2Array()

var _hoop_box: Rect2 = Rect2()
var _cloth_box: Rect2 = Rect2()
var _step: float = 28.0
var _mid_x: float = 0.0
var _mid_y: float = 0.0

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_ensure_draw_caches()
	_sync_process()

func _ensure_draw_caches() -> void:
	if _oct_unit.is_empty():
		var pts := PackedVector2Array()
		for i in range(8):
			var a := (TAU * float(i) / 8.0) + PI / 8.0
			pts.append(Vector2(cos(a), sin(a)))
		_oct_unit = pts
	if _callout_sb == null:
		_callout_sb = StyleBoxFlat.new()
		_callout_sb.bg_color = Color("#FFF9EE", 0.96)
		_callout_sb.set_border_width_all(2)
		_callout_sb.set_corner_radius_all(17)
		_callout_sb.shadow_color = Color(0.16, 0.09, 0.03, 0.24)
		_callout_sb.shadow_size = 6
		_callout_sb.shadow_offset = Vector2(0.0, 3.0)

func _invalidate_occ() -> void:
	_occ_dirty = true

func _has_active_animations() -> bool:
	if _drag_active or _win_wave_t >= 0.0 or not _particles.is_empty():
		return true
	if (not won) and _selected_len() == 1 and not level.get("knots", {}).is_empty():
		return true
	for m in placed_moves:
		if float(m["anim_t"]) < 1.8:
			return true
	return false

func _sync_process() -> void:
	set_process(is_visible_in_tree() and _has_active_animations())

func cancel_drag() -> void:
	if not _drag_active and _active_touch_idx == -1:
		return
	_drag_active = false
	_active_touch_idx = -1
	_drag_moved = false
	_drag_preview.clear()
	_sync_process()
	queue_redraw()

func cancel_pending_effects() -> void:
	_session_token += 1
	cancel_drag()

func setup_services(audio: StitchAudio, haptics: bool) -> void:
	_audio = audio
	_haptics_enabled = haptics

func load_level(lvl: Dictionary) -> void:
	_session_token += 1
	level = lvl
	remaining.clear()
	for g: Variant in lvl["bobbin_groups"]:
		remaining[g["key"]] = int(g["total"])
	selected_key = String(lvl["bobbin_groups"][0]["key"]) if not lvl["bobbin_groups"].is_empty() else ""
	placed_moves.clear()
	hints_remaining = MAX_HINTS
	_undo_available = false
	_drag_active = false
	_active_touch_idx = -1
	_drag_preview.clear()
	_particles.clear()
	_win_wave_t = -1.0
	won = false
	_invalidate_occ()
	_update_layout_metrics()
	_sync_process()
	queue_redraw()

func set_selected_bobbin(bkey: String) -> void:
	if int(remaining.get(bkey, 0)) > 0:
		selected_key = bkey
		_sync_process()
		queue_redraw()

func can_undo() -> bool:
	return not placed_moves.is_empty() and _undo_available and not won

## Returns a JSON-safe snapshot of the player's actual stitched colors on every cell:
## "u,v" -> [slash_color, bslash_color], preserving alternative valid colorings & dual-color Gold Beads!
func export_player_stitches() -> Dictionary:
	var occ := _get_occupancy()
	var out: Dictionary = {}
	for cell: Variant in occ.keys():
		var e: Dictionary = occ[cell]
		var sc := String(e["slash"]["color"]) if e["slash"] != null else String(level["cells"].get(cell, "R"))
		var bc := String(e["bslash"]["color"]) if e["bslash"] != null else sc
		out["%d,%d" % [cell.x, cell.y]] = [sc, bc]
	return out

## Serializes active mid-puzzle progress so players can leave and resume seamlessly!
func export_in_progress_state() -> Dictionary:
	if won or placed_moves.is_empty():
		return {}
	var ser_moves: Array = []
	for m in placed_moves:
		var ser_strokes: Array = []
		for st: Variant in m["strokes"]:
			var cs: Array = []
			for c: Variant in st["cells"]:
				cs.append([c.x, c.y])
			ser_strokes.append({"axis": String(st["axis"]), "cells": cs})
		ser_moves.append({
			"key": String(m["key"]),
			"color": String(m["color"]),
			"len": int(m["len"]),
			"strokes": ser_strokes,
		})
	return {
		"moves": ser_moves,
		"hints_remaining": hints_remaining,
		"undo_available": _undo_available,
	}

func _parse_saved_move(sm: Variant, valid_cells: Dictionary) -> Dictionary:
	if not (sm is Dictionary):
		return {}
	var bkey := String(sm.get("key", ""))
	if int(remaining.get(bkey, 0)) <= 0:
		return {}
	var mcol := String(sm.get("color", ""))
	var mlen := int(sm.get("len", 0))
	if mlen <= 0 or LevelCatalog.bobbin_key(mcol, mlen) != bkey:
		return {}
	var raw_strokes: Variant = sm.get("strokes", [])
	if not (raw_strokes is Array) or raw_strokes.is_empty():
		return {}
	var strokes: Array = []
	for sst: Variant in raw_strokes:
		if not (sst is Dictionary):
			return {}
		var ax := String(sst.get("axis", "slash"))
		if ax != "slash" and ax != "bslash" and ax != "knot":
			return {}
		var raw_cs: Variant = sst.get("cells", [])
		if not (raw_cs is Array) or raw_cs.size() != mlen:
			return {}
		var cs: Array[Vector2i] = []
		for pt: Variant in raw_cs:
			if not (pt is Array) or pt.size() < 2:
				return {}
			var cell := Vector2i(int(pt[0]), int(pt[1]))
			if not valid_cells.has(cell):
				return {}
			cs.append(cell)
		strokes.append({"axis": ax, "cells": cs})
	return {"key": bkey, "color": mcol, "len": mlen, "strokes": strokes, "anim_t": 2.0}

func _validate_and_apply_saved_move(parsed: Dictionary, temp_occ: Dictionary) -> bool:
	var mcol := String(parsed["color"])
	for st: Dictionary in parsed["strokes"]:
		var ax := String(st["axis"])
		var other_ax := "bslash" if ax == "slash" else "slash"
		var cs: Array = st["cells"]
		for idx in range(cs.size()):
			var c: Vector2i = cs[idx]
			var cell_col := LevelCatalog.color_at(mcol, idx)
			var entry: Dictionary = temp_occ[c]
			if ax == "knot":
				if not _is_knot_cell(c) or entry["slash"] != null or entry["bslash"] != null:
					return false
				entry["slash"] = {"color": cell_col}
				entry["bslash"] = {"color": cell_col}
				continue
			var auto_ax := _filigree_auto_axis(c)
			var req_chalk := _chalk_color(c)
			if auto_ax == ax or (idx > 0 and idx < cs.size() - 1 and _is_pin(c)):
				return false
			if (not req_chalk.is_empty() and cell_col != req_chalk) or entry[ax] != null:
				return false
			if auto_ax == other_ax:
				entry[ax] = {"color": cell_col}
				entry[other_ax] = {"color": cell_col}
				continue
			if entry[other_ax] != null:
				var same_col: bool = String(entry[other_ax]["color"]) == cell_col
				if (_is_contrast_bead(c) and same_col) or (not _is_contrast_bead(c) and not same_col and not _is_bead(c)):
					return false
			entry[ax] = {"color": cell_col}
	return true

## Restores saved mid-puzzle moves cleanly; returns true if at least one move was restored.
func restore_in_progress_state(state: Dictionary) -> bool:
	if state.is_empty() or level.is_empty():
		return false
	var ser_moves: Variant = state.get("moves", [])
	if not (ser_moves is Array) or ser_moves.is_empty():
		return false
	var valid_cells: Dictionary = level["cells"]
	placed_moves.clear()
	remaining.clear()
	for g: Dictionary in level["bobbin_groups"]:
		remaining[g["key"]] = int(g["total"])
	var temp_occ: Dictionary = {}
	for cell: Vector2i in valid_cells.keys():
		temp_occ[cell] = {"slash": null, "bslash": null}
	for clue: Dictionary in level["clue_strokes"]:
		_apply_stroke_to_occ(temp_occ, String(clue["axis"]), clue["cells"], {"color": clue["color"], "clue": true})
	for sm: Variant in ser_moves:
		var parsed := _parse_saved_move(sm, valid_cells)
		if parsed.is_empty() or not _validate_and_apply_saved_move(parsed, temp_occ):
			load_level(level)
			return false
		placed_moves.append(parsed)
		var bkey: String = parsed["key"]
		remaining[bkey] = int(remaining[bkey]) - 1
	if placed_moves.is_empty():
		return false
	hints_remaining = clampi(int(state.get("hints_remaining", MAX_HINTS)), 0, MAX_HINTS)
	_undo_available = bool(state.get("undo_available", false))
	selected_key = ""
	for g: Dictionary in level["bobbin_groups"]:
		if int(remaining.get(g["key"], 0)) > 0:
			selected_key = String(g["key"])
			break
	_invalidate_occ()
	if count_locked_x() >= valid_cells.size():
		load_level(level)
		return false
	won = false
	_sync_process()
	queue_redraw()
	return true

func undo_last() -> String:
	if not can_undo():
		return ""
	_session_token += 1
	var removed: Dictionary = placed_moves.pop_back()
	_undo_available = false
	var bkey: String = removed["key"]
	remaining[bkey] = int(remaining.get(bkey, 0)) + 1
	selected_key = bkey
	_invalidate_occ()
	if _audio:
		_audio.play_unpick()
	stroke_unpicked.emit(bkey, count_locked_x(), level["cells"].size())
	_sync_process()
	queue_redraw()
	return bkey

func _color_name(color_code: String) -> String:
	if not LevelCatalog.is_variegated(color_code):
		var key := "COLOR_%s" % color_code
		var translated := tr(key)
		if translated != key:
			return translated
		return String(CraftStyle.THREAD_PALETTE.get(color_code, CraftStyle.THREAD_PALETTE["R"])["name"])
	var parts: PackedStringArray = []
	var prev := ""
	for i in range(color_code.length()):
		var ch := color_code.substr(i, 1)
		if ch != prev:
			prev = ch
			parts.append(_color_name(ch))
	return "/".join(parts)

func apply_hint(ignore_limit: bool = false) -> Dictionary:
	if won or level.is_empty():
		return {"ok": false, "message": ""}
	if not ignore_limit and hints_remaining <= 0:
		if _audio:
			_audio.play_reject()
		return {"ok": false, "message": tr("UI_HINT_NONE") % MAX_HINTS}
	for sol: Variant in level["solution_strokes"]:
		var sol_col := String(sol["color"])
		var sol_len := int(sol["len"])
		var canon_col := LevelCatalog.canon_bobbin_color(sol_col)
		var bkey := "%s:%d" % [canon_col, sol_len]
		if int(remaining.get(bkey, 0)) <= 0:
			continue
		var ax := String(sol["axis"])
		var ev: Dictionary
		if ax == "knot" or sol_len == 1:
			ev = _evaluate_knot_move(sol["cells"][0], canon_col)
		else:
			var scells: Array = sol["cells"]
			var use_rev := (sol_col != canon_col)
			var start_c: Vector2i = scells[scells.size() - 1] if use_rev else scells[0]
			var next_c: Vector2i = scells[scells.size() - 2] if use_rev else scells[1]
			var du := clampi(next_c.x - start_c.x, -1, 1)
			var dv := clampi(next_c.y - start_c.y, -1, 1)
			ev = _evaluate_move(start_c, du, dv, sol_len, canon_col)
		if ev["valid"]:
			selected_key = bkey
			if not ignore_limit:
				hints_remaining -= 1
			_commit_move(bkey, ev, true)
			return {"ok": true, "message": tr("UI_HINT_PLACED") % [_color_name(canon_col), sol_len, hints_remaining]}
	if _audio:
		_audio.play_reject()
	return {"ok": false, "message": tr("UI_HINT_BLOCKED")}

func set_demo_drag(start_cell: Vector2i, du: int, dv: int, bkey: String) -> void:
	if level.is_empty():
		return
	var parts := bkey.split(":")
	selected_key = bkey
	_drag_active = true
	_drag_moved = true
	_drag_start_cell = start_cell
	_drag_start_pt = _cell_to_screen(start_cell)
	if int(parts[1]) == 1:
		_drag_preview = _evaluate_knot_move(start_cell, parts[0])
		_drag_curr_pt = _drag_start_pt
	else:
		_drag_preview = _evaluate_move(start_cell, du, dv, int(parts[1]), parts[0])
		var cells: Array = _drag_preview["strokes"][0]["cells"]
		_drag_curr_pt = _cell_to_screen(cells[cells.size() - 1])
	_sync_process()
	queue_redraw()

func clear_demo_drag() -> void:
	_drag_active = false
	_active_touch_idx = -1
	_drag_preview.clear()
	_sync_process()
	queue_redraw()

func _process(delta: float) -> void:
	if not is_visible_in_tree():
		set_process(false)
		return
	_time_sec += delta
	var knot_pulsing: bool = (not won) and _selected_len() == 1 and not level.get("knots", {}).is_empty()
	var needs_redraw := _drag_active or _win_wave_t >= 0.0 or knot_pulsing

	for m in placed_moves:
		if float(m["anim_t"]) < 1.8:
			m["anim_t"] = float(m["anim_t"]) + delta
			needs_redraw = true

	if _win_wave_t >= 0.0:
		_win_wave_t += delta * 1.4
		if _win_wave_t > 2.2:
			_win_wave_t = -1.0

	for i in range(_particles.size() - 1, -1, -1):
		var pt: Dictionary = _particles[i]
		pt["pos"] = Vector2(pt["pos"]) + Vector2(pt["vel"]) * delta * 60.0
		pt["life"] = float(pt["life"]) - delta * 2.1
		if float(pt["life"]) <= 0.0:
			_particles.remove_at(i)
		needs_redraw = true

	if needs_redraw:
		queue_redraw()
	else:
		set_process(false)

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_update_layout_metrics()
		queue_redraw()
	elif what == NOTIFICATION_VISIBILITY_CHANGED:
		if not is_visible_in_tree():
			cancel_pending_effects()
		_sync_process()

func _update_layout_metrics() -> void:
	var avail := size
	# Maximize playable Aida cloth on portrait phones (slim wood rim sits ~10px inside screen edges)
	var max_w := avail.x + 18.0 if avail.x < avail.y else avail.x * 1.03
	var side := minf(max_w, avail.y * 1.02)
	side = maxf(200.0, side)
	_hoop_box = Rect2((avail.x - side) * 0.5, (avail.y - side) * 0.5, side, side)

	var n := FlossAtlas.HOOP_CLOTH_RECT_NORM
	_cloth_box = Rect2(
		_hoop_box.position.x + n.position.x * side,
		_hoop_box.position.y + n.position.y * side,
		n.size.x * side,
		n.size.y * side
	)

	if not level.is_empty():
		var cells: Dictionary = level["cells"]
		var min_x := INF
		var max_x := -INF
		var min_y := INF
		var max_y := -INF
		for cell: Variant in cells.keys():
			var dx := float(cell.y - cell.x)
			var dy := float(cell.x + cell.y)
			min_x = minf(min_x, dx)
			max_x = maxf(max_x, dx)
			min_y = minf(min_y, dy)
			max_y = maxf(max_y, dy)
		for cw: Variant in level.get("cutwork", {}).keys():
			var dx := float(cw.y - cw.x)
			var dy := float(cw.x + cw.y)
			min_x = minf(min_x, dx)
			max_x = maxf(max_x, dx)
			min_y = minf(min_y, dy)
			max_y = maxf(max_y, dy)
		var span_x := maxf(max_x - min_x + 1.8, 4.2)
		var span_y := maxf(max_y - min_y + 1.8, 4.2)
		_step = minf((_cloth_box.size.x * 0.91) / span_x, (_cloth_box.size.y * 0.91) / span_y)
		_mid_x = (min_x + max_x) * 0.5
		_mid_y = (min_y + max_y) * 0.5

func _cell_to_screen(cell: Vector2i) -> Vector2:
	var c := _cloth_box.get_center()
	return Vector2(
		c.x + (float(cell.y - cell.x) - _mid_x) * _step,
		c.y + (float(cell.x + cell.y) - _mid_y) * _step
	)

func _screen_to_nearest_cell(pt: Vector2) -> Vector2i:
	var best := Vector2i(-99, -99)
	var best_d := INF
	for cell: Variant in level["cells"].keys():
		var d := pt.distance_to(_cell_to_screen(cell))
		if d < best_d:
			best_d = d
			best = cell
	if best_d <= maxf(_step * 1.38, 34.0):
		return best
	return Vector2i(-99, -99)

## Big-thumb forgiving snap: if the exact nearest cell produces an invalid move along (du, dv),
## check nearby start cells within a comfortable thumb radius and snap to the closest valid rail!
func _evaluate_with_thumb_snap(touch_pt: Vector2, primary_cell: Vector2i, du: int, dv: int, length: int, color: String) -> Dictionary:
	var exact := _evaluate_move(primary_cell, du, dv, length, color)
	if bool(exact["valid"]):
		return exact
	var snap_r := maxf(_step * 1.65, 38.0)
	var candidates: Array[Dictionary] = []
	for cell: Variant in level["cells"].keys():
		if cell == primary_cell:
			continue
		var d := touch_pt.distance_to(_cell_to_screen(cell))
		if d <= snap_r:
			candidates.append({"cell": cell, "dist": d})
	candidates.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return float(a["dist"]) < float(b["dist"])
	)
	for cand in candidates:
		var ev := _evaluate_move(cand["cell"], du, dv, length, color)
		if bool(ev["valid"]):
			return ev
	return exact

## Big-thumb forgiving knot target finder: snaps to nearest valid empty knot within thumb radius.
func _evaluate_knot_with_thumb_snap(touch_pt: Vector2, primary_cell: Vector2i, color: String) -> Dictionary:
	var exact := _evaluate_knot_move(primary_cell, color)
	if bool(exact["valid"]):
		return exact
	var snap_r := maxf(_step * 1.45, 36.0)
	var best_ev := exact
	var best_d := INF
	for kcell: Variant in level.get("knots", {}).keys():
		var d := touch_pt.distance_to(_cell_to_screen(kcell))
		if d <= snap_r and d < best_d:
			var ev := _evaluate_knot_move(kcell, color)
			if bool(ev["valid"]):
				best_d = d
				best_ev = ev
	return best_ev

func _is_bead(cell: Vector2i) -> bool:
	return level.get("beads", {}).has(cell)

func _filigree_auto_axis(cell: Vector2i) -> String:
	return String(level.get("filigree", {}).get(cell, ""))

func _is_knot_cell(cell: Vector2i) -> bool:
	return level.get("knots", {}).has(cell)

func _is_cutwork(cell: Vector2i) -> bool:
	return level.get("cutwork", {}).has(cell)

func _is_pin(cell: Vector2i) -> bool:
	return level.get("pins", {}).has(cell)

func _is_contrast_bead(cell: Vector2i) -> bool:
	return level.get("contrast_beads", {}).has(cell)

func _chalk_color(cell: Vector2i) -> String:
	return String(level.get("chalk", {}).get(cell, ""))

func _symmetry_mode() -> String:
	return String(level.get("symmetry", "mirror" if bool(level.get("mirror", false)) else "none"))

func _selected_len() -> int:
	if selected_key.is_empty():
		return 0
	var parts := selected_key.split(":")
	return int(parts[1]) if parts.size() >= 2 else 0

func _stroke_canon_key(axis: String, cells: Array[Vector2i]) -> String:
	var sorted := cells.duplicate()
	sorted.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return a.x < b.x if a.x != b.x else a.y < b.y
	)
	var parts: PackedStringArray = [axis]
	for c: Variant in sorted:
		parts.append("%d,%d" % [c.x, c.y])
	return "|".join(parts)

func _expand_symmetric_strokes(primary_axis: String, primary_cells: Array[Vector2i]) -> Array[Dictionary]:
	var sym := _symmetry_mode()
	var out: Array[Dictionary] = []
	var seen: Dictionary = {}

	var add_unique := func(ax: String, cs: Array[Vector2i]) -> void:
		var k := _stroke_canon_key(ax, cs)
		if not seen.has(k):
			seen[k] = true
			out.append({"axis": ax, "cells": cs})

	add_unique.call(primary_axis, primary_cells)

	if sym == "mirror" or sym == "quad":
		var flip_ax := primary_axis
		if primary_axis == "slash":
			flip_ax = "bslash"
		elif primary_axis == "bslash":
			flip_ax = "slash"
		var v_cells: Array[Vector2i] = []
		for c in primary_cells:
			v_cells.append(Vector2i(c.y, c.x))
		add_unique.call(flip_ax, v_cells)

	if sym == "quad":
		var n_dim := int(level["U"])
		var flip_ax := primary_axis
		if primary_axis == "slash":
			flip_ax = "bslash"
		elif primary_axis == "bslash":
			flip_ax = "slash"
		# Horizontal seam reflection: (u, v) -> (n_dim-1-v, n_dim-1-u), flips slash <-> bslash
		var h_cells: Array[Vector2i] = []
		for c in primary_cells:
			h_cells.append(Vector2i(n_dim - 1 - c.y, n_dim - 1 - c.x))
		add_unique.call(flip_ax, h_cells)
		# 180-degree rotation: (u, v) -> (n_dim-1-u, n_dim-1-v), preserves axis
		var r_cells: Array[Vector2i] = []
		for c in primary_cells:
			r_cells.append(Vector2i(n_dim - 1 - c.x, n_dim - 1 - c.y))
		add_unique.call(primary_axis, r_cells)

	return out

func _apply_stroke_to_occ(occ: Dictionary, axis: String, cells: Array, meta: Dictionary) -> void:
	var color_spec := String(meta["color"])
	if axis == "knot":
		for i in range(cells.size()):
			var c: Vector2i = cells[i]
			var cell_meta := {"color": LevelCatalog.color_at(color_spec, i)}
			occ[c]["slash"] = cell_meta
			occ[c]["bslash"] = cell_meta
		return
	var other_axis := "bslash" if axis == "slash" else "slash"
	for i in range(cells.size()):
		var c: Vector2i = cells[i]
		var cell_meta := {"color": LevelCatalog.color_at(color_spec, i)}
		occ[c][axis] = cell_meta
		if _filigree_auto_axis(c) == other_axis and occ[c][other_axis] == null:
			occ[c][other_axis] = cell_meta

func _get_occupancy() -> Dictionary:
	if not _occ_dirty:
		return _occ_cache
	_occ_cache.clear()
	for cell: Vector2i in level["cells"].keys():
		_occ_cache[cell] = {"slash": null, "bslash": null}
	for clue: Dictionary in level["clue_strokes"]:
		_apply_stroke_to_occ(_occ_cache, String(clue["axis"]), clue["cells"], {"color": clue["color"], "clue": true})
	for m in placed_moves:
		for st: Dictionary in m["strokes"]:
			_apply_stroke_to_occ(_occ_cache, String(st["axis"]), st["cells"], {"color": m["color"], "move": m})
	_occ_dirty = false
	return _occ_cache

func count_locked_x() -> int:
	if level.is_empty():
		return 0
	var occ := _get_occupancy()
	var locked := 0
	for cell: Variant in occ.keys():
		var entry: Dictionary = occ[cell]
		if entry["slash"] != null and entry["bslash"] != null:
			var same_col: bool = entry["slash"]["color"] == entry["bslash"]["color"]
			if _is_contrast_bead(cell):
				if not same_col:
					locked += 1
			elif same_col or _is_bead(cell):
				locked += 1
	return locked

func _evaluate_knot_move(cell: Vector2i, color: String) -> Dictionary:
	var candidate_strokes := _expand_symmetric_strokes("knot", [cell])
	var occ := _get_occupancy()
	var valid := true
	var reason := ""
	var bad_cell := Vector2i(-99, -99)
	var lock_count := 0

	var temp_occ: Dictionary = {}
	for k: Variant in occ.keys():
		temp_occ[k] = {"slash": occ[k]["slash"], "bslash": occ[k]["bslash"]}

	for st in candidate_strokes:
		for c: Variant in st["cells"]:
			if not level["cells"].has(c):
				if valid:
					valid = false
					reason = tr("UI_ERR_OUTSIDE")
					bad_cell = c
				continue
			if not _is_knot_cell(c):
				if valid:
					valid = false
					reason = tr("UI_ERR_KNOT_ONLY")
					bad_cell = c
				continue
			var entry: Dictionary = temp_occ[c]
			if entry["slash"] != null or entry["bslash"] != null:
				if valid:
					valid = false
					reason = tr("UI_ERR_ALREADY")
					bad_cell = c
				continue
			entry["slash"] = {"color": color}
			entry["bslash"] = {"color": color}
			lock_count += 1

	return {
		"valid": valid,
		"reason": reason,
		"color": color,
		"len": 1,
		"strokes": candidate_strokes,
		"lock_count": lock_count,
		"bad_cell": bad_cell,
	}

## Evaluates a player swipe (and all automatic 2-way or 4-way mirror twins).
func _evaluate_move(start_cell: Vector2i, du: int, dv: int, length: int, color: String) -> Dictionary:
	if length == 1:
		return _evaluate_knot_move(start_cell, color)

	var primary_axis := "slash" if du != 0 else "bslash"
	var primary_cells: Array[Vector2i] = []
	var cur := start_cell
	var max_walk := int(level.get("U", 12)) + int(level.get("V", 12)) + length + 4
	var walked := 0
	while primary_cells.size() < length and walked < max_walk:
		if walked > 0 and _is_cutwork(cur):
			cur = Vector2i(cur.x + du, cur.y + dv)
			walked += 1
			continue
		primary_cells.append(cur)
		cur = Vector2i(cur.x + du, cur.y + dv)
		walked += 1
	while primary_cells.size() < length:
		primary_cells.append(cur)
		cur = Vector2i(cur.x + du, cur.y + dv)

	var candidate_strokes := _expand_symmetric_strokes(primary_axis, primary_cells)
	var occ := _get_occupancy()
	var valid := true
	var reason := ""
	var bad_cell := Vector2i(-99, -99)
	var lock_count := 0

	# Simulate sequentially so a mirror stroke crossing its own twin counts as a valid lock!
	var temp_occ: Dictionary = {}
	for k: Variant in occ.keys():
		temp_occ[k] = {"slash": occ[k]["slash"], "bslash": occ[k]["bslash"]}

	for st in candidate_strokes:
		var axis: String = st["axis"]
		var other_axis := "bslash" if axis == "slash" else "slash"
		var st_cells: Array = st["cells"]
		for idx in range(st_cells.size()):
			var c: Vector2i = st_cells[idx]
			var cell_col := LevelCatalog.color_at(color, idx)
			if not level["cells"].has(c):
				if valid:
					valid = false
					reason = tr("UI_ERR_OUTSIDE")
					bad_cell = c
				continue
			var auto_ax := _filigree_auto_axis(c)
			if auto_ax == axis:
				if valid:
					valid = false
					reason = tr("UI_ERR_FILIGREE_DIR")
					bad_cell = c
				continue
			if idx > 0 and idx < st_cells.size() - 1 and _is_pin(c):
				if valid:
					valid = false
					reason = tr("UI_ERR_PIN_BLOCK")
					bad_cell = c
				continue
			var req_chalk := _chalk_color(c)
			if not req_chalk.is_empty() and cell_col != req_chalk:
				if valid:
					valid = false
					reason = tr("UI_ERR_CHALK_COLOR")
					bad_cell = c
				continue
			var entry: Dictionary = temp_occ[c]
			if entry[axis] != null:
				if valid:
					valid = false
					reason = tr("UI_ERR_ALREADY_DIAG")
					bad_cell = c
				continue
			if auto_ax == other_axis:
				# Thin 1-stitch-wide filigree line auto-crosses cleanly into a plump X!
				entry[axis] = {"color": cell_col}
				entry[other_axis] = {"color": cell_col}
				lock_count += 1
				continue
			if entry[other_axis] != null:
				var same_col: bool = String(entry[other_axis]["color"]) == cell_col
				if _is_contrast_bead(c):
					if same_col:
						if valid:
							valid = false
							reason = tr("UI_ERR_CONTRAST_SAME")
							bad_cell = c
					else:
						lock_count += 1
				elif not same_col and not _is_bead(c):
					if valid:
						valid = false
						reason = tr("UI_ERR_COLOR_CLASH")
						bad_cell = c
				else:
					lock_count += 1
			entry[axis] = {"color": cell_col}

	return {
		"valid": valid,
		"reason": reason,
		"color": color,
		"len": length,
		"strokes": candidate_strokes,
		"lock_count": lock_count,
		"bad_cell": bad_cell,
	}

func _begin_drag(pt: Vector2) -> bool:
	var cell := _screen_to_nearest_cell(pt)
	if cell.x == -99:
		return false
	_drag_active = true
	_drag_start_pt = pt
	_drag_curr_pt = pt
	_drag_start_cell = cell
	_drag_moved = false
	_drag_preview.clear()
	# Live preview immediately when a 1-stitch knot bobbin is active and near a knot eyelet
	if _selected_len() == 1 and int(remaining.get(selected_key, 0)) > 0:
		var parts := selected_key.split(":")
		var ev := _evaluate_knot_with_thumb_snap(pt, cell, parts[0])
		if bool(ev["valid"]):
			_drag_preview = ev
			queue_redraw()
	_sync_process()
	return true

func _gui_input(event: InputEvent) -> void:
	if won or level.is_empty():
		return

	# Native multi-touch tracking on mobile: ignore emulated touch-from-mouse & secondary fingers/palms!
	if event is InputEventScreenTouch:
		var te := event as InputEventScreenTouch
		if te.device == InputEvent.DEVICE_ID_EMULATION:
			return
		if te.pressed:
			if _active_touch_idx == -1 and not _drag_active:
				if _begin_drag(te.position):
					_active_touch_idx = te.index
					accept_event()
		else:
			if te.index == _active_touch_idx:
				_active_touch_idx = -1
				if _drag_active:
					_finish_drag()
				accept_event()
		return
	if event is InputEventScreenDrag:
		var de := event as InputEventScreenDrag
		if de.device == InputEvent.DEVICE_ID_EMULATION:
			return
		if _drag_active and de.index == _active_touch_idx:
			_update_drag(de.position)
			accept_event()
		return

	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.device == InputEvent.DEVICE_ID_EMULATION or _active_touch_idx != -1:
			return
		if event.pressed:
			if _begin_drag(event.position):
				accept_event()
		else:
			if _drag_active:
				_finish_drag()
				accept_event()
	elif event is InputEventMouseMotion and _drag_active and _active_touch_idx == -1:
		if event.device == InputEvent.DEVICE_ID_EMULATION:
			return
		_update_drag(event.position)
		accept_event()

func _update_drag(pt: Vector2) -> void:
	_drag_curr_pt = pt
	if selected_key.is_empty() or int(remaining.get(selected_key, 0)) <= 0:
		_drag_preview.clear()
		queue_redraw()
		return

	var parts := selected_key.split(":")
	var blen := int(parts[1])
	if blen == 1:
		var hover := _screen_to_nearest_cell(pt)
		if hover.x != -99:
			_drag_start_cell = hover
			_drag_moved = true
			_drag_preview = _evaluate_knot_with_thumb_snap(pt, hover, parts[0])
		else:
			_drag_preview.clear()
		queue_redraw()
		return

	var delta := pt - _drag_start_pt
	if delta.length() < 11.0:
		_drag_preview.clear()
		queue_redraw()
		return
	_drag_moved = true

	var du := 0
	var dv := 0
	if delta.x >= 0.0 and delta.y >= 0.0:
		dv = 1
	elif delta.x < 0.0 and delta.y < 0.0:
		dv = -1
	elif delta.x < 0.0 and delta.y >= 0.0:
		du = 1
	else:
		du = -1

	_drag_preview = _evaluate_with_thumb_snap(_drag_start_pt, _drag_start_cell, du, dv, blen, parts[0])
	queue_redraw()

func _finish_drag() -> void:
	var was_moved := _drag_moved
	var start_cell := _drag_start_cell
	var start_pt := _drag_start_pt
	var preview := _drag_preview.duplicate(true)
	_drag_active = false
	_drag_preview.clear()

	if not was_moved:
		# If a 1-stitch knot bobbin is selected and tapping near an empty knot eyelet, place it!
		if _selected_len() == 1 and int(remaining.get(selected_key, 0)) > 0:
			var parts := selected_key.split(":")
			var kev := _evaluate_knot_with_thumb_snap(start_pt, start_cell, parts[0])
			if bool(kev["valid"]):
				_commit_move(selected_key, kev)
				return
		# Otherwise, tapping the MOST RECENT placed thread uses your 1 sequential undo!
		var hit_idx := -1
		for i in range(placed_moves.size() - 1, -1, -1):
			for st: Variant in placed_moves[i]["strokes"]:
				if st["cells"].has(start_cell):
					hit_idx = i
					break
			if hit_idx >= 0:
				break
		if hit_idx >= 0:
			if hit_idx == placed_moves.size() - 1 and can_undo():
				undo_last()
			else:
				if _audio:
					_audio.play_reject()
				stroke_rejected.emit(tr("UI_ERR_UNDO_LIMIT"))
		_sync_process()
		queue_redraw()
		return

	if preview.is_empty():
		_sync_process()
		queue_redraw()
		return

	if not bool(preview["valid"]):
		if _audio:
			_audio.play_reject()
		if _haptics_enabled:
			Input.vibrate_handheld(22)
		stroke_rejected.emit(String(preview["reason"]))
		_sync_process()
		queue_redraw()
		return

	_commit_move(selected_key, preview)

func _commit_move(bkey: String, ev: Dictionary, is_hint: bool = false) -> void:
	var left := int(remaining.get(bkey, 0))
	if left <= 0:
		return
	var move := {
		"key": bkey,
		"color": ev["color"],
		"len": ev["len"],
		"strokes": ev["strokes"],
		"anim_t": 0.0,
	}
	placed_moves.append(move)
	_undo_available = not is_hint
	remaining[bkey] = left - 1
	_invalidate_occ()

	if int(remaining[bkey]) <= 0:
		selected_key = ""
		for g: Variant in level["bobbin_groups"]:
			if int(remaining.get(g["key"], 0)) > 0:
				selected_key = g["key"]
				break

	var occ := _get_occupancy()
	var lock_chain := 0
	var tok := _session_token
	var primary_cells: Array = move["strokes"][0]["cells"]
	for i in range(primary_cells.size()):
		var locked_step_cells: Array[Vector2i] = []
		for st: Variant in move["strokes"]:
			if i < st["cells"].size():
				var sc: Vector2i = st["cells"][i]
				var e: Dictionary = occ[sc]
				if e["slash"] != null and e["bslash"] != null:
					locked_step_cells.append(sc)
		var any_lock := not locked_step_cells.is_empty()
		var delay := float(i) * 0.038
		var chain_idx := lock_chain
		if any_lock:
			lock_chain += 1
		get_tree().create_timer(delay).timeout.connect(func() -> void:
			if not is_inside_tree() or not is_visible_in_tree() or _session_token != tok:
				return
			if any_lock:
				if _audio:
					_audio.play_cross_pop(chain_idx)
				if _haptics_enabled:
					Input.vibrate_handheld(12)
				for sc in locked_step_cells:
					_spawn_sparkles(sc)
			elif _audio:
				_audio.play_zip(i)
		)

	var locked_total := count_locked_x()
	var total_cells: int = level["cells"].size()
	if locked_total == total_cells:
		won = true
		_win_wave_t = 0.0
	stroke_placed.emit(bkey, int(ev["lock_count"]), locked_total, total_cells)

	if won:
		var lvl_id := int(level["id"])
		get_tree().create_timer(0.55).timeout.connect(func() -> void:
			if not is_inside_tree() or not is_visible_in_tree() or _session_token != tok:
				return
			if _audio:
				_audio.play_win()
			if _haptics_enabled:
				Input.vibrate_handheld(35)
			level_completed.emit(lvl_id, total_cells)
		)

	_sync_process()
	queue_redraw()

func _spawn_sparkles(cell: Vector2i) -> void:
	var p := _cell_to_screen(cell)
	for i in range(7):
		var ang := (TAU * float(i) / 7.0) + randf_range(-0.25, 0.25)
		var spd := randf_range(0.7, 1.9)
		_particles.append({
			"pos": p,
			"vel": Vector2(cos(ang), sin(ang)) * spd,
			"life": 1.0,
			"size": randf_range(2.2, 4.0),
		})
	_sync_process()

func _draw() -> void:
	if _hoop_box.size.x <= 0.0 or level.is_empty():
		return

	# 0. Soft dynamic tabletop shadow + clean native-transparent beechwood embroidery hoop
	var hoop_sil := FlossAtlas.get_hoop_silhouette()
	draw_texture_rect(hoop_sil, Rect2(_hoop_box.position + Vector2(2.0, 8.0), _hoop_box.size).grow(3.0), false, Color(0.18, 0.10, 0.04, 0.09))
	draw_texture_rect(hoop_sil, Rect2(_hoop_box.position + Vector2(1.0, 4.0), _hoop_box.size), false, Color(0.16, 0.09, 0.03, 0.16))
	draw_texture_rect(FlossAtlas.get_hoop_texture(), _hoop_box, false)

	# 0b. Dashed golden symmetry axes for Twin Mirror (2x) and Roata Soarelui (4x)
	var sym := _symmetry_mode()
	var center_pt := _cloth_box.get_center()
	var mirror_col := Color("#B85E04", 0.94)
	if sym == "mirror" or sym == "quad":
		var top_y := _cloth_box.position.y + 14.0
		var bot_y := _cloth_box.end.y - 14.0
		draw_dashed_line(Vector2(center_pt.x, top_y), Vector2(center_pt.x, bot_y), mirror_col, 2.6, 6.5)
		var crest := Vector2(center_pt.x, top_y + 4.0)
		draw_circle(crest, 6.2, CraftStyle.COL_GOLD_LIGHT)
		draw_arc(crest, 6.2, 0.0, TAU, 18, CraftStyle.COL_WALNUT_DARK, 1.5)
	if sym == "quad":
		var left_x := _cloth_box.position.x + 14.0
		var right_x := _cloth_box.end.x - 14.0
		draw_dashed_line(Vector2(left_x, center_pt.y), Vector2(right_x, center_pt.y), mirror_col, 2.6, 6.5)
		var crest_l := Vector2(left_x + 4.0, center_pt.y)
		draw_circle(crest_l, 5.8, CraftStyle.COL_GOLD_LIGHT)
		draw_arc(crest_l, 5.8, 0.0, TAU, 18, CraftStyle.COL_WALNUT_DARK, 1.5)

	var leg_len := _step * 1.44
	var leg_w := maxf(6.0, _step * 0.58)
	var occ := _get_occupancy()

	# 1. Crisp stamped indigo-ink transfer pattern traces + filigree rails + center count dots + Gold Beads
	var trace_w := maxf(2.4, _step * 0.088)
	var fil_w := maxf(2.7, _step * 0.102)
	var tick_w := maxf(2.0, _step * 0.072)
	var dot_r := maxf(2.0, _step * 0.076)
	var guide_col := Color("#3A4D66", 0.56)
	var fil_guide_col := Color("#2F415B", 0.64)
	var fil_tick_col := Color("#9E620C", 0.76)
	var dot_col := Color("#2F415B", 0.62)

	for cell: Variant in level["cells"].keys():
		var entry: Dictionary = occ[cell]
		var locked: bool = entry["slash"] != null and entry["bslash"] != null
		var p := _cell_to_screen(cell)
		if not locked:
			var g := _step * 0.44
			var auto_ax := _filigree_auto_axis(cell)
			if auto_ax == "bslash":
				# Thin filigree cell swiped along '/' -> bold crisp '/' rail + burnished gold '\' tick
				draw_line(p + Vector2(g, -g), p + Vector2(-g, g), fil_guide_col, fil_w, true)
				draw_line(p + Vector2(-g * 0.48, -g * 0.48), p + Vector2(g * 0.48, g * 0.48), fil_tick_col, tick_w, true)
			elif auto_ax == "slash":
				# Thin filigree cell swiped along '\' -> bold crisp '\' rail + burnished gold '/' tick
				draw_line(p + Vector2(-g, -g), p + Vector2(g, g), fil_guide_col, fil_w, true)
				draw_line(p + Vector2(g * 0.48, -g * 0.48), p + Vector2(-g * 0.48, g * 0.48), fil_tick_col, tick_w, true)
			else:
				draw_line(p + Vector2(-g, -g), p + Vector2(g, g), guide_col, trace_w, true)
				draw_line(p + Vector2(g, -g), p + Vector2(-g, g), guide_col, trace_w, true)
			# Crisp stitch-center anchor dot makes counting diagonal lengths effortless on phones
			draw_circle(p, dot_r, dot_col)
			if _is_knot_cell(cell):
				# Distinct hollow stitched eyelet ring (NEVER looks like a Gold Bead!)
				var kr := maxf(5.0, _step * 0.25)
				if _selected_len() == 1 and not won:
					var pulse := 0.5 + 0.5 * sin(_time_sec * 5.2)
					var pr := kr + 3.0 + pulse * maxf(4.5, _step * 0.20)
					draw_arc(p, pr, 0.0, TAU, 20, Color(CraftStyle.COL_CRIMSON, 0.28 + 0.50 * (1.0 - pulse)), 2.4)
				draw_circle(p, kr, Color("#FCF6E8", 0.92))
				draw_arc(p, kr, 0.0, TAU, 18, Color("#23344D", 0.90), 2.2, true)
				draw_circle(p, maxf(2.0, kr * 0.34), Color("#23344D", 0.90))
		# NOTE: Gold Beads are always rendered in Step 3b ON TOP of both half-stitches and locked X's
		# so they NEVER vanish under a single thread or appear to jump/reappear!

	# 1b. Openwork Cutwork Eyelets (Ajur / drawn-thread holes showing warm wood underneath)
	for cw: Variant in level.get("cutwork", {}).keys():
		_draw_cutwork_eyelet(_cell_to_screen(cw))

	# 1c. Tailor's Chalk Dye Dots (Tipar) on neutral/half-stitched cells (covered cleanly once locked)
	for ch_cell: Variant in level.get("chalk", {}).keys():
		var ch_entry: Dictionary = occ[ch_cell]
		if ch_entry["slash"] == null or ch_entry["bslash"] == null:
			HoopCraftArt.draw_chalk_dot(self, _cell_to_screen(ch_cell), _step, String(level["chalk"][ch_cell]))

	# 2. Pre-stitched clue half-stitches + subtle dark-bronze tack pins (distinct from Gold Beads!)
	var drawn_under: Dictionary = {}
	for clue: Variant in level["clue_strokes"]:
		var cax := String(clue["axis"])
		var ccol_spec := String(clue["color"])
		var ccells: Array = clue["cells"]
		_draw_stroke_bridges(ccells, ccol_spec, 1.0)
		for ci in range(ccells.size()):
			var c: Vector2i = ccells[ci]
			var ccol := LevelCatalog.color_at(ccol_spec, ci)
			var cp := _cell_to_screen(c)
			if cax == "knot":
				_draw_floss_stitch(cp, leg_len, leg_w, "slash", ccol, 1.0, false, false)
				_draw_floss_stitch(cp, leg_len, leg_w, "bslash", ccol, 1.0, false, true)
			else:
				_draw_floss_stitch(cp, leg_len, leg_w, cax, ccol, 1.0, false, false)
				var other_cax := "bslash" if cax == "slash" else "slash"
				if _filigree_auto_axis(c) == other_cax:
					_draw_floss_stitch(cp, leg_len, leg_w, other_cax, ccol, 1.0, false, true)
			drawn_under[c] = true
		if cax == "knot":
			# Decorative pre-placed accent knots render cleanly as plush embroidered jewels without clue tack pins
			continue
		var first_p := _cell_to_screen(clue["cells"][0])
		var last_p := _cell_to_screen(clue["cells"][clue["cells"].size() - 1])
		var pin_pts := [first_p] if clue["cells"].size() == 1 else [first_p, last_p]
		for ep: Variant in pin_pts:
			if _is_bead(clue["cells"][0]) and ep == first_p:
				continue
			if _is_bead(clue["cells"][clue["cells"].size() - 1]) and ep == last_p:
				continue
			if _is_pin(clue["cells"][0]) and ep == first_p:
				continue
			if _is_pin(clue["cells"][clue["cells"].size() - 1]) and ep == last_p:
				continue
			if _is_contrast_bead(clue["cells"][0]) and ep == first_p:
				continue
			if _is_contrast_bead(clue["cells"][clue["cells"].size() - 1]) and ep == last_p:
				continue
			var pr := maxf(2.8, _step * 0.11)
			draw_circle(ep + Vector2(0.6, 1.0), pr, Color(0.12, 0.07, 0.03, 0.34))
			draw_circle(ep, pr, Color("#5A4330"))
			draw_circle(ep + Vector2(-0.7, -0.7), maxf(1.0, pr * 0.36), Color("#E6D5BC"))

	# 3. Player-placed stylized plush silk strokes
	for m in placed_moves:
		var anim_t: float = m["anim_t"]
		var mcol := String(m["color"])
		for st: Variant in m["strokes"]:
			var st_ax := String(st["axis"])
			var other_ax := "bslash" if st_ax == "slash" else "slash"
			var st_cells: Array = st["cells"]
			var bridge_alpha := clampf(anim_t * 3.2, 0.0, 1.0)
			if bridge_alpha > 0.05:
				_draw_stroke_bridges(st_cells, mcol, bridge_alpha)
			for i in range(st_cells.size()):
				var t := clampf((anim_t - float(i) * 0.038) / 0.11, 0.0, 1.0)
				if t <= 0.0:
					continue
				var cell: Vector2i = st["cells"][i]
				var cell_col := LevelCatalog.color_at(mcol, i)
				var p := _cell_to_screen(cell)
				var pop := 1.0 if t >= 1.0 else (0.74 + 0.34 * sin(t * PI * 0.72))
				var glow := false
				if _win_wave_t >= 0.0:
					var dist := p.distance_to(_cloth_box.get_center()) / _cloth_box.size.x
					glow = absf(_win_wave_t - dist * 1.15) < 0.24
				var alpha := minf(1.0, t * 1.4)
				if st_ax == "knot":
					_draw_floss_stitch(p, leg_len * pop, leg_w * pop, "slash", cell_col, alpha, glow, false)
					_draw_floss_stitch(p, leg_len * pop, leg_w * pop, "bslash", cell_col, alpha, glow, true)
				else:
					var is_over_leg: bool = drawn_under.has(cell)
					_draw_floss_stitch(p, leg_len * pop, leg_w * pop, st_ax, cell_col, alpha, glow, is_over_leg)
					if _filigree_auto_axis(cell) == other_ax:
						_draw_floss_stitch(p, leg_len * pop, leg_w * pop, other_ax, cell_col, alpha, glow, true)
				drawn_under[cell] = true

	# 3b. Draw ALL Gold Beads (Mărgele) solidly ON TOP at every state (empty, half-stitched, or locked)
	# so they never vanish under a single thread or appear to move!
	for cell: Variant in level.get("beads", {}).keys():
		var entry: Dictionary = occ[cell]
		var locked: bool = entry["slash"] != null and entry["bslash"] != null
		_draw_gold_bead(_cell_to_screen(cell), locked)

	# 3c. Draw ALL Brass Tack Pins (Bolduri) solidly ON TOP so forced split points stay unmistakably clear!
	for cell: Variant in level.get("pins", {}).keys():
		var entry: Dictionary = occ[cell]
		var locked: bool = entry["slash"] != null and entry["bslash"] != null
		_draw_brass_pin(_cell_to_screen(cell), locked)

	# 3d. Draw ALL Contrast Beads (silver-rimmed obsidian diamonds) solidly ON TOP!
	for cell: Variant in level.get("contrast_beads", {}).keys():
		var entry: Dictionary = occ[cell]
		var locked: bool = entry["slash"] != null and entry["bslash"] != null
		HoopCraftArt.draw_contrast_bead(self, _cell_to_screen(cell), _step, locked)

	# 4. Live Drag Preview (supports 1-needle, 2-needle Twin Mirror, and 4-needle Quad Mirror!)
	if _drag_active and not _drag_preview.is_empty():
		var valid: bool = _drag_preview["valid"]
		var strokes: Array = _drag_preview["strokes"]
		var pcol := String(_drag_preview["color"])
		for st: Variant in strokes:
			var cells: Array = st["cells"]
			var st_ax := String(st["axis"])
			var first_pt := _cell_to_screen(cells[0])
			var last_pt := _cell_to_screen(cells[cells.size() - 1])
			var ribbon_col := Color(0.95, 0.72, 0.24, 0.32) if valid else Color(0.84, 0.22, 0.18, 0.28)
			if cells.size() >= 2:
				draw_line(first_pt, last_pt, ribbon_col, _step * 0.88, true)
				_draw_stroke_bridges(cells, pcol, 0.92 if valid else 0.42)

			var other_axis := "bslash" if st_ax == "slash" else "slash"
			for ci in range(cells.size()):
				var c: Vector2i = cells[ci]
				var cell_col := LevelCatalog.color_at(pcol, ci)
				var p := _cell_to_screen(c)
				var in_bounds: bool = level["cells"].has(c)
				var will_lock := false
				if valid and in_bounds:
					if st_ax == "knot" or _filigree_auto_axis(c) == other_axis:
						will_lock = true
					else:
						var e: Dictionary = occ[c]
						if e[other_axis] != null:
							var same_p: bool = String(e[other_axis]["color"]) == cell_col
							if _is_contrast_bead(c):
								will_lock = not same_p
							else:
								will_lock = same_p or _is_bead(c)
				if will_lock:
					draw_circle(p, _step * 0.48, Color(0.98, 0.82, 0.36, 0.46))
				if in_bounds:
					if st_ax == "knot":
						_draw_floss_stitch(p, leg_len, leg_w, "slash", cell_col, 0.90 if valid else 0.36, will_lock, false)
						_draw_floss_stitch(p, leg_len, leg_w, "bslash", cell_col, 0.90 if valid else 0.36, will_lock, true)
					else:
						_draw_floss_stitch(p, leg_len, leg_w, st_ax, cell_col, 0.88 if valid else 0.36, will_lock, will_lock)
						if valid and _filigree_auto_axis(c) == other_axis:
							_draw_floss_stitch(p, leg_len, leg_w, other_axis, cell_col, 0.88, true, true)
				if not valid and Vector2i(_drag_preview["bad_cell"]) == c:
					draw_arc(p, _step * 0.44, 0.0, TAU, 24, CraftStyle.COL_BAD, 2.6)

			var bead_r := maxf(8.5, _step * 0.32)
			draw_circle(last_pt, bead_r * 1.55, Color(0.97, 0.76, 0.30, 0.30) if valid else Color(0.85, 0.25, 0.20, 0.25))
			draw_circle(last_pt, bead_r, Color(1.0, 0.96, 0.88, 0.88))
			draw_arc(last_pt, bead_r, 0.0, TAU, 24, CraftStyle.COL_GOLD if valid else CraftStyle.COL_BAD, 2.3)

			if cells.size() >= 2:
				_draw_swipe_needle(first_pt, last_pt, pcol, valid)

		# 4b. Unobstructed floating above-thumb callout pill (clearly visible above a big thumb!)
		_draw_drag_callout(valid, pcol, int(_drag_preview["len"]), int(_drag_preview["lock_count"]))

	# 5. Golden cross-lock sparkles
	for pt in _particles:
		var life: float = pt["life"]
		draw_circle(pt["pos"], float(pt["size"]) * life, Color(0.98, 0.82, 0.36, clampf(life, 0.0, 1.0)))

func _draw_drag_callout(valid: bool, color_code: String, length: int, locks: int) -> void:
	var anchor := _drag_curr_pt
	if anchor == Vector2.ZERO:
		return
	var txt := ""
	if not valid:
		txt = tr("UI_DRAG_BLOCKED")
	elif locks > 0:
		txt = "%d · +%d X" % [length, locks]
	else:
		txt = (tr("UI_DRAG_HALF") % length) if length == 1 else (tr("UI_DRAG_STITCHES") % length)
	var fnt := CraftStyle.font_ui_bold()
	var fsz := 20
	var tw := fnt.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
	var pill_w := tw + 40.0
	var pill_h := 38.0
	var cx := clampf(anchor.x, _cloth_box.position.x + pill_w * 0.5, _cloth_box.end.x - pill_w * 0.5)
	var cy := clampf(anchor.y - 62.0, _hoop_box.position.y + 24.0, _cloth_box.end.y - pill_h)
	var rect := Rect2(cx - pill_w * 0.5, cy - pill_h * 0.5, pill_w, pill_h)

	_ensure_draw_caches()
	_callout_sb.border_color = CraftStyle.COL_GOOD if (valid and locks > 0) else (CraftStyle.COL_GOLD if valid else CraftStyle.COL_BAD)
	draw_style_box(_callout_sb, rect)

	var first_col := LevelCatalog.color_at(color_code, 0)
	var last_col := LevelCatalog.color_at(color_code, color_code.length() - 1)
	var pal: Dictionary = CraftStyle.THREAD_PALETTE.get(first_col, CraftStyle.THREAD_PALETTE["R"])
	var dot_c := Vector2(rect.position.x + 15.0, rect.get_center().y)
	draw_circle(dot_c, 6.0, pal["main"] if valid else CraftStyle.COL_BAD)
	if valid and LevelCatalog.is_variegated(color_code) and last_col != first_col:
		var pal2: Dictionary = CraftStyle.THREAD_PALETTE.get(last_col, CraftStyle.THREAD_PALETTE["Y"])
		draw_circle(dot_c + Vector2(3.5, 0.0), 4.2, pal2["main"])
	draw_arc(dot_c, 6.0, 0.0, TAU, 14, CraftStyle.COL_INK, 1.2, true)
	var text_col := CraftStyle.COL_GOOD if (valid and locks > 0) else (CraftStyle.COL_INK if valid else CraftStyle.COL_BAD)
	draw_string(fnt, Vector2(rect.position.x + 26.0, rect.get_center().y + fsz * 0.35), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, text_col)

func _draw_gold_bead(center: Vector2, locked: bool) -> void:
	_ensure_draw_caches()
	HoopCraftArt.draw_gold_bead(self, center, _step, _oct_unit, locked)

func _draw_cutwork_eyelet(center: Vector2) -> void:
	HoopCraftArt.draw_cutwork_eyelet(self, center, _step)

func _draw_stroke_bridges(cells: Array, color_spec: String, alpha: float) -> void:
	if cells.size() < 2:
		return
	for i in range(cells.size() - 1):
		var c0: Vector2i = cells[i]
		var c1: Vector2i = cells[i + 1]
		if maxi(absi(c1.x - c0.x), absi(c1.y - c0.y)) <= 1:
			continue
		var p0 := _cell_to_screen(c0)
		var p1 := _cell_to_screen(c1)
		var dir := (p1 - p0).normalized()
		var inset := _step * 0.48
		var a := p0 + dir * inset
		var b := p1 - dir * inset
		if a.distance_to(b) < 2.0:
			continue
		var col_code := LevelCatalog.color_at(color_spec, i)
		var pal: Dictionary = CraftStyle.THREAD_PALETTE.get(col_code, CraftStyle.THREAD_PALETTE["R"])
		var lw := maxf(2.6, _step * 0.11)
		draw_dashed_line(a, b, Color(pal["dark"], 0.86 * alpha), lw, maxf(4.5, _step * 0.18))

func _draw_brass_pin(center: Vector2, locked: bool) -> void:
	HoopCraftArt.draw_brass_pin(self, center, _step, locked)

func _draw_floss_stitch(center: Vector2, length: float, width: float, axis: String, color_code: String, alpha: float, glow: bool, is_over_leg: bool) -> void:
	var angle := -PI * 0.25 if axis == "slash" else PI * 0.25
	var dir := Vector2(cos(angle), sin(angle))
	var half_l := length * 0.42

	var hole_col := Color(0.28, 0.20, 0.12, 0.45 * alpha)
	draw_circle(center - dir * half_l, maxf(1.3, width * 0.12), hole_col)
	draw_circle(center + dir * half_l, maxf(1.3, width * 0.12), hole_col)

	var dest := Rect2(-length * 0.5, -width * 0.5, length, width)

	draw_set_transform(center, angle, Vector2.ONE)
	var sh_off := Vector2(0.8, 2.2) if is_over_leg else Vector2(0.5, 1.4)
	var sh_col := Color(0.14, 0.08, 0.03, (0.24 if is_over_leg else 0.16) * alpha)
	draw_texture_rect(FlossAtlas.get_stitch_silhouette(), Rect2(dest.position + sh_off, dest.size), false, sh_col)
	if glow:
		draw_line(Vector2(-half_l, 0), Vector2(half_l, 0), Color(0.98, 0.80, 0.34, 0.45 * alpha), width * 1.35, true)

	var floss_tex := FlossAtlas.get_floss_texture(color_code)
	draw_texture_rect(floss_tex, dest, false, Color(1, 1, 1, alpha))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

func _draw_swipe_needle(first_pt: Vector2, last_pt: Vector2, color_code: String, valid: bool) -> void:
	HoopCraftArt.draw_swipe_needle(self, first_pt, last_pt, _step, _time_sec, color_code, valid)
