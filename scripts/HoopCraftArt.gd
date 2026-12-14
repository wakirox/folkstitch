class_name HoopCraftArt
extends RefCounted

## Procedural cozy-craft ornament renderers drawn on top of HoopBoard linen:
##   - Faceted octagonal Gold Beads (Mărgele)
##   - Buttonhole-stitched Cutwork Eyelets (Ajur / drawn-thread openings)
##   - 3D domed antique Brass Tack Pins (Bolduri / forced split points)

static func draw_gold_bead(canvas: CanvasItem, center: Vector2, step: float, oct_unit: PackedVector2Array, locked: bool) -> void:
	var r := maxf(6.2, step * (0.28 if locked else 0.25))
	var ir := r * 0.80
	var pts := PackedVector2Array()
	var sh_pts := PackedVector2Array()
	var inner_pts := PackedVector2Array()
	var ring_pts := PackedVector2Array()
	pts.resize(8)
	sh_pts.resize(8)
	inner_pts.resize(8)
	ring_pts.resize(9)
	for i in range(8):
		var u := oct_unit[i]
		var p := center + u * r
		pts[i] = p
		ring_pts[i] = p
		sh_pts[i] = p + Vector2(1.0, 2.2)
		inner_pts[i] = center + u * ir
	ring_pts[8] = pts[0]
	canvas.draw_colored_polygon(sh_pts, Color(0.16, 0.09, 0.03, 0.32))
	canvas.draw_colored_polygon(pts, Color("#B57B14"))
	canvas.draw_colored_polygon(inner_pts, Color("#F4C44E") if locked else Color("#E8B43C"))
	canvas.draw_polyline(ring_pts, Color("#6B4608"), 1.3, true)
	canvas.draw_circle(center + Vector2(-r * 0.28, -r * 0.28), r * 0.26, Color("#FFF9DE"))
	canvas.draw_circle(center, r * 0.22, Color("#5A3B08") if not locked else Color("#7A520D"))

static func draw_cutwork_eyelet(canvas: CanvasItem, center: Vector2, step: float) -> void:
	# Authentic Reticella / Hardanger drawn-thread diamond cutwork window:
	# recessed open linen cutout with fine hemstitch border and delicate drawn-thread lace cross-bars!
	var r := maxf(10.5, step * 0.48)
	var ir := r * 0.78
	var outer_pts := PackedVector2Array([
		center + Vector2(0.0, -r),
		center + Vector2(r, 0.0),
		center + Vector2(0.0, r),
		center + Vector2(-r, 0.0),
	])
	var inner_pts := PackedVector2Array([
		center + Vector2(0.0, -ir),
		center + Vector2(ir, 0.0),
		center + Vector2(0.0, ir),
		center + Vector2(-ir, 0.0),
	])
	var outer_ring := PackedVector2Array([outer_pts[0], outer_pts[1], outer_pts[2], outer_pts[3], outer_pts[0]])
	var inner_ring := PackedVector2Array([inner_pts[0], inner_pts[1], inner_pts[2], inner_pts[3], inner_pts[0]])

	# Crisp ivory-linen stitched outer hem border
	canvas.draw_colored_polygon(outer_pts, Color("#E7D9C1"))
	# Recessed warm shadowed opening showing the table surface below the linen
	canvas.draw_colored_polygon(inner_pts, Color("#B99B74"))
	# Top-edge cast shadow inside the cut linen opening for genuine depth
	var top_sh := PackedVector2Array([
		inner_pts[0],
		inner_pts[1],
		inner_pts[1] + Vector2(-ir * 0.22, ir * 0.22),
		inner_pts[0] + Vector2(0.0, ir * 0.30),
		inner_pts[3] + Vector2(ir * 0.22, ir * 0.22),
		inner_pts[3],
	])
	canvas.draw_colored_polygon(top_sh, Color(0.24, 0.15, 0.07, 0.28))

	# Delicate drawn-thread Reticella lace bars spanning the open window (cardinal + woven lattice)
	var bar_col := Color("#F4EBD9", 0.78)
	var bar_w := maxf(1.2, step * 0.042)
	canvas.draw_line(inner_pts[0], inner_pts[2], bar_col, bar_w, true)
	canvas.draw_line(inner_pts[3], inner_pts[1], bar_col, bar_w, true)
	# Fine secondary woven lace bars at mid-edges
	var m_tl := (inner_pts[0] + inner_pts[3]) * 0.5
	var m_tr := (inner_pts[0] + inner_pts[1]) * 0.5
	var m_br := (inner_pts[1] + inner_pts[2]) * 0.5
	var m_bl := (inner_pts[2] + inner_pts[3]) * 0.5
	canvas.draw_line(m_tl, m_br, Color("#EFE4CE", 0.52), maxf(0.9, bar_w * 0.72), true)
	canvas.draw_line(m_tr, m_bl, Color("#EFE4CE", 0.52), maxf(0.9, bar_w * 0.72), true)
	# Tiny needle-lace center picot knot
	canvas.draw_circle(center, maxf(1.6, step * 0.055), Color("#F8F1E3", 0.90))

	# Crisp hemstitch border outlines & fine perpendicular stitch ticks along all 4 edges
	canvas.draw_polyline(outer_ring, Color("#8C6F4E", 0.90), 1.5, true)
	canvas.draw_polyline(inner_ring, Color("#6F5336", 0.92), 1.4, true)
	for edge_i in range(4):
		var a := inner_pts[edge_i]
		var b := inner_pts[(edge_i + 1) % 4]
		var oa := outer_pts[edge_i]
		var ob := outer_pts[(edge_i + 1) % 4]
		for k in range(1, 4):
			var t := float(k) / 4.0
			canvas.draw_line(a.lerp(b, t), oa.lerp(ob, t), Color("#7D5F3F", 0.62), 1.1, true)

static func draw_brass_pin(canvas: CanvasItem, center: Vector2, step: float, locked: bool) -> void:
	# Authentic tilted tailor's pearl-headed steel sewing pin stuck diagonally into the linen:
	# slim gleaming needle shaft + warm satin-pearl spherical head, 100% distinct from Gold Beads!
	var r := maxf(4.8, step * (0.175 if locked else 0.165))
	var head := center + Vector2(step * 0.27, -step * 0.38)
	var shadow_head := center + Vector2(step * 0.40, -step * 0.08)

	# 1. Grounded cast shadow along the linen (instant 3D "pin stuck into cloth" depth)
	canvas.draw_line(center, shadow_head, Color(0.16, 0.10, 0.04, 0.25), maxf(1.6, step * 0.044), true)
	canvas.draw_circle(shadow_head, r * 0.85, Color(0.16, 0.10, 0.04, 0.22))

	# 2. Exact puncture dimple at cell center so player immediately reads which cell is pinned
	canvas.draw_circle(center, maxf(2.2, step * 0.070), Color("#252C36", 0.92))
	canvas.draw_arc(center, maxf(2.8, step * 0.090), 0.0, TAU, 14, Color("#E4E8EE", 0.58), 0.9, true)

	# 3. Slim gleaming angled steel needle shaft tapering from puncture up into the pearl head
	var shaft_w := maxf(1.8, step * 0.050)
	var dir := (head - center).normalized()
	var perp := Vector2(-dir.y, dir.x)
	canvas.draw_line(center, head, Color("#333B47"), shaft_w + 1.4, true)
	canvas.draw_line(center, head, Color("#D2D8E0"), shaft_w, true)
	canvas.draw_line(
		center + perp * (-shaft_w * 0.25),
		head + perp * (-shaft_w * 0.25),
		Color("#FFFFFF", 0.90),
		maxf(0.8, shaft_w * 0.35),
		true
	)

	# 4. Warm satin ivory-pearl pinhead (distinct from yellow gold beads & cold magnifying glass!)
	canvas.draw_circle(head, r, Color("#B5A79A"))
	canvas.draw_circle(head + Vector2(-r * 0.08, -r * 0.10), r * 0.88, Color("#EFE8DF") if not locked else Color("#F7F2EA"))
	canvas.draw_circle(head + Vector2(-r * 0.22, -r * 0.24), r * 0.54, Color("#FFFDF9", 0.95))
	canvas.draw_circle(head + Vector2(-r * 0.34, -r * 0.34), r * 0.22, Color("#FFFFFF"))
	canvas.draw_arc(head, r, 0.0, TAU, 22, Color("#4A3F38"), 1.45, true)

static func draw_contrast_bead(canvas: CanvasItem, center: Vector2, step: float, locked: bool) -> void:
	# Bold silver-rimmed faceted obsidian diamond bead (prominent & unmistakable on phones!)
	var r := maxf(9.2, step * (0.38 if locked else 0.35))
	var ir := r * 0.76
	var d_pts := PackedVector2Array([
		center + Vector2(0.0, -r),
		center + Vector2(r, 0.0),
		center + Vector2(0.0, r),
		center + Vector2(-r, 0.0),
	])
	var sh_pts := PackedVector2Array([
		d_pts[0] + Vector2(1.4, 2.6),
		d_pts[1] + Vector2(1.4, 2.6),
		d_pts[2] + Vector2(1.4, 2.6),
		d_pts[3] + Vector2(1.4, 2.6),
	])
	var inner_pts := PackedVector2Array([
		center + Vector2(0.0, -ir),
		center + Vector2(ir, 0.0),
		center + Vector2(0.0, ir),
		center + Vector2(-ir, 0.0),
	])
	var upper_facet := PackedVector2Array([inner_pts[0], inner_pts[1], inner_pts[3]])
	var ring_pts := PackedVector2Array([d_pts[0], d_pts[1], d_pts[2], d_pts[3], d_pts[0]])
	canvas.draw_colored_polygon(sh_pts, Color(0.10, 0.07, 0.04, 0.38))
	canvas.draw_colored_polygon(d_pts, Color("#D5DCE4"))
	canvas.draw_colored_polygon(inner_pts, Color("#171D28") if not locked else Color("#202938"))
	canvas.draw_colored_polygon(upper_facet, Color("#2E3A4E") if not locked else Color("#3A4860"))
	canvas.draw_polyline(ring_pts, Color("#3E4754"), 1.6, true)
	# Crisp specular bevel highlight along upper-left facet edge
	canvas.draw_line(
		center + Vector2(-ir * 0.62, -ir * 0.10),
		center + Vector2(-ir * 0.08, -ir * 0.64),
		Color("#F2F7FC", 0.88), 2.0, true
	)
	# Bright silver center diamond jewel dot
	var cr := maxf(2.0, r * 0.19)
	canvas.draw_circle(center, cr, Color("#E4ECF5", 0.92))
	canvas.draw_circle(center, cr * 0.45, Color("#1B222E"))

static func draw_chalk_dot(canvas: CanvasItem, center: Vector2, step: float, color_code: String) -> void:
	# Soft, matte, powdery tailor's chalk pounce dot on neutral linen (flat, distinct from 3D beads)
	var pal: Dictionary = CraftStyle.THREAD_PALETTE.get(color_code, CraftStyle.THREAD_PALETTE["R"])
	var main_col: Color = pal["main"]
	var dark_col: Color = pal["dark"]
	var r := maxf(6.5, step * 0.31)
	canvas.draw_circle(center, r * 1.18, Color(main_col, 0.16))
	canvas.draw_circle(center, r * 0.90, Color(main_col, 0.34))
	canvas.draw_circle(center, r * 0.58, Color(main_col, 0.72))
	canvas.draw_arc(center, r * 0.62, 0.0, TAU, 18, Color(dark_col, 0.45), 1.2, true)

static func draw_swipe_needle(
	canvas: CanvasItem, first_pt: Vector2, last_pt: Vector2,
	step: float, time_sec: float, color_code: String, valid: bool
) -> void:
	var ntex := FlossAtlas.get_brass_needle()
	var travel := last_pt - first_pt
	if travel.length() < 1.0:
		return
	var dir := travel.normalized()
	var perp := Vector2(-dir.y, dir.x)
	var ang := dir.angle()
	var bob := sin(time_sec * 8.0) * 1.8

	var n_len := clampf(step * 2.55, 58.0, 102.0)
	var n_h := n_len * (float(ntex.get_height()) / float(ntex.get_width()))
	var needle_center := last_pt + dir * (n_len * 0.34 + bob) + perp * (-n_h * 0.15)
	var eye_pos := needle_center - dir * (n_len * 0.38)

	var tail_col := LevelCatalog.color_at(color_code, color_code.length() - 1)
	var pal: Dictionary = CraftStyle.THREAD_PALETTE.get(tail_col, CraftStyle.THREAD_PALETTE["R"])
	var ctrl := (eye_pos + last_pt) * 0.5 + perp * (16.0 + sin(time_sec * 5.0) * 2.6)
	var tail_end := eye_pos - dir * (n_len * 0.52) + perp * 20.0
	var tail_ctrl := eye_pos - dir * (n_len * 0.26) - perp * 9.0

	var pts_lead := _sample_quad_bezier(last_pt, ctrl, eye_pos, 16)
	var pts_tail := _sample_quad_bezier(eye_pos, tail_ctrl, tail_end, 14)
	var th_alpha := 0.95 if valid else 0.45

	for pts: Variant in [pts_lead, pts_tail]:
		var sh_pts := PackedVector2Array()
		for pt: Variant in pts:
			sh_pts.append(pt + Vector2(2.0, 3.6))
		canvas.draw_polyline(sh_pts, Color(0.18, 0.10, 0.04, 0.22 * th_alpha), 4.2, true)
		canvas.draw_polyline(pts, Color(pal["dark"], th_alpha), 4.0, true)
		canvas.draw_polyline(pts, Color(pal["main"], th_alpha), 2.9, true)
		canvas.draw_polyline(pts, Color(pal["light"], 0.55 * th_alpha), 1.1, true)

	var dest := Rect2(-n_len * 0.5, -n_h * 0.5, n_len, n_h)
	canvas.draw_set_transform(needle_center + Vector2(2.8, 5.4), ang, Vector2.ONE)
	canvas.draw_texture_rect(ntex, dest, false, Color(0.16, 0.09, 0.03, 0.24))
	canvas.draw_set_transform(needle_center, ang, Vector2.ONE)
	canvas.draw_texture_rect(ntex, dest, false, Color(1, 1, 1, 1.0 if valid else 0.65))
	canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

static func _sample_quad_bezier(p0: Vector2, p1: Vector2, p2: Vector2, steps: int) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in range(steps + 1):
		var t := float(i) / float(steps)
		var omt := 1.0 - t
		out.append(omt * omt * p0 + 2.0 * omt * t * p1 + t * t * p2)
	return out
