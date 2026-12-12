class_name BobbinButton
extends Button

## Studio-photographed notched maple embroidery bobbin with real cross-wound 6-strand cotton floss,
## dynamic length numeral printed on the blank maple flange, golden selection lift, and count badge.

const BOBBIN_WIDTH := 78.0
const BOBBIN_DRAW_W := 74.0
const BOBBIN_SPRITE_ASPECT := 256.0 / 304.0
const WAIST_UV_TOP := 0.217
const WAIST_UV_BOT := 0.793
const MAX_WAIST_H := 74.0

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
	var body_h := _body_height_for_len(length)
	custom_minimum_size = Vector2(BOBBIN_WIDTH, ceilf(body_h + 14.0))
	size_flags_vertical = Control.SIZE_SHRINK_END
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

static func _flange_heights() -> Vector2:
	var base_h := BOBBIN_DRAW_W / BOBBIN_SPRITE_ASPECT
	return Vector2(base_h * WAIST_UV_TOP, base_h * (1.0 - WAIST_UV_BOT))

static func _waist_height_for_len(length: int) -> float:
	# Smooth absolute scale from len=1 (compact) to len=11 (tall full spool) so muscle memory holds across every puzzle.
	# Uses taller vertical range (up to 74px waist) so long & multi-band variegated spools stand out clearly!
	var frac: float
	match clampi(length, 1, 11):
		1: frac = 0.17
		2: frac = 0.23
		3: frac = 0.34
		4: frac = 0.44
		5: frac = 0.54
		6: frac = 0.64
		7: frac = 0.73
		8: frac = 0.81
		9: frac = 0.88
		10: frac = 0.94
		_: frac = 1.00
	return MAX_WAIST_H * frac

static func _body_height_for_len(length: int) -> float:
	var fh := _flange_heights()
	return fh.x + _waist_height_for_len(length) + fh.y

func _draw_3slice(tex: Texture2D, body: Rect2, top_h: float, bot_h: float, tint: Color, uv_top: float = 0.217, uv_bot: float = 0.793) -> void:
	var tw := float(tex.get_width())
	var th := float(tex.get_height())
	var mid_h := maxf(4.0, body.size.y - top_h - bot_h)
	draw_texture_rect_region(
		tex,
		Rect2(body.position.x, body.position.y, body.size.x, top_h + 0.5),
		Rect2(0.0, 0.0, tw, th * uv_top),
		tint
	)
	draw_texture_rect_region(
		tex,
		Rect2(body.position.x, body.position.y + top_h, body.size.x, mid_h + 0.5),
		Rect2(0.0, th * uv_top, tw, th * (uv_bot - uv_top)),
		tint
	)
	draw_texture_rect_region(
		tex,
		Rect2(body.position.x, body.position.y + top_h + mid_h, body.size.x, bot_h),
		Rect2(0.0, th * uv_bot, tw, th * (1.0 - uv_bot)),
		tint
	)

func _draw() -> void:
	var w := size.x
	var h := size.y
	var lift := -6.0 if (is_selected and remaining_count > 0) else 0.0
	var alpha := 1.0 if remaining_count > 0 else 0.34

	var base_col := LevelCatalog.color_at(thread_color, 0)
	var bob_tex := FlossAtlas.get_bobbin_texture(base_col)
	var sil_tex := FlossAtlas.get_bobbin_silhouette()
	var draw_w := minf(BOBBIN_DRAW_W, w - 4.0)
	var base_h := draw_w / BOBBIN_SPRITE_ASPECT
	var top_flange_h := base_h * WAIST_UV_TOP
	var bot_flange_h := base_h * (1.0 - WAIST_UV_BOT)
	var waist_h := _waist_height_for_len(thread_len)
	var draw_h := top_flange_h + waist_h + bot_flange_h

	# Bottom-align all spools on the maple tabletop baseline so taller spools stand visibly taller!
	var bottom_y := h - 4.0 + lift
	var body := Rect2((w - draw_w) * 0.5, bottom_y - draw_h, draw_w, draw_h)

	# Dynamic silhouette-following tabletop contact shadow (3-sliced to match exact spool height)
	var sh_y := 6.5 if (is_selected and remaining_count > 0) else 3.0
	var sh_rect := Rect2(body.position + Vector2(1.0, sh_y), body.size)
	_draw_3slice(sil_tex, sh_rect, top_flange_h, bot_flange_h, Color(0.18, 0.10, 0.04, (0.18 if is_selected else 0.22) * alpha))

	# 3-sliced golden selection aura hugs both short (len=2) and tall (len=11) maple flanges cleanly!
	if is_selected and remaining_count > 0:
		var pad_x := draw_w * 0.10
		var pad_y := base_h * (16.0 / 190.0)
		var glow_rect := Rect2(body.position - Vector2(pad_x, pad_y), body.size + Vector2(pad_x * 2.0, pad_y * 2.0))
		var glow_uv_top := (16.0 + 190.0 * WAIST_UV_TOP) / 222.0
		var glow_uv_bot := (16.0 + 190.0 * WAIST_UV_BOT) / 222.0
		_draw_3slice(FlossAtlas.get_bobbin_glow(), glow_rect, top_flange_h + pad_y, bot_flange_h + pad_y, Color(1, 1, 1, 1), glow_uv_top, glow_uv_bot)

	# Crisp 3-sliced maple bobbin + wrapped 6-strand cotton floss (solid or multi-band variegated!)
	if not LevelCatalog.is_variegated(thread_color):
		_draw_3slice(bob_tex, body, top_flange_h, bot_flange_h, Color(1, 1, 1, alpha))
	else:
		_draw_variegated_bobbin(body, top_flange_h, bot_flange_h, alpha)

	# Crisp burned/inked length numeral centered on the blank top maple flange
	var font := CraftStyle.font_ui_bold()
	var num_str := str(thread_len)
	var fsize := 21
	var tsize := font.get_string_size(num_str, HORIZONTAL_ALIGNMENT_CENTER, -1, fsize)
	draw_string(
		font,
		Vector2(body.get_center().x - tsize.x * 0.5, body.position.y + top_flange_h * 0.56 + fsize * 0.34),
		num_str,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		fsize,
		Color(CraftStyle.COL_INK, alpha)
	)

	# Compact remaining count pill tucked neatly on bottom-right corner (TOP = length, BOTTOM-RIGHT = count)
	var badge_str := "x%d" % remaining_count
	var bsize := 14
	var bts := font.get_string_size(badge_str, HORIZONTAL_ALIGNMENT_CENTER, -1, bsize)
	var pill_w := maxf(26.0, bts.x + 10.0)
	var pill_h := 21.0
	var badge_x := minf(body.end.x - 3.0, w - pill_w * 0.5 + 2.0)
	var badge_center := Vector2(badge_x, body.end.y - 7.0)
	var pill_rect := Rect2(badge_center.x - pill_w * 0.5, badge_center.y - pill_h * 0.5, pill_w, pill_h)
	_ensure_styles()
	_pill_sb.bg_color = CraftStyle.COL_INK if remaining_count > 0 else Color("#8A7A68")
	draw_style_box(_pill_sb, pill_rect)
	draw_string(
		font,
		Vector2(pill_rect.get_center().x - bts.x * 0.5, pill_rect.position.y + pill_h * 0.72),
		badge_str,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		bsize,
		CraftStyle.COL_INK_LIGHT
	)

func _draw_variegated_bobbin(body: Rect2, top_h: float, bot_h: float, alpha: float) -> void:
	# Wound floss spans y=[0.217..0.793] on the 256x304 maple bobbin sprites.
	# Draw unstretched top flange, proportional thread waist bands inside mid_h, and unstretched bottom flange + tail.
	var waist_top := 0.217
	var waist_bot := 0.793
	var n := thread_color.length()
	var first_tex := FlossAtlas.get_bobbin_texture(LevelCatalog.color_at(thread_color, 0))
	var last_tex := FlossAtlas.get_bobbin_texture(LevelCatalog.color_at(thread_color, n - 1))
	var tw := float(first_tex.get_width())
	var th := float(first_tex.get_height())
	var tint := Color(1, 1, 1, alpha)
	var mid_h := maxf(4.0, body.size.y - top_h - bot_h)

	# Unstretched top maple flange
	draw_texture_rect_region(
		first_tex,
		Rect2(body.position.x, body.position.y, body.size.x, top_h + 0.5),
		Rect2(0.0, 0.0, tw, th * waist_top),
		tint
	)
	# Multi-band wound floss waist distributed evenly across mid_h
	var seam_w := 1.0 if n >= 7 else 1.4
	var prev_ch := ""
	for i in range(n):
		var ch := LevelCatalog.color_at(thread_color, i)
		var f0 := float(i) / float(n)
		var f1 := float(i + 1) / float(n)
		var t0 := waist_top + (waist_bot - waist_top) * f0
		var t1 := waist_top + (waist_bot - waist_top) * f1
		var tex := FlossAtlas.get_bobbin_texture(ch)
		draw_texture_rect_region(
			tex,
			Rect2(body.position.x, body.position.y + top_h + mid_h * f0, body.size.x, mid_h * (f1 - f0) + 0.5),
			Rect2(0.0, th * t0, tw, th * (t1 - t0)),
			tint
		)
		if i > 0 and ch != prev_ch:
			var seam_y := body.position.y + top_h + mid_h * f0
			var x0 := body.position.x + body.size.x * 0.14
			var x1 := body.position.x + body.size.x * 0.86
			draw_line(Vector2(x0, seam_y), Vector2(x1, seam_y), Color(0.14, 0.08, 0.03, 0.44 * alpha), seam_w)
		prev_ch = ch
	# Unstretched bottom maple flange + matching end-color tucked thread tail
	draw_texture_rect_region(
		last_tex,
		Rect2(body.position.x, body.position.y + top_h + mid_h, body.size.x, bot_h),
		Rect2(0.0, th * waist_bot, tw, th * (1.0 - waist_bot)),
		tint
	)
