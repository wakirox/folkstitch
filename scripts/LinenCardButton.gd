class_name LinenCardButton
extends Button

## Crisp, tailored flat pressed-linen swatch card button with
## architectural 14px corners and delicate inset stitched corner tacks.
## Replaces generic rounded-rectangle buttons in CollectionsView & GalleryView.

const COL_COMPLETED_BG := Color("#E7F3E3")
const COL_COMPLETED_HOVER := Color("#EFF8EC")
const COL_COMPLETED_DOWN := Color("#D8EAD2")
const COL_INDEX_INK := Color("#5E4630")

var is_highlighted: bool = false
var is_completed: bool = false
var show_check_seal: bool = false
var corner_index: String = ""
var accent_col: Color = CraftStyle.COL_GOLD
var _hovered: bool = false
var _down: bool = false
var _body_sb: StyleBoxFlat = null

func _ensure_styles() -> void:
	if _body_sb == null:
		_body_sb = StyleBoxFlat.new()
		_body_sb.set_corner_radius_all(14)

func configure_card(
	highlighted: bool = false,
	accent: Color = CraftStyle.COL_GOLD,
	min_sz: Vector2 = Vector2(154, 206),
	completed: bool = false,
	index_text: String = "",
	with_seal: bool = true
) -> void:
	is_highlighted = highlighted
	is_completed = completed
	show_check_seal = completed and with_seal
	corner_index = index_text
	accent_col = accent
	custom_minimum_size = min_sz
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mouse_filter = Control.MOUSE_FILTER_PASS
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
	_down = true
	queue_redraw()

func _on_up() -> void:
	_down = false
	queue_redraw()

func _notification(what: int) -> void:
	if what == NOTIFICATION_SCROLL_BEGIN:
		_down = false
		_hovered = false
		queue_redraw()

func _draw() -> void:
	_ensure_styles()
	var y_off := 1.0 if _down else 0.0
	var card_rect := Rect2(Vector2(1.0, 1.0 + y_off), size - Vector2(2.0, 2.0 + y_off))

	# Crisp flat pressed-linen body (warm cream normally, soft sage-linen wash when completed!)
	if is_completed:
		if _down:
			_body_sb.bg_color = COL_COMPLETED_DOWN
		elif _hovered:
			_body_sb.bg_color = COL_COMPLETED_HOVER
		else:
			_body_sb.bg_color = COL_COMPLETED_BG
		_body_sb.border_color = CraftStyle.COL_GOOD
		_body_sb.set_border_width_all(2)
	else:
		if _down:
			_body_sb.bg_color = CraftStyle.COL_MAPLE
		elif _hovered:
			_body_sb.bg_color = Color("#FCF8EE")
		else:
			_body_sb.bg_color = CraftStyle.COL_LINEN
		_body_sb.border_color = accent_col if is_highlighted else (CraftStyle.COL_GOLD if _hovered else Color("#C9AF89"))
		_body_sb.set_border_width_all(2 if is_highlighted else 1)
	draw_style_box(_body_sb, card_rect)

	# Delicate inset running-stitch linen frame (6px inside edges)
	var ir := card_rect.grow(-6.5)
	var frame_col := CraftStyle.COL_GOOD if is_completed else accent_col
	var sc := Color(frame_col, 0.44) if (is_completed or is_highlighted) else Color(CraftStyle.COL_WALNUT, 0.18)
	var pad_l := 30.0 if not corner_index.is_empty() else 10.0
	var pad_r := 30.0 if show_check_seal else 10.0
	var pad := 10.0
	draw_dashed_line(Vector2(ir.position.x + pad_l, ir.position.y), Vector2(ir.end.x - pad_r, ir.position.y), sc, 1.1, 4.5)
	draw_dashed_line(Vector2(ir.position.x + pad, ir.end.y), Vector2(ir.end.x - pad, ir.end.y), sc, 1.1, 4.5)
	draw_dashed_line(Vector2(ir.position.x, ir.position.y + pad_l), Vector2(ir.position.x, ir.end.y - pad), sc, 1.1, 4.5)
	draw_dashed_line(Vector2(ir.end.x, ir.position.y + pad_r), Vector2(ir.end.x, ir.end.y - pad), sc, 1.1, 4.5)

	# Subtle diagonal half-stitch corner tacks (omitted where corner stamp or checkmark seal sits)
	var tc := Color(frame_col, 0.72) if (is_completed or is_highlighted) else Color(CraftStyle.COL_WALNUT, 0.34)
	var tl := ir.position + Vector2(2.5, 2.5)
	var tr := Vector2(ir.end.x - 2.5, ir.position.y + 2.5)
	var bl := Vector2(ir.position.x + 2.5, ir.end.y - 2.5)
	var br := ir.end - Vector2(2.5, 2.5)
	if corner_index.is_empty():
		draw_line(tl + Vector2(-2.2, 2.2), tl + Vector2(2.2, -2.2), tc, 1.6, true)
	if not show_check_seal:
		draw_line(tr + Vector2(-2.2, -2.2), tr + Vector2(2.2, 2.2), tc, 1.6, true)
	draw_line(bl + Vector2(-2.2, -2.2), bl + Vector2(2.2, 2.2), tc, 1.6, true)
	draw_line(br + Vector2(-2.2, 2.2), br + Vector2(2.2, -2.2), tc, 1.6, true)

	# Crisp top-left pattern book index stamp (e.g. "01"), freeing 100% of card width for the title
	if not corner_index.is_empty():
		var idx_fnt := CraftStyle.font_ui_bold()
		var idx_col := CraftStyle.COL_GOOD if is_completed else COL_INDEX_INK
		draw_string(idx_fnt, Vector2(card_rect.position.x + 12.0, card_rect.position.y + 26.0), corner_index, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, idx_col)

	# Unmistakable top-right emerald & gold woven checkmark seal for completed puzzles/books
	if show_check_seal:
		var sc_pos := Vector2(card_rect.end.x - 22.0, card_rect.position.y + 22.0)
		var rad := 13.5
		draw_circle(sc_pos, rad, CraftStyle.COL_GOOD)
		draw_arc(sc_pos, rad - 1.8, 0.0, TAU, 24, CraftStyle.COL_GOLD_LIGHT, 1.5, true)
		var p0 := sc_pos + Vector2(-5.2, 0.4)
		var p1 := sc_pos + Vector2(-1.4, 4.2)
		var p2 := sc_pos + Vector2(5.6, -4.0)
		draw_polyline(PackedVector2Array([p0, p1, p2]), CraftStyle.COL_INK_LIGHT, 2.7, true)
		draw_circle(p0, 1.25, CraftStyle.COL_INK_LIGHT)
		draw_circle(p1, 1.25, CraftStyle.COL_INK_LIGHT)
		draw_circle(p2, 1.25, CraftStyle.COL_INK_LIGHT)
