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
	var cname := tr("COLOR_%s" % color_code)
	if cname == "COLOR_%s" % color_code:
		cname = String(CraftStyle.THREAD_PALETTE[color_code]["name"])
	tooltip_text = "%s · %d (x%d)" % [cname, length, count]
	queue_redraw()

func _draw() -> void:
	var w := size.x
	var h := size.y
	var lift := -6.0 if (is_selected and remaining_count > 0) else 0.0
	var alpha := 1.0 if remaining_count > 0 else 0.34

	var bob_tex := FlossAtlas.get_bobbin_texture(thread_color)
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

	# Crisp transparent-alpha maple bobbin + wrapped 6-strand cotton floss
	draw_texture_rect(bob_tex, body, false, Color(1, 1, 1, alpha))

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
