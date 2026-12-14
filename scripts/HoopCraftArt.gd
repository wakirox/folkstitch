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
