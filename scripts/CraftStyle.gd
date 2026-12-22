class_name CraftStyle
extends RefCounted

## Shared design tokens, bundled warm craft typography (Lora Serif + Nunito Rounded),
## and 4-surface elevation helpers for Half-Stitch.

const FONT_LORA_BASE := preload("res://assets/fonts/Lora-Bold.ttf")
const FONT_NUNITO_BASE := preload("res://assets/fonts/Nunito-Bold.ttf")

const COL_INK := Color("#2B1D13")
const COL_INK_SOFT := Color("#4A3727")
const COL_INK_LIGHT := Color("#FFFBF2")

const COL_CRIMSON := Color("#9E1F1B")
const COL_CRIMSON_HOVER := Color("#B82B26")
const COL_CRIMSON_DARK := Color("#6E1310")

const COL_GOLD := Color("#E29E2B")
const COL_GOLD_LIGHT := Color("#F6CE69")
const COL_GOLD_TEXT := Color("#8A5409")

const COL_LINEN := Color("#F7F1E4")
const COL_MAPLE := Color("#F0E1C6")
const COL_MAPLE_DARK := Color("#D8BC90")
const COL_WALNUT := Color("#785531")
const COL_WALNUT_DARK := Color("#4A3018")

const COL_GOOD := Color("#216238")
const COL_BAD := Color("#9E1D17")
const COL_SCRIM := Color(0.14, 0.09, 0.05, 0.72)

const THREAD_PALETTE := {
	"R": {
		"name": "Crimson",
		"main": Color("#B82421"),
		"light": Color("#EA5C51"),
		"dark": Color("#6B100D"),
	},
	"B": {
		"name": "Navy",
		"main": Color("#21417A"),
		"light": Color("#5078BC"),
		"dark": Color("#102348"),
	},
	"G": {
		"name": "Forest",
		"main": Color("#286B43"),
		"light": Color("#4FA06E"),
		"dark": Color("#133D24"),
	},
	"Y": {
		"name": "Gold",
		"main": Color("#D69622"),
		"light": Color("#F6C95E"),
		"dark": Color("#8A5B09"),
	},
	"K": {
		"name": "Charcoal",
		"main": Color("#2E2A27"),
		"light": Color("#59524D"),
		"dark": Color("#141210"),
	},
	"T": {
		"name": "Turquoise",
		"main": Color("#1B8A8F"),
		"light": Color("#47B8BD"),
		"dark": Color("#0D4F52"),
	},
	"W": {
		"name": "Wine",
		"main": Color("#7F2353"),
		"light": Color("#B44E82"),
		"dark": Color("#4A0F2E"),
	},
}

static var _font_display: FontVariation = null
static var _font_ui_bold: FontVariation = null
static var _font_ui_semi: FontVariation = null

static func font_display() -> Font:
	if _font_display == null:
		_font_display = FontVariation.new()
		_font_display.base_font = FONT_LORA_BASE
		_font_display.variation_opentype = {0x77676874: 700}
		_font_display.variation_embolden = 0.22
	return _font_display

static func font_ui_bold() -> Font:
	if _font_ui_bold == null:
		_font_ui_bold = FontVariation.new()
		_font_ui_bold.base_font = FONT_NUNITO_BASE
		_font_ui_bold.variation_opentype = {0x77676874: 800}
		_font_ui_bold.variation_embolden = 0.28
	return _font_ui_bold

static func font_ui_semi() -> Font:
	if _font_ui_semi == null:
		_font_ui_semi = FontVariation.new()
		_font_ui_semi.base_font = FONT_NUNITO_BASE
		_font_ui_semi.variation_opentype = {0x77676874: 650}
		_font_ui_semi.variation_embolden = 0.12
	return _font_ui_semi

static func apply_serif(ctrl: Control, px: int, col: Color = COL_INK) -> void:
	ctrl.add_theme_font_override("font", font_display())
	ctrl.add_theme_font_size_override("font_size", px)
	ctrl.add_theme_color_override("font_color", col)

static func apply_ui(ctrl: Control, px: int, col: Color = COL_INK, bold: bool = false) -> void:
	ctrl.add_theme_font_override("font", font_ui_bold() if bold else font_ui_semi())
	ctrl.add_theme_font_size_override("font_size", px)
	ctrl.add_theme_color_override("font_color", col)

static func make_panel(
	bg: Color,
	border: Color,
	radius: int = 16,
	border_w: int = 2,
	shadow_size: int = 0,
	shadow_alpha: float = 0.22,
	pad_x: int = 14,
	pad_y: int = 10
) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = pad_x
	sb.content_margin_right = pad_x
	sb.content_margin_top = pad_y
	sb.content_margin_bottom = pad_y
	if shadow_size > 0:
		sb.shadow_color = Color(0.18, 0.10, 0.04, shadow_alpha)
		sb.shadow_size = shadow_size
		sb.shadow_offset = Vector2(0, maxi(2, shadow_size / 2))
	return sb

static func style_hero_cta(btn: Button, height: int = 60, accent: Color = COL_CRIMSON) -> void:
	btn.custom_minimum_size.y = height
	btn.add_theme_font_override("font", font_ui_bold())
	btn.add_theme_font_size_override("font_size", 20)
	btn.add_theme_color_override("font_color", COL_INK_LIGHT)
	btn.add_theme_color_override("font_hover_color", COL_INK_LIGHT)
	btn.add_theme_color_override("font_pressed_color", COL_INK_LIGHT)
	btn.add_theme_color_override("font_disabled_color", Color("#E4D8C5"))
	var hover_col := COL_CRIMSON_HOVER if accent.is_equal_approx(COL_CRIMSON) else accent.lightened(0.10)
	var press_col := COL_CRIMSON_DARK if accent.is_equal_approx(COL_CRIMSON) else accent.darkened(0.18)
	# Keep shadow_size small (3px) so GL Compatibility StyleBoxFlat stays crisp with zero banding.
	btn.add_theme_stylebox_override("normal", make_panel(accent, COL_GOLD_LIGHT, 20, 2, 3, 0.18, 24, 12))
	btn.add_theme_stylebox_override("hover", make_panel(hover_col, COL_GOLD_LIGHT, 20, 2, 4, 0.22, 24, 12))
	btn.add_theme_stylebox_override("pressed", make_panel(press_col, COL_GOLD, 20, 2, 0, 0.0, 24, 12))
	btn.add_theme_stylebox_override("disabled", make_panel(Color("#7D6B59"), Color("#A7957E"), 20, 2, 0, 0.0, 24, 12))
	btn.add_theme_stylebox_override("focus", StyleBoxEmpty.new())

static func style_secondary_btn(btn: Button, height: int = 48, font_px: int = 16, pad_x: int = 18) -> void:
	btn.custom_minimum_size.y = height
	btn.add_theme_font_override("font", font_ui_bold())
	btn.add_theme_font_size_override("font_size", font_px)
	btn.add_theme_color_override("font_color", COL_INK)
	btn.add_theme_color_override("font_hover_color", COL_INK)
	btn.add_theme_color_override("font_pressed_color", COL_INK)
	btn.add_theme_color_override("font_disabled_color", Color("#9B8974"))
	btn.add_theme_stylebox_override("normal", make_panel(Color("#F6EBD6"), Color("#C8A776"), 16, 2, 0, 0.0, pad_x, 8))
	btn.add_theme_stylebox_override("hover", make_panel(Color("#FCF5E6"), COL_GOLD, 16, 2, 0, 0.0, pad_x, 8))
	btn.add_theme_stylebox_override("pressed", make_panel(COL_MAPLE_DARK, COL_WALNUT, 16, 2, 0, 0.0, pad_x, 8))
	btn.add_theme_stylebox_override("disabled", make_panel(Color("#E6D7BC"), Color(COL_WALNUT, 0.24), 16, 1, 0, 0.0, pad_x, 8))
	btn.add_theme_stylebox_override("focus", StyleBoxEmpty.new())

static func style_card_surface(panel: PanelContainer, radius: int = 22, pad: int = 16) -> void:
	panel.add_theme_stylebox_override("panel", make_panel(COL_LINEN, Color("#C9AA7D"), radius, 2, 0, 0.0, pad, pad))

static func style_pill(panel: PanelContainer, bg: Color = Color(0.96, 0.92, 0.84, 0.72)) -> void:
	panel.add_theme_stylebox_override("panel", make_panel(bg, Color("#C8A776"), 99, 1, 0, 0.0, 14, 5))

static func difficulty_style(tier: int) -> Dictionary:
	# All foregrounds verified WCAG AA (>= 5.8:1) against COL_LINEN (#F7F1E4)
	match clampi(tier, 1, 4):
		1:
			return {
				"fg": Color("#1F6B43"),
				"bg": Color("#286B43", 0.13),
				"border": Color("#286B43", 0.38),
				"key": "UI_DIFF_1",
			}
		2:
			return {
				"fg": Color("#7D4700"),
				"bg": Color("#D69622", 0.16),
				"border": Color("#B87B14", 0.44),
				"key": "UI_DIFF_2",
			}
		3:
			return {
				"fg": Color("#9E1F1B"),
				"bg": Color("#9E1F1B", 0.12),
				"border": Color("#9E1F1B", 0.38),
				"key": "UI_DIFF_3",
			}
		_:
			return {
				"fg": Color("#6A1B54"),
				"bg": Color("#7F2353", 0.14),
				"border": Color("#7F2353", 0.44),
				"key": "UI_DIFF_4",
			}
