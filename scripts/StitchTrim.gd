class_name StitchTrim
extends Control

## Subtle, tasteful hand-stitched embroidery accent bar for UI elements.
## Renders tiny vector cross-stitches ('X' or half-stitches '/') in a chosen silk dye,
## replacing generic flat bars and dividers with authentic needlework craft details.

var dye_color: Color = CraftStyle.COL_CRIMSON
var accent_color: Color = CraftStyle.COL_GOLD
var stitch_count: int = 5
var style_mode: String = "row" # "row" (X X X X X), "flourish" (/ / X \ \), "diamond" (· / X \ ·)

func configure(col: Color, count: int = 5, mode: String = "row", accent: Color = CraftStyle.COL_GOLD) -> void:
	dye_color = col
	stitch_count = count
	style_mode = mode
	accent_color = accent
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(maxf(48.0, float(count) * 14.0), 14.0)
	queue_redraw()

func _draw() -> void:
	var cy := size.y * 0.5
	var cx := size.x * 0.5
	var sp := 12.0
	var r := 4.0

	if style_mode == "row":
		var total_w := float(stitch_count - 1) * sp
		var start_x := cx - total_w * 0.5
		for i in range(stitch_count):
			var p := Vector2(start_x + float(i) * sp, cy)
			var is_center := (i == stitch_count / 2) and (stitch_count % 2 == 1)
			var col := accent_color if (is_center and stitch_count >= 5) else dye_color
			_draw_mini_x(p, r, col)
	elif style_mode == "flourish":
		# Subtle half-stitch flourish:  /  /  X  \  \  (pure Half-Stitch motif!)
		var offsets := [-2.0, -1.0, 0.0, 1.0, 2.0]
		for idx in range(offsets.size()):
			var p := Vector2(cx + offsets[idx] * 14.0, cy)
			if idx < 2:
				_draw_half_leg(p, r, true, dye_color)
			elif idx == 2:
				_draw_mini_x(p, r + 1.0, accent_color)
			else:
				_draw_half_leg(p, r, false, dye_color)
	elif style_mode == "diamond":
		# Tiny 3-stitch gold & dye crest
		_draw_half_leg(Vector2(cx - 13.0, cy), r * 0.9, true, dye_color)
		_draw_mini_x(Vector2(cx, cy), r, accent_color)
		_draw_half_leg(Vector2(cx + 13.0, cy), r * 0.9, false, dye_color)

func _draw_half_leg(p: Vector2, r: float, is_slash: bool, col: Color) -> void:
	var a := p + (Vector2(-r, r) if is_slash else Vector2(-r, -r))
	var b := p + (Vector2(r, -r) if is_slash else Vector2(r, r))
	draw_circle(a, 1.1, Color(0.28, 0.19, 0.11, 0.35))
	draw_circle(b, 1.1, Color(0.28, 0.19, 0.11, 0.35))
	draw_line(a + Vector2(0.4, 0.9), b + Vector2(0.4, 0.9), Color(0.18, 0.10, 0.04, 0.22), 2.4, true)
	draw_line(a, b, col, 2.2, true)
	draw_line(a.lerp(b, 0.18), a.lerp(b, 0.82), Color(1.0, 0.98, 0.92, 0.32), 0.9, true)

func _draw_mini_x(p: Vector2, r: float, col: Color) -> void:
	_draw_half_leg(p, r, true, col)
	_draw_half_leg(p, r, false, col)
