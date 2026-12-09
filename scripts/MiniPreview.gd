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
var _resolved_pairs: Dictionary = {}
var _t: float = 0.0
var _shimmer_accum: float = 0.0

func _ready() -> void:
	_sync_process()

func set_shimmer(on: bool) -> void:
	animate_shimmer = on
	_sync_process()

func _sync_process() -> void:
	set_process(animate_shimmer and is_visible_in_tree())

func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED:
		_sync_process()

func configure(lvl: Dictionary, is_solved: bool, with_hoop: bool = true, shimmer: bool = false, custom_stitches: Dictionary = {}) -> void:
	level = lvl
	solved = is_solved
	show_hoop = with_hoop
	animate_shimmer = shimmer
	player_stitches = custom_stitches.duplicate(true) if custom_stitches != null else {}
	_rebuild_resolved_pairs()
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
	for st: Variant in all_strokes:
		var ax := String(st["axis"])
		var col := String(st["color"])
		var cs: Array = st["cells"]
		var expanded := _expand_sym_preview(ax, cs, sym, n_dim)
		for est: Variant in expanded:
			var eax := String(est["axis"])
			for c: Variant in est["cells"]:
				if eax == "knot":
					slash_map[c] = col
					bslash_map[c] = col
				elif eax == "slash":
					slash_map[c] = col
				else:
					bslash_map[c] = col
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

func _process(delta: float) -> void:
	if not animate_shimmer or not is_visible_in_tree():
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
			var g := step * 0.44
			var col := Color("#2F415B", 0.72)
			draw_line(p + Vector2(-g, -g), p + Vector2(g, g), col, maxf(1.6, step * 0.17), true)
			draw_line(p + Vector2(g, -g), p + Vector2(-g, g), col, maxf(1.6, step * 0.17), true)

	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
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
