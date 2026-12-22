class_name CollectionsView
extends Control

## World Folk Embroidery Collections Shelf ("Pattern Book" hub inspired by Apple Arcade's stitch.).
## Pins Today's Daily Star at top and showcases each country's illustrated embroidery book below.

signal back_requested()
signal collection_selected(col_id: String)
signal daily_selected()

var _progress: ProgressStore
var _back_btn: CraftIconButton
var _header_title_lbl: Label
var _content_box: VBoxContainer
var _progress_lbl: Label
var _grid: GridContainer
var _bottom_spacer: Control
var _bottom_inset: int = 0

func set_bottom_safe_inset(px: int) -> void:
	_bottom_inset = maxi(0, px)
	if _bottom_spacer != null and is_instance_valid(_bottom_spacer):
		_bottom_spacer.custom_minimum_size = Vector2(0, 24 + _bottom_inset)

func setup(progress: ProgressStore) -> void:
	_progress = progress
	_build_ui()
	refresh()

func _build_ui() -> void:
	var outer := MarginContainer.new()
	outer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	outer.add_theme_constant_override("margin_left", 20)
	outer.add_theme_constant_override("margin_right", 20)
	outer.add_theme_constant_override("margin_top", 16)
	outer.add_theme_constant_override("margin_bottom", 0)
	add_child(outer)

	var vbox := VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 14)
	outer.add_child(vbox)

	# Top Header Bar
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 12)
	vbox.add_child(header)

	_back_btn = CraftIconButton.new()
	_back_btn.configure("back", 50, tr("UI_TOOLTIP_BACK_TITLE"))
	_back_btn.pressed.connect(func() -> void: back_requested.emit())
	header.add_child(_back_btn)

	_header_title_lbl = Label.new()
	_header_title_lbl.text = tr("UI_WORLD_COLLECTIONS")
	_header_title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_header_title_lbl.custom_minimum_size = Vector2(1, 0)
	_header_title_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_header_title_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	CraftStyle.apply_serif(_header_title_lbl, 30, CraftStyle.COL_INK)
	header.add_child(_header_title_lbl)

	var pill := PanelContainer.new()
	CraftStyle.style_pill(pill)
	header.add_child(pill)

	_progress_lbl = Label.new()
	CraftStyle.apply_ui(_progress_lbl, 20, CraftStyle.COL_INK, true)
	pill.add_child(_progress_lbl)

	# Scrollable Shelf (touch/wheel scrollable, no chunky desktop scrollbar chrome)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	scroll.scroll_deadzone = 12
	scroll.follow_focus = false
	vbox.add_child(scroll)

	_content_box = VBoxContainer.new()
	_content_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_content_box.add_theme_constant_override("separation", 16)
	scroll.add_child(_content_box)

func refresh_locale() -> void:
	refresh()

func _col_tr(cid: String, suffix: String, fallback: String) -> String:
	var key := "COL_%s_%s" % [cid, suffix]
	var val := tr(key)
	return fallback if val == key else val

func refresh() -> void:
	if _progress == null:
		return
	if _back_btn != null:
		_back_btn.tooltip_text = tr("UI_TOOLTIP_BACK_TITLE")
	if _header_title_lbl != null:
		_header_title_lbl.text = tr("UI_WORLD_COLLECTIONS")
	_progress_lbl.text = "%d / %d" % [_progress.solved_count(), LevelCatalog.count()]

	for child in _content_box.get_children():
		child.queue_free()
	_grid = null

	# 1. Featured Daily Star Banner
	_content_box.add_child(_make_daily_banner())

	# 2. Section Heading
	var cols_list := LevelCatalog.get_collections()
	var sec_row := HBoxContainer.new()
	sec_row.add_theme_constant_override("separation", 10)
	_content_box.add_child(sec_row)

	var sec_lbl := Label.new()
	sec_lbl.text = tr("UI_HERITAGE_BOOKS")
	sec_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sec_lbl.custom_minimum_size = Vector2(1, 0)
	sec_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	CraftStyle.apply_serif(sec_lbl, 24, CraftStyle.COL_WALNUT_DARK)
	sec_row.add_child(sec_lbl)

	var cnt_lbl := Label.new()
	cnt_lbl.text = tr("UI_N_COLLECTIONS") % cols_list.size()
	cnt_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	CraftStyle.apply_ui(cnt_lbl, 20, CraftStyle.COL_INK_SOFT, true)
	sec_row.add_child(cnt_lbl)

	# 3. Country Pattern Book Cards Grid
	_grid = GridContainer.new()
	_grid.columns = _calc_columns()
	_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_grid.add_theme_constant_override("h_separation", 14)
	_grid.add_theme_constant_override("v_separation", 14)
	_content_box.add_child(_grid)

	for col in cols_list:
		_grid.add_child(_make_country_card(col))

	# True edge-to-edge bottom safe-area spacer inside the scroll container
	_bottom_spacer = Control.new()
	_bottom_spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bottom_spacer.custom_minimum_size = Vector2(0, 24 + _bottom_inset)
	_content_box.add_child(_bottom_spacer)

func _make_country_card(col: Dictionary) -> Button:
	var cid := String(col["id"])
	var lvls := LevelCatalog.get_collection_levels(cid)
	var total := lvls.size()
	var solved := _progress.solved_count_for_collection(cid)
	var completed := total > 0 and solved >= total
	var accent: Color = col["accent"]

	var btn := LinenCardButton.new()
	btn.configure_card(completed, CraftStyle.COL_GOOD if completed else accent, Vector2(154, 322), completed, "", true)
	btn.pressed.connect(func() -> void: collection_selected.emit(cid))

	var pad := MarginContainer.new()
	pad.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	pad.clip_contents = true
	pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pad.add_theme_constant_override("margin_left", 16)
	pad.add_theme_constant_override("margin_right", 16)
	pad.add_theme_constant_override("margin_top", 10)
	pad.add_theme_constant_override("margin_bottom", 10)
	btn.add_child(pad)

	var inner := VBoxContainer.new()
	inner.clip_contents = true
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.alignment = BoxContainer.ALIGNMENT_CENTER
	inner.add_theme_constant_override("separation", 4)
	pad.add_child(inner)

	# Subtle 5-stitch hand-embroidered cross-stitch trim in the country's signature silk dye
	var ribbon_center := CenterContainer.new()
	ribbon_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.add_child(ribbon_center)

	var stitch_trim := StitchTrim.new()
	stitch_trim.configure(accent, 5, "row", CraftStyle.COL_GOLD)
	ribbon_center.add_child(stitch_trim)

	var prev_center := CenterContainer.new()
	prev_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.add_child(prev_center)

	var showcase_lvl := LevelCatalog.get_level_by_id(int(col["showcase_level_id"]))
	var prev := MiniPreview.new()
	prev.custom_minimum_size = Vector2(102, 102)
	prev.configure(showcase_lvl, true, true, false)
	prev_center.add_child(prev)

	var name_lbl := Label.new()
	name_lbl.text = _col_tr(cid, "NAME", String(col["name"]))
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_lbl.custom_minimum_size = Vector2(1, 0)
	name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	name_lbl.max_lines_visible = 2
	name_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	name_lbl.add_theme_constant_override("line_spacing", -3)
	name_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	CraftStyle.apply_serif(name_lbl, 24, CraftStyle.COL_INK)
	inner.add_child(name_lbl)

	var craft_lbl := Label.new()
	craft_lbl.text = _col_tr(cid, "CRAFT", String(col["craft"]))
	craft_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	craft_lbl.custom_minimum_size = Vector2(1, 56)
	craft_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	craft_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	craft_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	craft_lbl.max_lines_visible = 2
	craft_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	craft_lbl.add_theme_constant_override("line_spacing", -2)
	craft_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	CraftStyle.apply_ui(craft_lbl, 20, CraftStyle.COL_INK_SOFT, false)
	inner.add_child(craft_lbl)

	if completed:
		var badge_c := CenterContainer.new()
		badge_c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		inner.add_child(badge_c)
		var comp_pill := StitchPill.new()
		comp_pill.configure(tr("UI_COMPLETE"), CraftStyle.COL_GOOD, CraftStyle.COL_GOLD_LIGHT, CraftStyle.COL_INK_LIGHT, true)
		badge_c.add_child(comp_pill)
	else:
		var prog_lbl := Label.new()
		prog_lbl.text = tr("UI_N_PATTERNS") % [solved, total]
		prog_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		prog_lbl.custom_minimum_size = Vector2(1, 36)
		prog_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		prog_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		prog_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		prog_lbl.clip_text = true
		prog_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		CraftStyle.apply_ui(prog_lbl, 20, accent, true)
		inner.add_child(prog_lbl)

	return btn

func _make_daily_banner() -> Button:
	var today := DailyStarGenerator.today_date_key()
	var daily_lvl := DailyStarGenerator.build_daily(today)
	var solved := _progress.is_daily_solved(today)

	var btn := LinenCardButton.new()
	btn.configure_card(true, CraftStyle.COL_GOOD if solved else CraftStyle.COL_GOLD, Vector2(0, 144), solved, "", false)
	btn.pressed.connect(func() -> void: daily_selected.emit())

	var row_margin := MarginContainer.new()
	row_margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row_margin.clip_contents = true
	row_margin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row_margin.add_theme_constant_override("margin_left", 16)
	row_margin.add_theme_constant_override("margin_right", 16)
	row_margin.add_theme_constant_override("margin_top", 10)
	row_margin.add_theme_constant_override("margin_bottom", 10)
	btn.add_child(row_margin)

	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 12)
	row_margin.add_child(row)

	var prev := MiniPreview.new()
	prev.custom_minimum_size = Vector2(76, 76)
	var daily_st := _progress.get_saved_daily_stitches(today, daily_lvl) if solved else {}
	prev.configure(daily_lvl, solved, true, false, daily_st)
	row.add_child(prev)

	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.clip_contents = true
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_theme_constant_override("separation", 2)
	row.add_child(col)

	var kicker := Label.new()
	kicker.text = tr("UI_TODAY_DAILY") % _format_short_date(today)
	kicker.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kicker.custom_minimum_size = Vector2(1, 0)
	kicker.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	kicker.mouse_filter = Control.MOUSE_FILTER_IGNORE
	CraftStyle.apply_ui(kicker, 20, CraftStyle.COL_CRIMSON, true)
	col.add_child(kicker)

	var t_lbl := Label.new()
	t_lbl.text = String(daily_lvl.get("daily_motif", daily_lvl["title"]))
	t_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t_lbl.custom_minimum_size = Vector2(1, 0)
	t_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t_lbl.max_lines_visible = 2
	t_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	t_lbl.add_theme_constant_override("line_spacing", -3)
	t_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	CraftStyle.apply_serif(t_lbl, 22, CraftStyle.COL_INK)
	col.add_child(t_lbl)

	var r_name := String(daily_lvl.get("daily_region", ""))
	if not r_name.is_empty():
		var r_lbl := Label.new()
		r_lbl.text = r_name
		r_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		r_lbl.custom_minimum_size = Vector2(1, 0)
		r_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		r_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		CraftStyle.apply_ui(r_lbl, 20, CraftStyle.COL_INK_SOFT, false)
		col.add_child(r_lbl)

	var pill_center := CenterContainer.new()
	pill_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(pill_center)

	var action_pill := StitchPill.new()
	if solved:
		action_pill.configure(tr("UI_WOVEN"), CraftStyle.COL_GOOD, CraftStyle.COL_GOLD_LIGHT, CraftStyle.COL_INK_LIGHT)
	else:
		action_pill.configure(tr("UI_STITCH"), CraftStyle.COL_CRIMSON, CraftStyle.COL_GOLD_LIGHT, CraftStyle.COL_INK_LIGHT)
	pill_center.add_child(action_pill)
	return btn

func _format_short_date(iso_date: String) -> String:
	var parts := iso_date.split("-")
	if parts.size() == 3:
		return "%s.%s" % [parts[2], parts[1]]
	return iso_date

func _calc_columns() -> int:
	if size.x >= 720.0:
		return 3
	return 2

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _grid != null:
		_grid.columns = _calc_columns()
