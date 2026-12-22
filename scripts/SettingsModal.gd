class_name SettingsModal
extends ColorRect

## Warm pressed-linen Settings popover for Folkstitch:
## Cozy Music, Stitch Sounds, Haptics, and live 7-Language Switcher.

signal closed()
signal music_toggled(enabled: bool)
signal sfx_toggled(enabled: bool)
signal haptics_toggled(enabled: bool)
signal language_changed(locale_code: String)

const LANGS := [
	{"code": "en", "name": "English"},
	{"code": "ro", "name": "Română"},
	{"code": "de", "name": "Deutsch"},
	{"code": "fr", "name": "Français"},
	{"code": "es", "name": "Español"},
	{"code": "it", "name": "Italiano"},
	{"code": "pt", "name": "Português"},
]

var _progress: ProgressStore
var _title_lbl: Label
var _music_lbl: Label
var _sfx_lbl: Label
var _haptics_lbl: Label
var _lang_lbl: Label
var _music_btn: Button
var _sfx_btn: Button
var _haptics_btn: Button
var _lang_btn: Button
var _done_btn: StitchedCtaButton
var _about_lbl: Label

func setup(progress: ProgressStore) -> void:
	_progress = progress
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	color = CraftStyle.COL_SCRIM
	visible = false
	_build_ui()
	refresh()

func open_modal() -> void:
	refresh()
	visible = true

func close_modal() -> void:
	visible = false
	closed.emit()

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		close_modal()
		accept_event()

func _build_ui() -> void:
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(center)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(430, 0)
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	CraftStyle.style_card_surface(card, 26, 22)
	center.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	card.add_child(vb)

	_title_lbl = Label.new()
	_title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_serif(_title_lbl, 30, CraftStyle.COL_INK)
	vb.add_child(_title_lbl)

	var trim_c := CenterContainer.new()
	vb.add_child(trim_c)
	var trim := StitchTrim.new()
	trim.configure(CraftStyle.COL_CRIMSON, 5, "flourish", CraftStyle.COL_GOLD)
	trim_c.add_child(trim)

	var r_music := _make_row()
	_music_lbl = r_music["label"]
	_music_btn = r_music["btn"]
	_music_btn.pressed.connect(func() -> void:
		_progress.music_enabled = not _progress.music_enabled
		_progress.save_data()
		music_toggled.emit(_progress.music_enabled)
		refresh()
	)
	vb.add_child(r_music["row"])

	var r_sfx := _make_row()
	_sfx_lbl = r_sfx["label"]
	_sfx_btn = r_sfx["btn"]
	_sfx_btn.pressed.connect(func() -> void:
		_progress.sound_enabled = not _progress.sound_enabled
		_progress.save_data()
		sfx_toggled.emit(_progress.sound_enabled)
		refresh()
	)
	vb.add_child(r_sfx["row"])

	var r_hap := _make_row()
	_haptics_lbl = r_hap["label"]
	_haptics_btn = r_hap["btn"]
	_haptics_btn.pressed.connect(func() -> void:
		_progress.haptics_enabled = not _progress.haptics_enabled
		_progress.save_data()
		haptics_toggled.emit(_progress.haptics_enabled)
		refresh()
	)
	vb.add_child(r_hap["row"])

	var r_lang := _make_row()
	_lang_lbl = r_lang["label"]
	_lang_btn = r_lang["btn"]
	_lang_btn.custom_minimum_size = Vector2(158, 50)
	_lang_btn.pressed.connect(_cycle_language)
	vb.add_child(r_lang["row"])

	var sp := Control.new()
	sp.custom_minimum_size = Vector2(0, 4)
	vb.add_child(sp)

	_done_btn = StitchedCtaButton.new()
	_done_btn.pressed.connect(close_modal)
	vb.add_child(_done_btn)

	_about_lbl = Label.new()
	_about_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_about_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	CraftStyle.apply_ui(_about_lbl, 20, CraftStyle.COL_INK_SOFT, false)
	vb.add_child(_about_lbl)

func _make_row() -> Dictionary:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	var lbl := Label.new()
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	CraftStyle.apply_ui(lbl, 21, CraftStyle.COL_INK, true)
	row.add_child(lbl)

	var btn := Button.new()
	btn.custom_minimum_size = Vector2(158, 50)
	CraftStyle.style_secondary_btn(btn, 50, 20)
	row.add_child(btn)
	return {"row": row, "label": lbl, "btn": btn}

func _current_lang_code() -> String:
	var loc := TranslationServer.get_locale().substr(0, 2).to_lower()
	for item: Variant in LANGS:
		if item["code"] == loc:
			return loc
	return "en"

func _cycle_language() -> void:
	var cur := _current_lang_code()
	var idx := 0
	for i in range(LANGS.size()):
		if LANGS[i]["code"] == cur:
			idx = (i + 1) % LANGS.size()
			break
	var next_code: String = LANGS[idx]["code"]
	_progress.locale_override = next_code
	_progress.save_data()
	TranslationServer.set_locale(next_code)
	language_changed.emit(next_code)
	refresh()

func refresh() -> void:
	if _progress == null or _title_lbl == null:
		return
	_title_lbl.text = tr("UI_SETTINGS")
	_music_lbl.text = tr("UI_MUSIC")
	_sfx_lbl.text = tr("UI_SFX")
	_haptics_lbl.text = tr("UI_HAPTICS")
	_lang_lbl.text = tr("UI_LANGUAGE")
	_music_btn.text = tr("UI_ON") if _progress.music_enabled else tr("UI_OFF")
	_sfx_btn.text = tr("UI_ON") if _progress.sound_enabled else tr("UI_OFF")
	_haptics_btn.text = tr("UI_ON") if _progress.haptics_enabled else tr("UI_OFF")

	var cur := _current_lang_code()
	for item: Variant in LANGS:
		if item["code"] == cur:
			_lang_btn.text = String(item["name"])
			break
	_done_btn.text = tr("UI_CLOSE").to_upper()
	if _about_lbl != null:
		var ver := String(ProjectSettings.get_setting("application/config/version", "1.0.0"))
		_about_lbl.text = tr("UI_SETTINGS_ABOUT") % ver
