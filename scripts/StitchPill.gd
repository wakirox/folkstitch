class_name StitchPill
extends Control

## Compact tactile embroidered felt pill badge (used for the Daily Star "STITCH" action
## and solved badges): replaces bare text/fallback Unicode arrows with cohesive needlework UI.

var label_text: String = "STITCH"
var fill_color: Color = CraftStyle.COL_CRIMSON
var trim_color: Color = CraftStyle.COL_GOLD_LIGHT
var text_color: Color = CraftStyle.COL_INK_LIGHT
var is_compact: bool = false
var _body_sb: StyleBoxFlat = null

func _ensure_styles() -> void:
	if _body_sb == null:
		_body_sb = StyleBoxFlat.new()
		_body_sb.set_border_width_all(1)

func configure(
	txt: String,
	fill: Color = CraftStyle.COL_CRIMSON,
	trim: Color = CraftStyle.COL_GOLD_LIGHT,
	txt_col: Color = CraftStyle.COL_INK_LIGHT,
	compact: bool = false
) -> void:
	label_text = txt
	fill_color = fill
	trim_color = trim
	text_color = txt_col
	is_compact = compact
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fnt := CraftStyle.font_ui_bold()
	var fsz := 17 if compact else 20
	var tw := fnt.get_string_size(label_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
	if compact:
		custom_minimum_size = Vector2(clampf(tw + 22.0, 84.0, 114.0), 34.0)
	else:
		custom_minimum_size = Vector2(maxf(96.0, tw + 34.0), 46.0)
	queue_redraw()

func _draw() -> void:
	_ensure_styles()
	var rect := Rect2(Vector2.ZERO, size)
	var radius := rect.size.y * 0.5
	var rad_i := int(radius)

	# Flat embroidered felt body
	_body_sb.bg_color = fill_color
	_body_sb.border_color = trim_color
	_body_sb.set_corner_radius_all(rad_i)
	draw_style_box(_body_sb, rect)

	# Delicate inner dashed running-stitch trim
	var inset := 3.8 if is_compact else 4.5
	var ir := rect.grow(-inset)
	var top_y := ir.position.y
	var bot_y := ir.end.y
	var x0 := ir.position.x + radius * 0.55
	var x1 := ir.end.x - radius * 0.55
	if x1 > x0:
		draw_dashed_line(Vector2(x0, top_y), Vector2(x1, top_y), Color(trim_color, 0.72), 1.3, 4.0)
		draw_dashed_line(Vector2(x0, bot_y), Vector2(x1, bot_y), Color(trim_color, 0.72), 1.3, 4.0)

	# Crisp centered label (auto-fits inside pill width for verbose locales)
	var fnt := CraftStyle.font_ui_bold()
	var fsz := 17 if is_compact else 20
	var max_tw := maxf(24.0, size.x - 16.0)
	var tw := fnt.get_string_size(label_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
	while tw > max_tw and fsz > 14:
		fsz -= 1
		tw = fnt.get_string_size(label_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
	var tx := (size.x - tw) * 0.5
	var ty := size.y * 0.5 + fsz * 0.35
	draw_string(fnt, Vector2(tx, ty), label_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, text_color)
