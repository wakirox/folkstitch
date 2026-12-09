class_name LinenCardButton
extends Button

## Crisp, tailored pressed-linen swatch card button with tight contact shadow,
## architectural 14px corners, and delicate inset stitched corner tacks.
## Replaces generic bloated rounded-rectangle buttons in CollectionsView & GalleryView.

var is_highlighted: bool = false
var accent_col: Color = CraftStyle.COL_GOLD
var _hovered: bool = false
var _down: bool = false
var _sh_sb: StyleBoxFlat = null
var _body_sb: StyleBoxFlat = null

func _ensure_styles() -> void:
	if _sh_sb == null:
		_sh_sb = StyleBoxFlat.new()
		_sh_sb.set_corner_radius_all(14)
	if _body_sb == null:
		_body_sb = StyleBoxFlat.new()
		_body_sb.set_corner_radius_all(14)

func configure_card(highlighted: bool = false, accent: Color = CraftStyle.COL_GOLD, min_sz: Vector2 = Vector2(154, 206)) -> void:
	is_highlighted = highlighted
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
	var y_off := 1.5 if _down else 0.0
	var card_rect := Rect2(Vector2(1.0, 1.0 + y_off), size - Vector2(2.0, 4.0))

	# Crisp tight contact shadow (no muddy bleed into neighboring cards!)
	_sh_sb.bg_color = Color(0.22, 0.13, 0.05, 0.14 if _down else 0.19)
	draw_style_box(_sh_sb, Rect2(card_rect.position + Vector2(0.0, 1.2 if _down else 2.6), card_rect.size))

	# Crisp pressed-linen body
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
	var sc := Color(accent_col, 0.42) if is_highlighted else Color(CraftStyle.COL_WALNUT, 0.18)
	var pad := 10.0
	draw_dashed_line(Vector2(ir.position.x + pad, ir.position.y), Vector2(ir.end.x - pad, ir.position.y), sc, 1.1, 4.5)
	draw_dashed_line(Vector2(ir.position.x + pad, ir.end.y), Vector2(ir.end.x - pad, ir.end.y), sc, 1.1, 4.5)
	draw_dashed_line(Vector2(ir.position.x, ir.position.y + pad), Vector2(ir.position.x, ir.end.y - pad), sc, 1.1, 4.5)
	draw_dashed_line(Vector2(ir.end.x, ir.position.y + pad), Vector2(ir.end.x, ir.end.y - pad), sc, 1.1, 4.5)

	# Four subtle diagonal half-stitch corner tacks!
	var tc := Color(accent_col, 0.68) if is_highlighted else Color(CraftStyle.COL_WALNUT, 0.34)
	var tl := ir.position + Vector2(2.5, 2.5)
	var tr := Vector2(ir.end.x - 2.5, ir.position.y + 2.5)
	var bl := Vector2(ir.position.x + 2.5, ir.end.y - 2.5)
	var br := ir.end - Vector2(2.5, 2.5)
	draw_line(tl + Vector2(-2.2, 2.2), tl + Vector2(2.2, -2.2), tc, 1.6, true)
	draw_line(tr + Vector2(-2.2, -2.2), tr + Vector2(2.2, 2.2), tc, 1.6, true)
	draw_line(bl + Vector2(-2.2, -2.2), bl + Vector2(2.2, 2.2), tc, 1.6, true)
	draw_line(br + Vector2(-2.2, 2.2), br + Vector2(2.2, -2.2), tc, 1.6, true)
