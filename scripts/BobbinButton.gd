class_name BobbinButton
extends Button

## Studio-photographed notched maple embroidery bobbin with real cross-wound 6-strand cotton floss,
## dynamic length numeral printed on the blank maple flange, golden selection lift, and count badge.

var bobbin_key: String = ""
var thread_color: String = "R"
var thread_len: int = 3
var remaining_count: int = 0
var is_selected: bool = false
var _pill_sb: StyleBoxFlat = null

func _ensure_styles() -> void:
	if _pill_sb == null:
		_pill_sb = StyleBoxFlat.new()
		_pill_sb.border_color = Color("#FAF3E4")
		_pill_sb.set_border_width_all(2)
		_pill_sb.set_corner_radius_all(12)
		_pill_sb.shadow_color = Color(0.14, 0.08, 0.03, 0.28)
		_pill_sb.shadow_size = 4

func configure(bkey: String, color_code: String, length: int, count: int, selected: bool) -> void:
	_ensure_styles()
	bobbin_key = bkey
	thread_color = color_code
	thread_len = length
	remaining_count = count
	is_selected = selected
	disabled = (count <= 0)
	custom_minimum_size = Vector2(78, 96)
	flat = true
	focus_mode = Control.FOCUS_NONE
	var cname := _format_color_label(color_code)
	tooltip_text = "%s · %d (x%d)" % [cname, length, count]
	queue_redraw()

func _format_color_label(color_code: String) -> String:
	if not LevelCatalog.is_variegated(color_code):
		var key := "COLOR_%s" % color_code
		var t := tr(key)
		return t if t != key else String(CraftStyle.THREAD_PALETTE.get(color_code, CraftStyle.THREAD_PALETTE["R"])["name"])
	var parts: PackedStringArray = []
	var prev := ""
	for i in range(color_code.length()):
		var ch := color_code.substr(i, 1)
		if ch != prev:
			prev = ch
			var key := "COLOR_%s" % ch
			var t := tr(key)
			parts.append(t if t != key else String(CraftStyle.THREAD_PALETTE.get(ch, CraftStyle.THREAD_PALETTE["R"])["name"]))
	return "/".join(parts)

func _draw() -> void:
	var w := size.x
	var h := size.y
	var lift := -6.0 if (is_selected and remaining_count > 0) else 0.0
	var alpha := 1.0 if remaining_count > 0 else 0.34

	var base_col := LevelCatalog.color_at(thread_color, 0)
	var bob_tex := FlossAtlas.get_bobbin_texture(base_col)
	var sil_tex := FlossAtlas.get_bobbin_silhouette()
	var aspect := float(bob_tex.get_width()) / float(bob_tex.get_height())
	var draw_h := h - 10.0
	var draw_w := draw_h * aspect
	if draw_w > w - 4.0:
		draw_w = w - 4.0
		draw_h = draw_w / aspect
	var body := Rect2((w - draw_w) * 0.5, 8.0 + lift, draw_w, draw_h)

	# Dynamic silhouette-following tabletop contact shadow (lifts smoothly when bobbin is selected!)
	var sh_y := 6.5 if (is_selected and remaining_count > 0) else 3.0
	var sh_rect := Rect2(body.position + Vector2(1.0, sh_y), body.size)
	draw_texture_rect(sil_tex, sh_rect, false, Color(0.18, 0.10, 0.04, (0.18 if is_selected else 0.22) * alpha))

	# Single-pass pre-baked golden selection aura (hugs the exact notched maple curves, 1 draw call!)
	if is_selected and remaining_count > 0:
		var pad_x := draw_w * 0.10
		var pad_y := draw_h * (16.0 / 190.0)
		var glow_rect := Rect2(body.position - Vector2(pad_x, pad_y), body.size + Vector2(pad_x * 2.0, pad_y * 2.0))
		draw_texture_rect(FlossAtlas.get_bobbin_glow(), glow_rect, false)

	# Crisp transparent-alpha maple bobbin + wrapped 6-strand cotton floss (solid or multi-band variegated!)
	if not LevelCatalog.is_variegated(thread_color):
		draw_texture_rect(bob_tex, body, false, Color(1, 1, 1, alpha))
	else:
		_draw_variegated_bobbin(body, alpha)

	# Crisp burned/inked diagonal length numeral centered on the blank top maple flange
	var font := CraftStyle.font_ui_bold()
	var num_str := str(thread_len)
	var fsize := 21
	var tsize := font.get_string_size(num_str, HORIZONTAL_ALIGNMENT_CENTER, -1, fsize)
	draw_string(
		font,
		Vector2(body.get_center().x - tsize.x * 0.5, body.position.y + draw_h * 0.122 + fsize * 0.34),
		num_str,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		fsize,
		Color(CraftStyle.COL_INK, alpha)
	)

	# Compact remaining count pill tucked neatly on top-right corner
	var badge_center := Vector2(body.end.x - 4.0, body.position.y + 8.0)
	var badge_str := "x%d" % remaining_count
	var bsize := 16
	var bts := font.get_string_size(badge_str, HORIZONTAL_ALIGNMENT_CENTER, -1, bsize)
	var pill_w := maxf(30.0, bts.x + 12.0)
	var pill_rect := Rect2(badge_center.x - pill_w * 0.5, badge_center.y - 12.5, pill_w, 25.0)
	_ensure_styles()
	_pill_sb.bg_color = CraftStyle.COL_INK if remaining_count > 0 else Color("#8A7A68")
	draw_style_box(_pill_sb, pill_rect)
	draw_string(
		font,
		Vector2(pill_rect.get_center().x - bts.x * 0.5, pill_rect.position.y + 18.0),
		badge_str,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		bsize,
		CraftStyle.COL_INK_LIGHT
	)

func _draw_variegated_bobbin(body: Rect2, alpha: float) -> void:
	# Wound floss spans y=[0.217..0.793] on the 256x304 maple bobbin sprites.
	# Draw top flange from start color, proportional thread waist bands in sequence, and bottom tail from end color.
	var waist_top := 0.217
	var waist_bot := 0.793
	var n := thread_color.length()
	var first_tex := FlossAtlas.get_bobbin_texture(LevelCatalog.color_at(thread_color, 0))
	var last_tex := FlossAtlas.get_bobbin_texture(LevelCatalog.color_at(thread_color, n - 1))
	var tw := float(first_tex.get_width())
	var th := float(first_tex.get_height())
	var tint := Color(1, 1, 1, alpha)

	# Top maple flange
	draw_texture_rect_region(
		first_tex,
		Rect2(body.position.x, body.position.y, body.size.x, body.size.y * waist_top),
		Rect2(0.0, 0.0, tw, th * waist_top),
		tint
	)
	# Multi-band wound floss waist
	var prev_ch := ""
	for i in range(n):
		var ch := LevelCatalog.color_at(thread_color, i)
		var t0 := waist_top + (waist_bot - waist_top) * (float(i) / float(n))
		var t1 := waist_top + (waist_bot - waist_top) * (float(i + 1) / float(n))
		var tex := FlossAtlas.get_bobbin_texture(ch)
		draw_texture_rect_region(
			tex,
			Rect2(body.position.x, body.position.y + body.size.y * t0, body.size.x, body.size.y * (t1 - t0) + 0.5),
			Rect2(0.0, th * t0, tw, th * (t1 - t0)),
			tint
		)
		if i > 0 and ch != prev_ch:
			var seam_y := body.position.y + body.size.y * t0
			var x0 := body.position.x + body.size.x * 0.14
			var x1 := body.position.x + body.size.x * 0.86
			draw_line(Vector2(x0, seam_y), Vector2(x1, seam_y), Color(0.14, 0.08, 0.03, 0.48 * alpha), 1.6)
		prev_ch = ch
	# Bottom maple flange + matching end-color tucked thread tail
	draw_texture_rect_region(
		last_tex,
		Rect2(body.position.x, body.position.y + body.size.y * waist_bot, body.size.x, body.size.y * (1.0 - waist_bot)),
		Rect2(0.0, th * waist_bot, tw, th * (1.0 - waist_bot)),
		tint
	)
