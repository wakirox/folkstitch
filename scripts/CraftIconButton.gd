class_name CraftIconButton
extends Button

## Tactile carved maple-wood circular icon button with subtle stitched running-stitch ring
## and crisp needlecraft-inspired glyphs ("back", "hint", "reset", "undo", "settings").

var icon_kind: String = "back"
var badge_text: String = ""
var _hovered: bool = false
var _pressed_down: bool = false
var _attention_glow: float = 0.0
var _attention_tween: Tween = null

func pulse_attention() -> void:
	if _attention_tween != null and _attention_tween.is_valid():
		_attention_tween.kill()
	_attention_glow = 0.0
	_attention_tween = create_tween()
	for _i in range(2):
		_attention_tween.tween_method(_set_attention_glow, 0.0, 1.0, 0.22).set_trans(Tween.TRANS_SINE)
		_attention_tween.tween_method(_set_attention_glow, 1.0, 0.0, 0.30).set_trans(Tween.TRANS_SINE)

func _set_attention_glow(val: float) -> void:
	_attention_glow = val
	queue_redraw()

func _exit_tree() -> void:
	if _attention_tween != null and _attention_tween.is_valid():
		_attention_tween.kill()
	_attention_tween = null

func set_badge(txt: String) -> void:
	if badge_text != txt:
		badge_text = txt
		queue_redraw()

func configure(kind: String, diameter: int = 50, tip: String = "") -> void:
	icon_kind = kind
	text = ""
	tooltip_text = tip
	custom_minimum_size = Vector2(diameter, diameter)
	flat = true
	focus_mode = Control.FOCUS_NONE
	if not mouse_entered.is_connected(_on_enter):
		mouse_entered.connect(_on_enter)
		mouse_exited.connect(_on_exit)
		button_down.connect(_on_down)
		button_up.connect(_on_up)
	queue_redraw()

func _on_enter() -> void:
	_hovered = true
	queue_redraw()

func _on_exit() -> void:
	_hovered = false
	queue_redraw()

func _on_down() -> void:
	_pressed_down = true
	queue_redraw()

func _on_up() -> void:
	_pressed_down = false
	queue_redraw()

func _draw() -> void:
	var c := size * 0.5
	var r := minf(size.x, size.y) * 0.5 - 3.0
	var y_off := 1.5 if _pressed_down else 0.0
	var center := c + Vector2(0.0, y_off)
	var alpha := 0.44 if disabled else 1.0

	# Tight warm tabletop shadow
	if not disabled:
		var sh_off := Vector2(0.8, 2.0 if _pressed_down else 3.4)
		draw_circle(c + sh_off, r + 0.5, Color(0.20, 0.11, 0.04, 0.20))

	# Outer carved maple bevel rim
	var rim_col := CraftStyle.COL_GOLD if (_hovered and not disabled) else Color("#C3A170")
	if _attention_glow > 0.01 and not disabled:
		draw_circle(center, r + 3.5 * _attention_glow, Color(CraftStyle.COL_GOLD_LIGHT, 0.52 * _attention_glow))
		rim_col = rim_col.lerp(CraftStyle.COL_GOLD, _attention_glow)
	draw_circle(center, r, Color(rim_col, alpha))

	# Warm ivory-maple face
	var face_col := Color("#FCF5E6") if _hovered else Color("#F6EBD6")
	if _pressed_down:
		face_col = Color("#EBDAC0")
	draw_circle(center, r - 2.0, Color(face_col, alpha))
	draw_arc(center, r - 2.6, -PI * 0.85, -PI * 0.15, 18, Color(1.0, 0.99, 0.95, 0.78 * alpha), 1.5, true)

	# Subtle stitched running-stitch ring around the disc perimeter (needlecraft detail!)
	var stitch_r := r - 4.8
	var segs := 14
	var stitch_col := Color(CraftStyle.COL_WALNUT, 0.30 * alpha)
	for i in range(segs):
		var a0 := (TAU * float(i) / float(segs)) + 0.07
		var a1 := (TAU * (float(i) + 0.56) / float(segs))
		draw_arc(center, stitch_r, a0, a1, 4, stitch_col, 1.25, true)

	# Crisp needlecraft glyph
	var ink := Color(CraftStyle.COL_INK, alpha)
	var hi := Color(1.0, 0.98, 0.92, 0.65 * alpha)
	var s := r * 0.44
	var w := 2.7

	_draw_glyph(center + Vector2(0.0, 1.0), s, hi, w, false)
	_draw_glyph(center, s, ink, w, true)

	# Optional corner counter badge (e.g. "3" helps left, "1" undo ready)
	if not badge_text.is_empty():
		var br := 10.5
		var bc := Vector2(size.x - br - 1.0, br + 1.0 + y_off * 0.5)
		var bg_col := CraftStyle.COL_WALNUT_DARK if disabled else CraftStyle.COL_CRIMSON
		draw_circle(bc + Vector2(0.5, 1.2), br, Color(0.16, 0.08, 0.03, 0.28))
		draw_circle(bc, br, Color(bg_col, 0.76 if disabled else 1.0))
		draw_arc(bc, br, 0.0, TAU, 18, Color("#FFF7E8", 0.92), 1.4, true)
		var fnt := CraftStyle.font_ui_bold()
		var fsz := 13
		var tw := fnt.get_string_size(badge_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
		draw_string(fnt, bc + Vector2(-tw * 0.5, fsz * 0.36), badge_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, CraftStyle.COL_INK_LIGHT)

func _draw_glyph(c: Vector2, s: float, col: Color, w: float, with_holes: bool) -> void:
	match icon_kind:
		"back":
			# Stitched chevron + two crisp running-stitch tail dashes + tiny embroidery pinholes!
			var tip := c + Vector2(-s * 0.78, 0.0)
			var up := c + Vector2(-s * 0.06, -s * 0.68)
			var dn := c + Vector2(-s * 0.06, s * 0.68)
			var tail_mid := c + Vector2(s * 0.14, 0.0)
			var tail_end := c + Vector2(s * 0.84, 0.0)
			if with_holes:
				var hcol := Color(CraftStyle.COL_WALNUT, col.a * 0.45)
				for pt: Variant in [tip, up, dn, tail_end]:
					draw_circle(pt, 1.6, hcol)
			# Two diagonal half-stitch chevron arms
			draw_line(tip, up, col, w, true)
			draw_line(tip, dn, col, w, true)
			# Crisp stitched running-thread tail (2 tidy dashes)
			draw_line(tip + Vector2(s * 0.24, 0.0), tail_mid, col, w * 0.92, true)
			draw_line(tail_mid + Vector2(s * 0.24, 0.0), tail_end, col, w * 0.92, true)
		"hint":
			var bulb_c := c + Vector2(0.0, -s * 0.18)
			draw_arc(bulb_c, s * 0.62, -PI * 1.22, PI * 0.22, 22, col, w, true)
			draw_line(bulb_c + Vector2(-s * 0.38, s * 0.50), c + Vector2(-s * 0.30, s * 0.68), col, w, true)
			draw_line(bulb_c + Vector2(s * 0.38, s * 0.50), c + Vector2(s * 0.30, s * 0.68), col, w, true)
			draw_line(c + Vector2(-s * 0.32, s * 0.72), c + Vector2(s * 0.32, s * 0.72), col, w, true)
			draw_line(c + Vector2(-s * 0.22, s * 0.98), c + Vector2(s * 0.22, s * 0.98), col, w * 0.9, true)
			draw_circle(bulb_c, 1.7, col)
		"reset":
			# Bold, larger double chasing circular arrows (unmistakable Restart/Reset icon!)
			var rr := s * 1.06
			var sw := w * 1.08
			for k in range(2):
				var offset := float(k) * PI
				var a0 := offset + PI * 0.17
				var a1 := offset + PI * 0.83
				draw_arc(c, rr, a0, a1, 20, col, sw, true)
				var tip_b := c + Vector2(cos(a1), sin(a1)) * rr
				var tang := Vector2(-sin(a1), cos(a1))
				var rad := Vector2(cos(a1), sin(a1))
				var p_tip := tip_b + tang * (s * 0.56) + rad * (s * 0.05)
				var p_out := tip_b - tang * (s * 0.22) + rad * (s * 0.54)
				var p_in := tip_b - tang * (s * 0.22) - rad * (s * 0.54)
				draw_colored_polygon(PackedVector2Array([p_tip, p_out, p_in]), col)
		"undo":
			# Classic unmistakable U-turn Undo arrow (left chevron + top stem + 180-deg curve + return tail)
			var tip := c + Vector2(-s * 0.78, -s * 0.28)
			var top_end := c + Vector2(s * 0.22, -s * 0.28)
			var curve_c := c + Vector2(s * 0.22, s * 0.22)
			var bot_end := c + Vector2(-s * 0.34, s * 0.72)
			var cr := s * 0.50
			if with_holes:
				var hcol := Color(CraftStyle.COL_WALNUT, col.a * 0.45)
				draw_circle(tip, 1.5, hcol)
				draw_circle(bot_end, 1.5, hcol)
			# Crisp 45-deg arrowhead pointing left
			draw_line(tip, tip + Vector2(s * 0.44, -s * 0.42), col, w, true)
			draw_line(tip, tip + Vector2(s * 0.44, s * 0.42), col, w, true)
			# Horizontal top bar -> smooth right U-turn -> bottom return tail
			draw_line(tip + Vector2(s * 0.08, 0.0), top_end, col, w, true)
			draw_arc(curve_c, cr, -PI * 0.5, PI * 0.5, 18, col, w, true)
			draw_line(c + Vector2(s * 0.22, s * 0.72), bot_end, col, w, true)
		"settings":
			# Cozy stitched craft gear/spool-wheel (6 spokes + clean center pinhole)
			draw_arc(c, s * 0.54, 0.0, TAU, 24, col, w * 0.95, true)
			draw_arc(c, s * 0.20, 0.0, TAU, 16, col, w * 0.75, true)
			for i in range(6):
				var ang := TAU * float(i) / 6.0
				var p0 := c + Vector2(cos(ang), sin(ang)) * (s * 0.56)
				var p1 := c + Vector2(cos(ang), sin(ang)) * (s * 0.88)
				draw_line(p0, p1, col, w * 1.15, true)
