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
	var r := maxf(8.5, step * 0.41)
	var inner_r := r * 0.72
	canvas.draw_circle(center, r + 1.5, Color(0.24, 0.16, 0.08, 0.20))
	canvas.draw_circle(center, inner_r, Color("#E3C89F"))
	canvas.draw_line(
		center + Vector2(-inner_r * 0.70, -inner_r * 0.22),
		center + Vector2(inner_r * 0.70, -inner_r * 0.22),
		Color("#CFA97A", 0.45), 1.4, true
	)
	canvas.draw_line(
		center + Vector2(-inner_r * 0.62, inner_r * 0.28),
		center + Vector2(inner_r * 0.62, inner_r * 0.28),
		Color("#CFA97A", 0.35), 1.2, true
	)
	canvas.draw_arc(center + Vector2(0.0, 1.0), inner_r - 0.6, PI * 1.12, PI * 1.88, 14, Color(0.26, 0.16, 0.07, 0.34), 2.0, true)
	var ring_w := maxf(3.2, r - inner_r)
	canvas.draw_arc(center, (r + inner_r) * 0.5, 0.0, TAU, 28, Color("#CCA677"), ring_w, true)
	canvas.draw_arc(center, r, 0.0, TAU, 28, Color("#8A6238", 0.85), 1.4, true)
	canvas.draw_arc(center, inner_r, 0.0, TAU, 24, Color("#7A532C", 0.85), 1.3, true)
	var ticks := 16
	for i in range(ticks):
		var a := TAU * float(i) / float(ticks)
		var dir := Vector2(cos(a), sin(a))
		canvas.draw_line(center + dir * inner_r, center + dir * r, Color("#996F43", 0.55), 1.0, true)

static func draw_brass_pin(canvas: CanvasItem, center: Vector2, step: float, locked: bool) -> void:
	var r := maxf(6.2, step * (0.25 if locked else 0.23))
	var shaft_tip := center + Vector2(0.0, r * 1.48)
	canvas.draw_line(center + Vector2(0.8, r * 0.45), shaft_tip + Vector2(0.8, 1.0), Color(0.14, 0.08, 0.03, 0.30), 2.2, true)
	canvas.draw_line(center + Vector2(0.0, r * 0.40), shaft_tip, Color("#6C5F52"), 2.0, true)
	canvas.draw_line(center + Vector2(-0.5, r * 0.45), shaft_tip + Vector2(-0.4, -0.4), Color("#D8CFC4", 0.72), 0.9, true)
	var head := center + Vector2(0.0, -r * 0.18)
	canvas.draw_circle(head + Vector2(1.4, 2.6), r * 1.04, Color(0.14, 0.08, 0.03, 0.34))
	canvas.draw_circle(head, r, Color("#8B5C12"))
	canvas.draw_circle(head + Vector2(-r * 0.06, -r * 0.08), r * 0.86, Color("#D69E2E") if not locked else Color("#E5B13E"))
	canvas.draw_circle(head + Vector2(-r * 0.20, -r * 0.24), r * 0.50, Color("#F6DA84", 0.88))
	canvas.draw_circle(head + Vector2(-r * 0.30, -r * 0.32), r * 0.22, Color("#FFFDF0"))
	canvas.draw_arc(head, r, 0.0, TAU, 20, Color("#563606"), 1.35, true)

static func draw_contrast_bead(canvas: CanvasItem, center: Vector2, step: float, locked: bool) -> void:
	# Silver-rimmed faceted obsidian diamond bead (unmistakably distinct from round/octagonal Gold Beads)
	var r := maxf(6.8, step * (0.30 if locked else 0.27))
	var ir := r * 0.72
	var d_pts := PackedVector2Array([
		center + Vector2(0.0, -r),
		center + Vector2(r, 0.0),
		center + Vector2(0.0, r),
		center + Vector2(-r, 0.0),
	])
	var sh_pts := PackedVector2Array([
		d_pts[0] + Vector2(1.0, 2.2),
		d_pts[1] + Vector2(1.0, 2.2),
		d_pts[2] + Vector2(1.0, 2.2),
		d_pts[3] + Vector2(1.0, 2.2),
	])
	var inner_pts := PackedVector2Array([
		center + Vector2(0.0, -ir),
		center + Vector2(ir, 0.0),
		center + Vector2(0.0, ir),
		center + Vector2(-ir, 0.0),
	])
	var ring_pts := PackedVector2Array([d_pts[0], d_pts[1], d_pts[2], d_pts[3], d_pts[0]])
	canvas.draw_colored_polygon(sh_pts, Color(0.10, 0.07, 0.04, 0.36))
	canvas.draw_colored_polygon(d_pts, Color("#C6CDD6"))
	canvas.draw_colored_polygon(inner_pts, Color("#1D2430") if not locked else Color("#283242"))
	canvas.draw_polyline(ring_pts, Color("#4D5663"), 1.35, true)
	# Crisp diagonal facet sheen across top-left bevel
	canvas.draw_line(
		center + Vector2(-ir * 0.55, -ir * 0.12),
		center + Vector2(-ir * 0.08, -ir * 0.58),
		Color("#E9F0F8", 0.78), 1.6, true
	)
	# Subtle split-diamond center mark symbolizing "two different colors"
	canvas.draw_circle(center, maxf(1.5, r * 0.16), Color("#DDE4EE", 0.85))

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
