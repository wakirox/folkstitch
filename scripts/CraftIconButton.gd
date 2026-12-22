class_name CraftIconButton
extends Button

## Tactile carved maple-wood circular icon button with subtle stitched running-stitch ring
## and crisp needlecraft-inspired glyphs ("back", "hint", "reset", "undo", "settings").

var icon_kind: String = "back"
var label_text: String = ""
var badge_text: String = ""
var _hovered: bool = false
var _pressed_down: bool = false
var _attention_glow: float = 0.0
var _attention_tween: Tween = null
var _pill_sb: StyleBoxFlat = null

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
	label_text = ""
	text = ""
	tooltip_text = tip
	custom_minimum_size = Vector2(diameter, diameter)
	flat = true
	focus_mode = Control.FOCUS_NONE
	_connect_signals()
	queue_redraw()

## Pill variant pairing the carved maple running-stitch frame and needlecraft glyph with a crisp label.
func configure_pill(kind: String, lbl: String, height: int = 50, tip: String = "") -> void:
	icon_kind = kind
	label_text = lbl
	text = ""
	tooltip_text = tip
	custom_minimum_size = Vector2(1, height)
	flat = true
	focus_mode = Control.FOCUS_NONE
	_connect_signals()
	queue_redraw()

func set_label(lbl: String) -> void:
	if label_text != lbl:
		label_text = lbl
		queue_redraw()

func _connect_signals() -> void:
	if not mouse_entered.is_connected(_on_enter):
		mouse_entered.connect(_on_enter)
		mouse_exited.connect(_on_exit)
		button_down.connect(_on_down)
		button_up.connect(_on_up)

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
	if not label_text.is_empty():
		_draw_pill()
		return
	var c := size * 0.5
	var r := minf(size.x, size.y) * 0.5 - 3.0
	var y_off := 1.5 if _pressed_down else 0.0
	var center := c + Vector2(0.0, y_off)
	var alpha := 0.44 if disabled else 1.0

	# Outer carved maple rim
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
	_draw_badge(y_off)

func _draw_badge(y_off: float) -> void:
	if badge_text.is_empty():
		return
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

func _draw_pill() -> void:
	if _pill_sb == null:
		_pill_sb = StyleBoxFlat.new()
	var y_off := 1.5 if _pressed_down else 0.0
	var alpha := 0.48 if disabled else 1.0
	var pad := 3.0
	var rect := Rect2(Vector2(pad, pad + y_off), size - Vector2(pad * 2.0, pad * 2.0 + y_off * 0.5))
	var rad := int(rect.size.y * 0.5)

	# Attention aura (same golden glow as circular CraftIconButton)
	if _attention_glow > 0.01 and not disabled:
		_pill_sb.bg_color = Color(CraftStyle.COL_GOLD_LIGHT, 0.48 * _attention_glow)
		_pill_sb.set_border_width_all(0)
		_pill_sb.set_corner_radius_all(rad + 3)
		_pill_sb.shadow_size = 0
		draw_style_box(_pill_sb, rect.grow(3.0 * _attention_glow))

	# Carved maple rim + warm ivory-maple face (matching circular CraftIconButton)
	var rim_col := CraftStyle.COL_GOLD if (_hovered and not disabled) else Color("#C3A170")
	if _attention_glow > 0.01 and not disabled:
		rim_col = rim_col.lerp(CraftStyle.COL_GOLD, _attention_glow)
	var face_col := Color("#FCF5E6") if (_hovered and not disabled) else Color("#F6EBD6")
	if _pressed_down and not disabled:
		face_col = Color("#EBDAC0")
	_pill_sb.bg_color = Color(face_col, alpha)
	_pill_sb.border_color = Color(rim_col, alpha)
	_pill_sb.set_border_width_all(2)
	_pill_sb.set_corner_radius_all(rad)
	_pill_sb.shadow_color = Color(0.18, 0.10, 0.04, 0.14 * alpha)
	_pill_sb.shadow_size = 0 if _pressed_down else 3
	_pill_sb.shadow_offset = Vector2(0.0, 2.0)
	draw_style_box(_pill_sb, rect)

	# Delicate top ivory highlight + inset dashed running-stitch trim (matching CraftIconButton & StitchedCtaButton)
	var ir := rect.grow(-4.8)
	var cap_r := ir.size.y * 0.5
	var x0 := ir.position.x + cap_r
	var x1 := ir.end.x - cap_r
	if x1 > x0:
		draw_line(
			Vector2(x0, rect.position.y + 2.5),
			Vector2(x1, rect.position.y + 2.5),
			Color(1.0, 0.99, 0.95, 0.72 * alpha), 1.4, true
		)
		var sc := Color(CraftStyle.COL_WALNUT, 0.30 * alpha)
		draw_dashed_line(Vector2(x0, ir.position.y), Vector2(x1, ir.position.y), sc, 1.25, 4.5)
		draw_dashed_line(Vector2(x0, ir.end.y), Vector2(x1, ir.end.y), sc, 1.25, 4.5)
		var lc := Vector2(x0, ir.position.y + cap_r)
		var rc := Vector2(x1, ir.position.y + cap_r)
		for seg_i in range(4):
			var da0 := PI * 0.5 + (PI * float(seg_i) / 4.0) + 0.10
			var da1 := PI * 0.5 + (PI * (float(seg_i) + 0.56) / 4.0)
			draw_arc(lc, cap_r, da0, da1, 5, sc, 1.25, true)
			draw_arc(rc, cap_r, da0 - PI, da1 - PI, 5, sc, 1.25, true)

	# Centered [needlecraft glyph + crisp bold label] (or label-only when icon_kind is empty)
	var fnt := CraftStyle.font_ui_bold()
	var fsz := 20
	var has_glyph := not icon_kind.is_empty()
	var s := minf(rect.size.y * 0.22, 9.8)
	var glyph_w := s * 2.1 if has_glyph else 0.0
	var gap := 8.0 if has_glyph else 0.0
	var max_tw := maxf(32.0, rect.size.x - glyph_w - gap - 28.0)
	var tw := fnt.get_string_size(label_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
	while tw > max_tw and fsz > 15:
		fsz -= 1
		tw = fnt.get_string_size(label_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
	var total_w := glyph_w + gap + tw
	var start_x := rect.position.x + (rect.size.x - total_w) * 0.5
	var mid_y := rect.position.y + rect.size.y * 0.5
	var ink := Color(CraftStyle.COL_INK, alpha)
	var hi := Color(1.0, 0.98, 0.92, 0.65 * alpha)
	if has_glyph:
		var gc := Vector2(start_x + glyph_w * 0.5, mid_y)
		_draw_glyph(gc + Vector2(0.0, 1.0), s, hi, 2.5, false)
		_draw_glyph(gc, s, ink, 2.5, true)
	draw_string(fnt, Vector2(start_x + glyph_w + gap, mid_y + fsz * 0.35), label_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, ink)
	_draw_badge(y_off)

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
