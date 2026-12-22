class_name TitleView
extends Control

## 3-Zone Thumb Architecture Title Screen with warm Lora Serif + Nunito Rounded typography,
## stitched crimson felt Hero CTA, carved maple icon button, and animated stylized hoop showcase.

signal play_requested(level_idx: int)
signal daily_requested()
signal gallery_requested()
signal settings_requested()

var _progress: ProgressStore
var _outer: MarginContainer
var _root_box: BoxContainer
var _kicker_lbl: Label
var _title_trim: StitchTrim
var _tagline_lbl: Label
var _hero_preview: MiniPreview
var _play_btn: StitchedCtaButton
var _daily_btn: CraftIconButton
var _gallery_btn: CraftIconButton
var _settings_btn: CraftIconButton
var _featured_lbl: Label

func set_bottom_safe_inset(px: int) -> void:
	if _outer != null:
		_outer.add_theme_constant_override("margin_bottom", 24 + maxi(0, px))

func setup(progress: ProgressStore) -> void:
	_progress = progress
	_build_ui()
	refresh()

func _build_ui() -> void:
	_outer = MarginContainer.new()
	_outer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_outer.add_theme_constant_override("margin_left", 24)
	_outer.add_theme_constant_override("margin_right", 24)
	_outer.add_theme_constant_override("margin_top", 24)
	_outer.add_theme_constant_override("margin_bottom", 24)
	add_child(_outer)

	var center_shell := CenterContainer.new()
	center_shell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center_shell.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_outer.add_child(center_shell)

	_root_box = VBoxContainer.new()
	_root_box.custom_minimum_size = Vector2(460, 0)
	_root_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_root_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_root_box.add_theme_constant_override("separation", 18)
	center_shell.add_child(_root_box)

	# --- TOP ZONE: Identity ---
	var top_zone := VBoxContainer.new()
	top_zone.alignment = BoxContainer.ALIGNMENT_CENTER
	top_zone.add_theme_constant_override("separation", 6)
	_root_box.add_child(top_zone)

	_kicker_lbl = Label.new()
	_kicker_lbl.text = tr("UI_KICKER")
	_kicker_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_ui(_kicker_lbl, 20, CraftStyle.COL_CRIMSON, true)
	top_zone.add_child(_kicker_lbl)

	var title := Label.new()
	title.text = "Folkstitch"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_serif(title, 52, CraftStyle.COL_INK)
	top_zone.add_child(title)

	var trim_center := CenterContainer.new()
	top_zone.add_child(trim_center)

	_title_trim = StitchTrim.new()
	_title_trim.configure(CraftStyle.COL_CRIMSON, 5, "flourish", CraftStyle.COL_GOLD)
	trim_center.add_child(_title_trim)

	_tagline_lbl = Label.new()
	_tagline_lbl.text = tr("UI_TAGLINE")
	_tagline_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_tagline_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	CraftStyle.apply_ui(_tagline_lbl, 22, CraftStyle.COL_INK_SOFT, false)
	top_zone.add_child(_tagline_lbl)

	# --- CENTER ZONE: Hero Animated Hoop Showcase ---
	var hero_zone := VBoxContainer.new()
	hero_zone.size_flags_vertical = Control.SIZE_EXPAND_FILL
	hero_zone.alignment = BoxContainer.ALIGNMENT_CENTER
	hero_zone.add_theme_constant_override("separation", 10)
	_root_box.add_child(hero_zone)

	var hero_center := CenterContainer.new()
	hero_zone.add_child(hero_center)

	_hero_preview = MiniPreview.new()
	_hero_preview.custom_minimum_size = Vector2(250, 250)
	hero_center.add_child(_hero_preview)

	_featured_lbl = Label.new()
	_featured_lbl.text = "Chapter I · Festival Star"
	_featured_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_featured_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	CraftStyle.apply_ui(_featured_lbl, 22, CraftStyle.COL_INK_SOFT, true)
	hero_zone.add_child(_featured_lbl)

	# --- BOTTOM THUMB ZONE: Stitched Hero CTA + Compact Secondary Strip ---
	var dock := VBoxContainer.new()
	dock.add_theme_constant_override("separation", 12)
	_root_box.add_child(dock)

	_play_btn = StitchedCtaButton.new()
	_play_btn.text = "START STITCHING"
	_play_btn.pressed.connect(func() -> void:
		if _progress.solved_count() >= LevelCatalog.count():
			daily_requested.emit()
		else:
			play_requested.emit(_progress.next_unsolved_index())
	)
	dock.add_child(_play_btn)

	var footer_strip := HBoxContainer.new()
	footer_strip.alignment = BoxContainer.ALIGNMENT_CENTER
	footer_strip.add_theme_constant_override("separation", 10)
	dock.add_child(footer_strip)

	_daily_btn = CraftIconButton.new()
	_daily_btn.configure_pill("", tr("UI_DAILY_STAR"), 54)
	_daily_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_daily_btn.pressed.connect(func() -> void: daily_requested.emit())
	footer_strip.add_child(_daily_btn)

	_gallery_btn = CraftIconButton.new()
	_gallery_btn.configure_pill("", "Collections", 54)
	_gallery_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_gallery_btn.pressed.connect(func() -> void: gallery_requested.emit())
	footer_strip.add_child(_gallery_btn)

	_settings_btn = CraftIconButton.new()
	_settings_btn.configure("settings", 50, tr("UI_SETTINGS"))
	_settings_btn.pressed.connect(func() -> void: settings_requested.emit())
	footer_strip.add_child(_settings_btn)

func refresh_locale() -> void:
	refresh()

func _col_name(cid: String, fallback: String) -> String:
	var key := "COL_%s_NAME" % cid
	var val := tr(key)
	return fallback if val == key else val

func refresh() -> void:
	if _progress == null:
		return
	if _kicker_lbl != null:
		_kicker_lbl.text = tr("UI_KICKER")
	if _tagline_lbl != null:
		_tagline_lbl.text = tr("UI_TAGLINE")
	var solved := _progress.solved_count()
	var total := LevelCatalog.count()
	var today := DailyStarGenerator.today_date_key()
	var daily_done := _progress.is_daily_solved(today)
	var all_solved := solved >= total

	var theme_col := CraftStyle.COL_CRIMSON
	if all_solved:
		var daily_lvl := DailyStarGenerator.build_daily(today)
		if daily_done:
			_hero_preview.configure(daily_lvl, true, true, true, _progress.get_saved_daily_stitches(today, daily_lvl))
			_play_btn.text = "%s · %s" % [tr("UI_REPLAY").to_upper(), tr("UI_DAILY_STAR").to_upper()]
		else:
			var daily_prog := _progress.get_in_progress("daily:" + today)
			_hero_preview.configure(daily_lvl, false, true, true, {}, daily_prog, true)
			_play_btn.text = tr("UI_DAILY_STAR").to_upper()
		var motif_name := String(daily_lvl.get("daily_motif", daily_lvl["title"]))
		_featured_lbl.text = "%s · %s" % [tr("UI_DAILY_STAR"), motif_name]
		_daily_btn.visible = false
	else:
		var next_idx := _progress.next_unsolved_index()
		var next_lvl := LevelCatalog.get_level(next_idx)
		var next_id := int(next_lvl["id"])
		var in_prog := _progress.get_in_progress(str(next_id))
		_hero_preview.configure(next_lvl, false, true, true, {}, in_prog, true)

		var next_cid := String(next_lvl["collection"])
		var next_col := LevelCatalog.get_collection(next_cid)
		var acc: Variant = next_col.get("accent", CraftStyle.COL_CRIMSON)
		theme_col = acc if acc is Color else Color(String(acc))
		var next_cname := _col_name(next_cid, String(next_col["name"]))
		_featured_lbl.text = "%s · %s" % [next_cname, next_lvl["title"]]

		if solved == 0:
			_play_btn.text = tr("UI_START")
		else:
			_play_btn.text = tr("UI_CONTINUE") % [next_cname.to_upper(), int(next_lvl["num"])]
		_daily_btn.visible = true
		_daily_btn.set_label(tr("UI_DAILY_DONE") if daily_done else tr("UI_DAILY_STAR"))

	_kicker_lbl.add_theme_color_override("font_color", theme_col)
	if _title_trim != null:
		_title_trim.configure(theme_col, 5, "flourish", CraftStyle.COL_GOLD)
	_play_btn.set_accent(theme_col, 60)
	_gallery_btn.set_label(tr("UI_COLLECTIONS_BTN") % [solved, total])
	_settings_btn.configure("settings", 50, tr("UI_SETTINGS"))
	_apply_responsive_sizing()

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _root_box != null:
		_apply_responsive_sizing()

func _apply_responsive_sizing() -> void:
	var w := size.x
	var h := size.y
	if w <= 0.0 or h <= 0.0:
		return
	var content_w := clampf(w - 48.0, 320.0, 460.0)
	_root_box.custom_minimum_size = Vector2(content_w, minf(h - 48.0, 820.0))
	var hoop_sz := clampf(minf(content_w * 0.70, h * 0.35), 175.0, 300.0)
	_hero_preview.custom_minimum_size = Vector2(hoop_sz, hoop_sz)
