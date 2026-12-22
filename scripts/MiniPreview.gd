class_name MiniPreview
extends Control

## Stylized miniature embroidery hoop showcase powered by honey-beechwood hoop,
## woven cream linen, braided silk stitches, gold beads (mărgele), and 2-way / 4-way mirror seams.

const SHIMMER_INTERVAL := 0.066  # ~15 Hz: buttery gentle shimmer while saving 4x GPU wakeups under low_processor_mode

var level: Dictionary = {}
var solved: bool = true
var show_hoop: bool = true
var animate_shimmer: bool = false
var player_stitches: Dictionary = {}
var show_clues: bool = false
var partial_state: Dictionary = {}
var _resolved_pairs: Dictionary = {}
var _partial_occ: Dictionary = {}
var _has_partial_stitches: bool = false
var _t: float = 0.0
var _shimmer_accum: float = 0.0

func _ready() -> void:
	_sync_process()

func set_shimmer(on: bool) -> void:
	animate_shimmer = on
	_sync_process()

func _sync_process() -> void:
	set_process(animate_shimmer and (solved or _has_partial_stitches) and is_visible_in_tree())

func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED:
		_sync_process()

func configure(
	lvl: Dictionary,
	is_solved: bool,
	with_hoop: bool = true,
	shimmer: bool = false,
	custom_stitches: Dictionary = {},
	in_progress: Dictionary = {},
	preview_clues: bool = false
) -> void:
	level = lvl
	solved = is_solved
	show_hoop = with_hoop
	animate_shimmer = shimmer
	player_stitches = custom_stitches.duplicate(true) if custom_stitches != null else {}
	partial_state = in_progress.duplicate(true) if in_progress != null else {}
	show_clues = preview_clues
	_rebuild_resolved_pairs()
	_rebuild_partial_occ()
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sync_process()
	queue_redraw()

## Resolves exact [slash_color, bslash_color] per cell:
## Uses the player's actual stitched colors when provided, else reconstructs the true dual-color
## canonical pattern (including cross-color Gold Beads!) from clue + solution strokes.
func _rebuild_resolved_pairs() -> void:
	_resolved_pairs.clear()
	if level.is_empty():
		return
	var cells: Dictionary = level["cells"]
	if not player_stitches.is_empty():
		for cell: Variant in cells.keys():
			var key := "%d,%d" % [cell.x, cell.y]
			if player_stitches.has(key) and player_stitches[key] is Array and player_stitches[key].size() >= 2:
				_resolved_pairs[cell] = [String(player_stitches[key][0]), String(player_stitches[key][1])]
			else:
				var fb := String(cells[cell])
				_resolved_pairs[cell] = [fb, fb]
		return

	# Canonical fallback: populate true slash & bslash colors from clue + solution strokes (handles Gold Beads!)
	var slash_map: Dictionary = {}
	var bslash_map: Dictionary = {}
	var all_strokes: Array = []
	all_strokes.append_array(level.get("clue_strokes", []))
	all_strokes.append_array(level.get("solution_strokes", []))
	var sym := String(level.get("symmetry", "mirror" if bool(level.get("mirror", false)) else "none"))
	var n_dim := int(level.get("U", level.get("n", 0)))
	var filigree: Dictionary = level.get("filigree", {})
	for st: Variant in all_strokes:
		var ax := String(st["axis"])
		var col_spec := String(st["color"])
		var cs: Array = st["cells"]
		var expanded := _expand_sym_preview(ax, cs, sym, n_dim)
		for est: Variant in expanded:
			var eax := String(est["axis"])
			var other_ax := "bslash" if eax == "slash" else "slash"
			var est_cells: Array = est["cells"]
			for i in range(est_cells.size()):
				var c: Vector2i = est_cells[i]
				var cell_col := LevelCatalog.color_at(col_spec, i)
				if eax == "knot":
					slash_map[c] = cell_col
					bslash_map[c] = cell_col
				elif eax == "slash":
					slash_map[c] = cell_col
					if String(filigree.get(c, "")) == other_ax and not bslash_map.has(c):
						bslash_map[c] = cell_col
				else:
					bslash_map[c] = cell_col
					if String(filigree.get(c, "")) == other_ax and not slash_map.has(c):
						slash_map[c] = cell_col
	for cell: Variant in cells.keys():
		var fb := String(cells[cell])
		var sc := String(slash_map.get(cell, fb))
		var bc := String(bslash_map.get(cell, sc))
		if not slash_map.has(cell) and bslash_map.has(cell):
			sc = bc
		_resolved_pairs[cell] = [sc, bc]

func _expand_sym_preview(ax: String, cs: Array, sym: String, n_dim: int) -> Array:
	var out: Array = [{"axis": ax, "cells": cs}]
	if sym == "none":
		return out
	var flip_ax := "bslash" if ax == "slash" else ("slash" if ax == "bslash" else "knot")
	var m1: Array = []
	for c: Variant in cs:
		m1.append(Vector2i(c.y, c.x))
	out.append({"axis": flip_ax, "cells": m1})
	if sym == "quad" and n_dim > 0:
		var m2: Array = []
		var m3: Array = []
		for c: Variant in cs:
			m2.append(Vector2i(n_dim - 1 - c.y, n_dim - 1 - c.x))
			m3.append(Vector2i(n_dim - 1 - c.x, n_dim - 1 - c.y))
		out.append({"axis": flip_ax, "cells": m2})
		out.append({"axis": ax, "cells": m3})
	return out

func _apply_partial_stroke(
	axis: String,
	stroke_cells: Array,
	color_spec: String,
	valid_cells: Dictionary,
	filigree: Dictionary
) -> void:
	var other_axis := "bslash" if axis == "slash" else "slash"
	for i in range(stroke_cells.size()):
		var raw_c: Variant = stroke_cells[i]
		var c: Vector2i
		if raw_c is Vector2i:
			c = raw_c
		elif raw_c is Array and raw_c.size() >= 2:
			c = Vector2i(int(raw_c[0]), int(raw_c[1]))
		else:
			continue
		if not valid_cells.has(c):
			continue
		var col := LevelCatalog.color_at(color_spec, i)
		var pair: Array = _partial_occ.get(c, ["", ""])
		if axis == "knot":
			pair[0] = col
			pair[1] = col
		elif axis == "slash":
			pair[0] = col
			if String(filigree.get(c, "")) == other_axis and String(pair[1]).is_empty():
				pair[1] = col
		else:
			pair[1] = col
			if String(filigree.get(c, "")) == other_axis and String(pair[0]).is_empty():
				pair[0] = col
		_partial_occ[c] = pair
		_has_partial_stitches = true

func _rebuild_partial_occ() -> void:
	_partial_occ.clear()
	_has_partial_stitches = false
	if solved or level.is_empty() or (not show_clues and partial_state.is_empty()):
		return
	var valid_cells: Dictionary = level["cells"]
	var filigree: Dictionary = level.get("filigree", {})
	for clue: Variant in level.get("clue_strokes", []):
		if clue is Dictionary:
			_apply_partial_stroke(
				String(clue.get("axis", "slash")),
				clue.get("cells", []),
				String(clue.get("color", "R")),
				valid_cells,
				filigree
			)
	var raw_moves: Variant = partial_state.get("moves", [])
	if raw_moves is Array:
		for mv: Variant in raw_moves:
			if not (mv is Dictionary):
				continue
			var mcol := String(mv.get("color", "R"))
			var mstrokes: Variant = mv.get("strokes", [])
			if not (mstrokes is Array):
				continue
			for st: Variant in mstrokes:
				if st is Dictionary:
					var cs: Variant = st.get("cells", [])
					if cs is Array:
						_apply_partial_stroke(String(st.get("axis", "slash")), cs, mcol, valid_cells, filigree)

func _process(delta: float) -> void:
	if not animate_shimmer or (not solved and not _has_partial_stitches) or not is_visible_in_tree():
		set_process(false)
		return
	_t += delta
	_shimmer_accum += delta
	if _shimmer_accum < SHIMMER_INTERVAL:
		return
	_shimmer_accum = 0.0
	queue_redraw()

func _draw() -> void:
	if level.is_empty():
		return
	var side := minf(size.x, size.y)
	var hoop_box := Rect2((size.x - side) * 0.5, (size.y - side) * 0.5, side, side)

	if show_hoop:
		var sh_y := maxf(2.0, side * 0.022)
		var hoop_sil := FlossAtlas.get_hoop_silhouette()
		draw_texture_rect(hoop_sil, Rect2(hoop_box.position + Vector2(0.5, sh_y), hoop_box.size), false, Color(0.18, 0.10, 0.04, 0.17))
		draw_texture_rect(FlossAtlas.get_hoop_texture(), hoop_box, false)

	var n := FlossAtlas.HOOP_CLOTH_RECT_NORM
	var cloth_box := Rect2(
		hoop_box.position.x + n.position.x * side,
		hoop_box.position.y + n.position.y * side,
		n.size.x * side,
		n.size.y * side
	)

	var sym := String(level.get("symmetry", "mirror" if bool(level.get("mirror", false)) else "none"))
	var c := cloth_box.get_center()
	if sym == "mirror" or sym == "quad":
		draw_dashed_line(Vector2(c.x, cloth_box.position.y + 6.0), Vector2(c.x, cloth_box.end.y - 6.0), Color(CraftStyle.COL_GOLD, 0.55), 1.4, 4.0)
	if sym == "quad":
		draw_dashed_line(Vector2(cloth_box.position.x + 6.0, c.y), Vector2(cloth_box.end.x - 6.0, c.y), Color(CraftStyle.COL_GOLD, 0.55), 1.4, 4.0)

	var cells: Dictionary = level["cells"]
	if cells.is_empty():
		return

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
	var step := minf((cloth_box.size.x * 0.84) / span_x, (cloth_box.size.y * 0.84) / span_y)
	var mid_x := (min_x + max_x) * 0.5
	var mid_y := (min_y + max_y) * 0.5
	var leg_len := step * 1.44
	var leg_w := maxf(3.8, step * 0.58)
	var dest := Rect2(-leg_len * 0.5, -leg_w * 0.5, leg_len, leg_w)

	for cell: Variant in cells.keys():
		var p := Vector2(
			c.x + (float(cell.y - cell.x) - mid_x) * step,
			c.y + (float(cell.x + cell.y) - mid_y) * step
		)
		if solved:
			var pair: Array = _resolved_pairs.get(cell, [String(cells[cell]), String(cells[cell])])
			var tex_slash := FlossAtlas.get_floss_texture(String(pair[0]))
			var tex_bslash := FlossAtlas.get_floss_texture(String(pair[1]))
			var mod := Color.WHITE
			if animate_shimmer:
				var wave := sin(_t * 2.2 - float(cell.x + cell.y) * 0.45) * 0.5 + 0.5
				mod = Color(1.0 + wave * 0.14, 1.0 + wave * 0.11, 1.0 + wave * 0.06, 1.0)
			draw_set_transform(p, PI * 0.25, Vector2.ONE)
			draw_texture_rect(tex_bslash, dest, false, mod)
			draw_set_transform(p, -PI * 0.25, Vector2.ONE)
			draw_texture_rect(tex_slash, dest, false, mod)
		else:
			var pair: Array = _partial_occ.get(cell, ["", ""])
			var sc := String(pair[0])
			var bc := String(pair[1])
			var g := step * 0.44
			var col := Color("#2F415B", 0.72)
			var lw := maxf(1.6, step * 0.17)
			if bc.is_empty():
				draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
				draw_line(p + Vector2(-g, -g), p + Vector2(g, g), col, lw, true)
			if sc.is_empty():
				draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
				draw_line(p + Vector2(g, -g), p + Vector2(-g, g), col, lw, true)
			var mod := Color.WHITE
			if animate_shimmer and (not sc.is_empty() or not bc.is_empty()):
				var wave := sin(_t * 2.2 - float(cell.x + cell.y) * 0.45) * 0.5 + 0.5
				mod = Color(1.0 + wave * 0.14, 1.0 + wave * 0.11, 1.0 + wave * 0.06, 1.0)
			if not bc.is_empty():
				draw_set_transform(p, PI * 0.25, Vector2.ONE)
				draw_texture_rect(FlossAtlas.get_floss_texture(bc), dest, false, mod)
			if not sc.is_empty():
				draw_set_transform(p, -PI * 0.25, Vector2.ONE)
				draw_texture_rect(FlossAtlas.get_floss_texture(sc), dest, false, mod)

	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	var cutwork: Dictionary = level.get("cutwork", {})
	if not cutwork.is_empty():
		var cwr := maxf(3.0, step * 0.42)
		for cwcell: Variant in cutwork.keys():
			var cwp := Vector2(
				c.x + (float(cwcell.y - cwcell.x) - mid_x) * step,
				c.y + (float(cwcell.x + cwcell.y) - mid_y) * step
			)
			var pts := PackedVector2Array([
				cwp + Vector2(0.0, -cwr), cwp + Vector2(cwr, 0.0),
				cwp + Vector2(0.0, cwr), cwp + Vector2(-cwr, 0.0),
			])
			var ring := PackedVector2Array([pts[0], pts[1], pts[2], pts[3], pts[0]])
			draw_colored_polygon(pts, Color("#C2A47D"))
			draw_polyline(ring, Color("#7F6242"), maxf(1.0, cwr * 0.22), true)
	var beads: Dictionary = level.get("beads", {})
	if not beads.is_empty():
		var br := maxf(2.0, step * 0.22)
		for bcell: Variant in beads.keys():
			var bp := Vector2(
				c.x + (float(bcell.y - bcell.x) - mid_x) * step,
				c.y + (float(bcell.x + bcell.y) - mid_y) * step
			)
			draw_circle(bp, br, Color("#EAB844"))
			draw_circle(bp + Vector2(-br * 0.25, -br * 0.25), br * 0.35, Color("#FFF7D6"))
	var pins: Dictionary = level.get("pins", {})
	if not pins.is_empty() and not solved:
		var pr := maxf(2.0, step * 0.20)
		for pcell: Variant in pins.keys():
			var pp := Vector2(
				c.x + (float(pcell.y - pcell.x) - mid_x) * step,
				c.y + (float(pcell.x + pcell.y) - mid_y) * step
			)
			var head := pp + Vector2(step * 0.20, -step * 0.28)
			draw_line(pp, head, Color("#495363"), maxf(1.2, step * 0.10), true)
			draw_circle(head, pr, Color("#EEF3F8"))
			draw_arc(head, pr, 0.0, TAU, 12, Color("#3A4454"), 1.0, true)
	var cbeads: Dictionary = level.get("contrast_beads", {})
	if not cbeads.is_empty():
		var cr := maxf(2.4, step * 0.24)
		for cbcell: Variant in cbeads.keys():
			var cbp := Vector2(
				c.x + (float(cbcell.y - cbcell.x) - mid_x) * step,
				c.y + (float(cbcell.x + cbcell.y) - mid_y) * step
			)
			var pts := PackedVector2Array([
				cbp + Vector2(0.0, -cr), cbp + Vector2(cr, 0.0),
				cbp + Vector2(0.0, cr), cbp + Vector2(-cr, 0.0),
			])
			draw_colored_polygon(pts, Color("#C6CDD6"))
			var ir := cr * 0.68
			var ipts := PackedVector2Array([
				cbp + Vector2(0.0, -ir), cbp + Vector2(ir, 0.0),
				cbp + Vector2(0.0, ir), cbp + Vector2(-ir, 0.0),
			])
			draw_colored_polygon(ipts, Color("#202733"))
	var chalk: Dictionary = level.get("chalk", {})
	if not chalk.is_empty() and not solved:
		var chr := maxf(2.2, step * 0.24)
		for chcell: Variant in chalk.keys():
			var chp := Vector2(
				c.x + (float(chcell.y - chcell.x) - mid_x) * step,
				c.y + (float(chcell.x + chcell.y) - mid_y) * step
			)
			var cpal: Dictionary = CraftStyle.THREAD_PALETTE.get(String(chalk[chcell]), CraftStyle.THREAD_PALETTE["R"])
			draw_circle(chp, chr, Color(cpal["main"], 0.62))
