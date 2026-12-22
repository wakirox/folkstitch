class_name PlayView
extends Control

## Responsive Gameplay Screen for Half-Stitch with carved wooden CraftIconButtons,
## Lora Serif + Nunito Rounded typography, stitched crimson felt Victory CTA,
## and adaptive Portrait Phone / Landscape Tablet layout.

signal gallery_requested(col_id: String)
signal settings_requested()

var _progress: ProgressStore
var _audio: StitchAudio
var _outer: MarginContainer
var _current_idx: int = 0
var _active_level: Dictionary = {}
var _last_win_stitches: Dictionary = {}
var _is_daily: bool = false

var _title_lbl: Label
var _prog_lbl: Label
var _status_lbl: Label
var _tip_banner: PanelContainer
var _tip_lbl: Label
var _tip_ok_btn: Button
var _active_tip_key: String = ""
var _back_btn: CraftIconButton
var _hint_btn: CraftIconButton
var _reset_btn: CraftIconButton
var _settings_btn: CraftIconButton
var _undo_btn: CraftIconButton

var _play_split: BoxContainer
var _board: HoopBoard
var _tray_card: PanelContainer
var _bobbin_flow: HFlowContainer
var _bobbin_btns: Dictionary = {}
var _tray_vbox: VBoxContainer
var _action_row: HBoxContainer

var _win_overlay: ColorRect
var _win_kicker_lbl: Label
var _win_preview: MiniPreview
var _win_title: Label
var _win_lore: Label
var _win_metric_stitches_title: Label
var _win_metric_stitches: Label
var _win_metric_progress: Label
var _win_metric_progress_title: Label
var _win_next_btn: StitchedCtaButton
var _win_replay_btn: Button
var _win_gallery_btn: Button

var _reset_confirm_overlay: ColorRect
var _reset_confirm_title: Label
var _reset_confirm_body: Label
var _reset_cancel_btn: Button
var _reset_ok_btn: StitchedCtaButton

var _is_landscape_layout: bool = false

func setup(progress: ProgressStore, audio: StitchAudio) -> void:
	_progress = progress
	_audio = audio
	_build_ui()

func load_level(idx: int) -> void:
	_is_daily = false
	_current_idx = clampi(idx, 0, LevelCatalog.count() - 1)
	_load_level_dict(LevelCatalog.get_level(_current_idx))

func load_daily_level(date_key: String = "") -> void:
	_is_daily = true
	_load_level_dict(DailyStarGenerator.build_daily(date_key))

func _progress_key() -> String:
	if _active_level.is_empty():
		return ""
	if _is_daily:
		return "daily:" + String(_active_level.get("daily_key", ""))
	return str(int(_active_level.get("id", 0)))

func _save_mid_progress() -> void:
	if _progress == null or _active_level.is_empty():
		return
	var pkey := _progress_key()
	if pkey.is_empty():
		return
	var st := _board.export_in_progress_state()
	if st.is_empty():
		_progress.clear_in_progress(pkey)
	else:
		_progress.save_in_progress(pkey, st)

func _tr_or(key: String, fallback: String) -> String:
	var translated := tr(key)
	return fallback if translated == key else translated

func _level_subtitle(lvl: Dictionary) -> String:
	# Show a short plain-language rule hint only when a puzzle needs one (tutorials or special mechanics);
	# leave ordinary classic puzzles calm and blank until the player places a stitch.
	var lid := int(lvl.get("id", 0))
	if not _is_daily and (lid == 1 or lid == 2):
		return tr("UI_HINT_TUTORIAL_1") if lid == 1 else tr("UI_HINT_TUTORIAL_2")
	var has_var: bool = bool(lvl.get("has_variegated", false)) or String(lvl.get("mechanic", "")) == "variegated"
	var has_beads: bool = not lvl.get("beads", {}).is_empty()
	var has_cutwork: bool = not lvl.get("cutwork", {}).is_empty()
	var has_pins: bool = not lvl.get("pins", {}).is_empty()
	var has_contrast: bool = not lvl.get("contrast_beads", {}).is_empty()
	var has_chalk: bool = not lvl.get("chalk", {}).is_empty()
	var sym := String(lvl.get("symmetry", "none"))
	var has_fil: bool = not lvl.get("filigree", {}).is_empty()

	var hint_key := ""
	if has_cutwork and has_pins:
		hint_key = "UI_HINT_CUTWORK_PINS"
	elif has_contrast and has_chalk:
		hint_key = "UI_HINT_CONTRAST_CHALK"
	elif has_cutwork:
		hint_key = "UI_HINT_CUTWORK"
	elif has_pins:
		hint_key = "UI_HINT_PINS"
	elif has_contrast:
		hint_key = "UI_HINT_CONTRAST"
	elif has_chalk:
		hint_key = "UI_HINT_CHALK"
	elif has_var and has_beads:
		hint_key = "UI_HINT_VAR_BEADS"
	elif has_var and sym == "quad":
		hint_key = "UI_HINT_VAR_QUAD"
	elif has_var and sym == "mirror":
		hint_key = "UI_HINT_VAR_MIRROR"
	elif has_var:
		hint_key = "UI_HINT_VARIEGATED"
	elif has_beads:
		hint_key = "UI_HINT_BEADS"
	elif sym == "quad":
		hint_key = "UI_HINT_QUAD"
	elif sym == "mirror":
		hint_key = "UI_HINT_MIRROR"
	elif has_fil and (lid == 3 or int(lvl.get("num", 99)) == 1):
		hint_key = "UI_HINT_FILIGREE"
	if not hint_key.is_empty():
		return tr(hint_key)

	var real_clues := 0
	for cl: Variant in lvl.get("clue_strokes", []):
		if String(cl.get("axis", "")) != "knot":
			real_clues += 1
	if real_clues == 0 and int(lvl.get("difficulty", 1)) >= 3:
		return tr("UI_HINT_NO_CLUES")
	return ""

func _level_lore(lvl: Dictionary) -> String:
	if _is_daily and lvl.has("daily_region_idx"):
		return _tr_or("DAILY_LORE_%d" % int(lvl["daily_region_idx"]), String(lvl.get("lore", "")))
	var lid := int(lvl.get("id", 0))
	if lid > 0:
		return _tr_or("LVL_%d_LORE" % lid, String(lvl.get("lore", "")))
	return String(lvl.get("lore", ""))

func _hide_victory_overlay() -> void:
	if _win_overlay != null:
		_win_overlay.visible = false
	if _win_preview != null:
		_win_preview.set_shimmer(false)

func _load_level_dict(lvl: Dictionary, allow_resume: bool = true) -> void:
	_active_level = lvl
	_last_win_stitches.clear()
	_hide_victory_overlay()
	_hide_reset_confirm()
	_board.setup_services(_audio, _progress.haptics_enabled if _progress != null else true)
	_board.load_level(lvl)
	if _audio != null:
		var theme := "romania" if _is_daily else String(lvl.get("collection", "home"))
		_audio.set_bgm_theme(theme)

	if _is_daily:
		_title_lbl.text = "%s · %s" % [tr("UI_DAILY_STAR"), String(lvl["title"])]
	else:
		_title_lbl.text = "%02d · %s" % [int(lvl["num"]), lvl["title"]]

	var resumed := false
	if allow_resume and _progress != null:
		var saved_prog := _progress.get_in_progress(_progress_key())
		if not saved_prog.is_empty() and _board.restore_in_progress_state(saved_prog):
			resumed = true

	if resumed:
		_update_progress_pill(_board.count_locked_x(), lvl["cells"].size())
		_set_status(tr("UI_STATUS_RESUMED"), CraftStyle.COL_GOOD)
	else:
		_update_progress_pill(_board.count_locked_x(), lvl["cells"].size())
		_set_status(_level_subtitle(lvl), CraftStyle.COL_INK_SOFT)
	_refresh_mechanic_tip(lvl)
	_rebuild_bobbins(true)

func set_bottom_safe_inset(px: int) -> void:
	if _outer != null:
		_outer.add_theme_constant_override("margin_bottom", 14 + maxi(0, px))

func refresh_haptics() -> void:
	if _board != null and _progress != null:
		_board.setup_services(_audio, _progress.haptics_enabled if _progress != null else true)

func cancel_active_drag() -> void:
	if _board != null:
		_board.cancel_drag()

func is_victory_open() -> bool:
	return _win_overlay != null and _win_overlay.visible

func close_victory_to_gallery() -> void:
	_hide_victory_overlay()
	_emit_gallery()

func request_back() -> void:
	if _reset_confirm_overlay != null and _reset_confirm_overlay.visible:
		_hide_reset_confirm()
		return
	if _board != null:
		_board.cancel_pending_effects()
	_emit_gallery()

func refresh_locale() -> void:
	if _back_btn != null:
		_back_btn.tooltip_text = tr("UI_TOOLTIP_GALLERY")
	if _hint_btn != null:
		_hint_btn.tooltip_text = tr("UI_TOOLTIP_HINT")
	if _reset_btn != null:
		_reset_btn.set_label(tr("UI_RESTART"))
		_reset_btn.tooltip_text = tr("UI_TOOLTIP_RESET")
	if _undo_btn != null:
		_undo_btn.tooltip_text = tr("UI_TOOLTIP_UNDO")
	if _settings_btn != null:
		_settings_btn.configure("settings", 50, tr("UI_SETTINGS"))
	if _tip_ok_btn != null:
		_tip_ok_btn.text = tr("UI_GOT_IT")
	if _win_metric_stitches_title != null:
		_win_metric_stitches_title.text = tr("UI_LOCKED_X")
	if _win_replay_btn != null:
		_win_replay_btn.text = tr("UI_REPLAY")
	if _win_gallery_btn != null:
		_win_gallery_btn.text = tr("UI_GALLERY")
	if _reset_confirm_title != null:
		_reset_confirm_title.text = tr("UI_RESTART_TITLE")
		_reset_confirm_body.text = tr("UI_RESTART_BODY")
		_reset_cancel_btn.text = tr("UI_KEEP_STITCHING")
		_reset_ok_btn.text = tr("UI_RESTART")
	if not _active_level.is_empty():
		if _is_daily:
			_title_lbl.text = "%s · %s" % [tr("UI_DAILY_STAR"), String(_active_level["title"])]
		_update_progress_pill(_board.count_locked_x(), _active_level["cells"].size())
		if _board.placed_moves.is_empty():
			_set_status(_level_subtitle(_active_level), CraftStyle.COL_INK_SOFT)
		else:
			_set_status("", CraftStyle.COL_INK_SOFT)
		if _tip_banner.visible and not _active_tip_key.is_empty():
			_tip_lbl.text = tr("UI_TIP_%s" % _active_tip_key.to_upper())
		_rebuild_bobbins()
		if _win_overlay.visible:
			_refresh_victory_text()

func _build_ui() -> void:
	_outer = MarginContainer.new()
	_outer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_outer.add_theme_constant_override("margin_left", 16)
	_outer.add_theme_constant_override("margin_right", 16)
	_outer.add_theme_constant_override("margin_top", 12)
	_outer.add_theme_constant_override("margin_bottom", 14)
	add_child(_outer)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 10)
	_outer.add_child(root)

	# --- TOP HUD (Carved wooden disc buttons + Lora serif title) ---
	var hud := HBoxContainer.new()
	hud.add_theme_constant_override("separation", 10)
	root.add_child(hud)

	_back_btn = CraftIconButton.new()
	_back_btn.configure("back", 50, tr("UI_TOOLTIP_GALLERY"))
	_back_btn.pressed.connect(request_back)
	hud.add_child(_back_btn)

	var title_col := VBoxContainer.new()
	title_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_col.clip_contents = true
	title_col.alignment = BoxContainer.ALIGNMENT_CENTER
	title_col.add_theme_constant_override("separation", 1)
	hud.add_child(title_col)

	_title_lbl = Label.new()
	_title_lbl.text = "01 · Crimson Diamond"
	_title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_title_lbl.custom_minimum_size = Vector2(1, 0)
	_title_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	CraftStyle.apply_serif(_title_lbl, 25, CraftStyle.COL_INK)
	title_col.add_child(_title_lbl)

	_prog_lbl = Label.new()
	_prog_lbl.text = "0 / 9 Stitches"
	_prog_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_prog_lbl.custom_minimum_size = Vector2(1, 0)
	_prog_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	CraftStyle.apply_ui(_prog_lbl, 20, CraftStyle.COL_INK_SOFT, true)
	title_col.add_child(_prog_lbl)

	_hint_btn = CraftIconButton.new()
	_hint_btn.configure("hint", 50, tr("UI_TOOLTIP_HINT"))
	_hint_btn.pressed.connect(_on_hint_pressed)
	hud.add_child(_hint_btn)

	_settings_btn = CraftIconButton.new()
	_settings_btn.configure("settings", 50, tr("UI_SETTINGS"))
	_settings_btn.pressed.connect(func() -> void: settings_requested.emit())
	hud.add_child(_settings_btn)

	# Fixed-height top hint/status slot (below HUD, above hoop so hands never cover feedback and hoop never shifts!)
	var status_slot := Control.new()
	status_slot.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status_slot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	status_slot.custom_minimum_size = Vector2(1, 68)
	status_slot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(status_slot)

	_status_lbl = Label.new()
	_status_lbl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_status_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_status_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_status_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status_lbl.clip_text = true
	_status_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	CraftStyle.apply_ui(_status_lbl, 21, CraftStyle.COL_INK_SOFT, true)
	status_slot.add_child(_status_lbl)

	# --- MAIN PLAYFIELD (Single adaptive BoxContainer: Portrait vertical <-> Landscape horizontal) ---
	_play_split = BoxContainer.new()
	_play_split.vertical = true
	_play_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_play_split.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_play_split.add_theme_constant_override("separation", 10)
	root.add_child(_play_split)

	_board = HoopBoard.new()
	_board.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_board.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_board.stroke_placed.connect(_on_stroke_placed)
	_board.stroke_unpicked.connect(_on_stroke_unpicked)
	_board.stroke_rejected.connect(_on_stroke_rejected)
	_board.level_completed.connect(_on_level_completed)
	_play_split.add_child(_board)

	# Thread Tray (Open maple desk in Portrait / Framed Linen Tray Card in Landscape Tablets)
	_tray_card = PanelContainer.new()
	_tray_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tray_card.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	_play_split.add_child(_tray_card)

	_tray_vbox = VBoxContainer.new()
	_tray_vbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tray_vbox.add_theme_constant_override("separation", 8)
	_tray_card.add_child(_tray_vbox)

	_bobbin_flow = HFlowContainer.new()
	_bobbin_flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bobbin_flow.alignment = FlowContainer.ALIGNMENT_CENTER
	_bobbin_flow.add_theme_constant_override("h_separation", 8)
	_bobbin_flow.add_theme_constant_override("v_separation", 8)
	_tray_vbox.add_child(_bobbin_flow)

	# Generous visual & physical separation between frequent bobbin taps and Undo / Restart
	var dock_sep := MarginContainer.new()
	dock_sep.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dock_sep.add_theme_constant_override("margin_top", 10)
	dock_sep.add_theme_constant_override("margin_bottom", 4)
	dock_sep.add_theme_constant_override("margin_left", 24)
	dock_sep.add_theme_constant_override("margin_right", 24)
	_tray_vbox.add_child(dock_sep)
	var trim := StitchTrim.new()
	trim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dock_sep.add_child(trim)

	# Clear, labeled thumb-zone action bar (Undo + Restart side by side in both Portrait and Landscape)
	_action_row = HBoxContainer.new()
	_action_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_action_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_action_row.add_theme_constant_override("separation", 14)
	_tray_vbox.add_child(_action_row)

	_undo_btn = CraftIconButton.new()
	_undo_btn.configure_pill("undo", tr("UI_UNDO"), 52, tr("UI_TOOLTIP_UNDO"))
	_undo_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_undo_btn.pressed.connect(_on_undo_pressed)
	_action_row.add_child(_undo_btn)

	_reset_btn = CraftIconButton.new()
	_reset_btn.configure_pill("reset", tr("UI_RESTART"), 52, tr("UI_TOOLTIP_RESET"))
	_reset_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_reset_btn.pressed.connect(_on_reset_pressed)
	_action_row.add_child(_reset_btn)

	# --- FLOATING FIRST-TIME MECHANIC TIP RIBBON (overlays below HUD so the hoop NEVER shifts!) ---
	_tip_banner = PanelContainer.new()
	_tip_banner.visible = false
	_tip_banner.anchor_left = 0.0
	_tip_banner.anchor_right = 1.0
	_tip_banner.anchor_top = 0.0
	_tip_banner.anchor_bottom = 0.0
	_tip_banner.offset_left = 16.0
	_tip_banner.offset_right = -16.0
	_tip_banner.offset_top = 74.0
	_tip_banner.mouse_filter = Control.MOUSE_FILTER_STOP
	_tip_banner.add_theme_stylebox_override("panel", CraftStyle.make_panel(Color("#FCF5E6"), CraftStyle.COL_GOLD, 16, 2, 6, 0.22, 14, 8))
	add_child(_tip_banner)

	var tip_row := HBoxContainer.new()
	tip_row.add_theme_constant_override("separation", 10)
	tip_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_tip_banner.add_child(tip_row)

	_tip_lbl = Label.new()
	_tip_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tip_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	CraftStyle.apply_ui(_tip_lbl, 21, CraftStyle.COL_INK, true)
	tip_row.add_child(_tip_lbl)

	_tip_ok_btn = Button.new()
	_tip_ok_btn.text = tr("UI_GOT_IT")
	_tip_ok_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	CraftStyle.style_secondary_btn(_tip_ok_btn, 50, 20)
	_tip_ok_btn.custom_minimum_size = Vector2(104, 50)
	_tip_ok_btn.pressed.connect(_dismiss_tip)
	tip_row.add_child(_tip_ok_btn)

	_build_victory_overlay()

func _build_victory_overlay() -> void:
	_win_overlay = ColorRect.new()
	_win_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_win_overlay.color = CraftStyle.COL_SCRIM
	_win_overlay.visible = false
	add_child(_win_overlay)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_win_overlay.add_child(center)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(436, 0)
	CraftStyle.style_card_surface(card, 26, 22)
	center.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	card.add_child(vb)

	_win_kicker_lbl = Label.new()
	_win_kicker_lbl.text = tr("UI_PATTERN_COMPLETE")
	_win_kicker_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_ui(_win_kicker_lbl, 20, CraftStyle.COL_GOLD_TEXT, true)
	vb.add_child(_win_kicker_lbl)

	_win_title = Label.new()
	_win_title.text = "Rombul"
	_win_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_serif(_win_title, 32, CraftStyle.COL_INK)
	vb.add_child(_win_title)

	var win_trim_c := CenterContainer.new()
	vb.add_child(win_trim_c)
	var win_trim := StitchTrim.new()
	win_trim.configure(CraftStyle.COL_CRIMSON, 5, "flourish", CraftStyle.COL_GOLD)
	win_trim_c.add_child(win_trim)

	_win_lore = Label.new()
	_win_lore.text = ""
	_win_lore.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_win_lore.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	CraftStyle.apply_ui(_win_lore, 22, CraftStyle.COL_INK_SOFT, false)
	vb.add_child(_win_lore)

	var prev_center := CenterContainer.new()
	vb.add_child(prev_center)

	_win_preview = MiniPreview.new()
	_win_preview.custom_minimum_size = Vector2(156, 156)
	prev_center.add_child(_win_preview)

	var metrics := HBoxContainer.new()
	metrics.add_theme_constant_override("separation", 10)
	vb.add_child(metrics)

	var st_pair := _add_metric_tile_with_label(metrics, tr("UI_LOCKED_X"), "9")
	_win_metric_stitches_title = st_pair["title"]
	_win_metric_stitches = st_pair["val"]
	var prog_pair := _add_metric_tile_with_label(metrics, tr("UI_GALLERY").to_upper(), "1 / 30")
	_win_metric_progress_title = prog_pair["title"]
	_win_metric_progress = prog_pair["val"]

	_win_next_btn = StitchedCtaButton.new()
	_win_next_btn.text = tr("UI_NEXT_PATTERN")
	_win_next_btn.pressed.connect(func() -> void:
		if not _is_daily:
			var next_idx := LevelCatalog.next_index_in_collection(_current_idx)
			if next_idx >= 0:
				load_level(next_idx)
				return
		_hide_victory_overlay()
		_emit_gallery()
	)
	vb.add_child(_win_next_btn)

	var sec_row := HBoxContainer.new()
	sec_row.add_theme_constant_override("separation", 10)
	vb.add_child(sec_row)

	_win_replay_btn = Button.new()
	_win_replay_btn.text = tr("UI_REPLAY")
	_win_replay_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	CraftStyle.style_secondary_btn(_win_replay_btn, 50, 20)
	_win_replay_btn.pressed.connect(func() -> void:
		if _progress != null:
			_progress.clear_in_progress(_progress_key())
		_load_level_dict(_active_level, false)
	)
	sec_row.add_child(_win_replay_btn)

	_win_gallery_btn = Button.new()
	_win_gallery_btn.text = tr("UI_GALLERY")
	_win_gallery_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	CraftStyle.style_secondary_btn(_win_gallery_btn, 50, 20)
	_win_gallery_btn.pressed.connect(func() -> void:
		_hide_victory_overlay()
		_emit_gallery()
	)
	sec_row.add_child(_win_gallery_btn)
	_build_reset_confirm_overlay()

func _build_reset_confirm_overlay() -> void:
	_reset_confirm_overlay = ColorRect.new()
	_reset_confirm_overlay.color = Color(0.14, 0.08, 0.04, 0.62)
	_reset_confirm_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_reset_confirm_overlay.visible = false
	_reset_confirm_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_reset_confirm_overlay)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_reset_confirm_overlay.add_child(center)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(360, 0)
	card.add_theme_stylebox_override("panel", CraftStyle.make_panel(CraftStyle.COL_LINEN, CraftStyle.COL_GOLD, 24, 2, 16, 0.30, 24, 22))
	center.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	card.add_child(vb)

	_reset_confirm_title = Label.new()
	_reset_confirm_title.text = tr("UI_RESTART_TITLE")
	_reset_confirm_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_serif(_reset_confirm_title, 26, CraftStyle.COL_INK)
	vb.add_child(_reset_confirm_title)

	var divider := StitchTrim.new()
	divider.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(divider)

	_reset_confirm_body = Label.new()
	_reset_confirm_body.text = tr("UI_RESTART_BODY")
	_reset_confirm_body.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_reset_confirm_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_reset_confirm_body.custom_minimum_size = Vector2(280, 0)
	CraftStyle.apply_ui(_reset_confirm_body, 20, CraftStyle.COL_INK_SOFT, true)
	vb.add_child(_reset_confirm_body)

	var btn_row := HBoxContainer.new()
	btn_row.add_theme_constant_override("separation", 12)
	vb.add_child(btn_row)

	_reset_cancel_btn = Button.new()
	_reset_cancel_btn.text = tr("UI_KEEP_STITCHING")
	_reset_cancel_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_reset_cancel_btn.custom_minimum_size = Vector2(1, 52)
	_reset_cancel_btn.clip_text = true
	_reset_cancel_btn.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	CraftStyle.style_secondary_btn(_reset_cancel_btn, 52, 20, 12)
	_reset_cancel_btn.pressed.connect(func() -> void:
		if _audio:
			_audio.play_ui_tap()
		_hide_reset_confirm()
	)
	btn_row.add_child(_reset_cancel_btn)

	_reset_ok_btn = StitchedCtaButton.new()
	_reset_ok_btn.text = tr("UI_RESTART")
	_reset_ok_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_reset_ok_btn.custom_minimum_size = Vector2(1, 52)
	_reset_ok_btn.clip_text = true
	_reset_ok_btn.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	CraftStyle.style_hero_cta(_reset_ok_btn, 52)
	_reset_ok_btn.pressed.connect(_confirm_reset)
	btn_row.add_child(_reset_ok_btn)

func _hide_reset_confirm() -> void:
	if _reset_confirm_overlay != null:
		_reset_confirm_overlay.visible = false

func _emit_gallery() -> void:
	if _is_daily or _active_level.is_empty():
		gallery_requested.emit("")
	else:
		gallery_requested.emit(String(_active_level.get("collection", "romania")))

func _add_metric_tile_with_label(parent: HBoxContainer, label_txt: String, val_txt: String) -> Dictionary:
	var tile := PanelContainer.new()
	tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tile.add_theme_stylebox_override("panel", CraftStyle.make_panel(CraftStyle.COL_MAPLE, Color("#C8A776"), 16, 1, 0, 0.0, 12, 10))
	parent.add_child(tile)

	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 2)
	tile.add_child(vb)

	var lbl := Label.new()
	lbl.text = label_txt
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_ui(lbl, 20, CraftStyle.COL_INK_SOFT, true)
	vb.add_child(lbl)

	var val := Label.new()
	val.text = val_txt
	val.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_serif(val, 28, CraftStyle.COL_INK)
	vb.add_child(val)
	return {"title": lbl, "val": val}

func _rebuild_bobbins(force_recreate: bool = false) -> void:
	if _board.level.is_empty():
		return
	var groups: Array = _board.level["bobbin_groups"]
	var need_recreate := force_recreate or _bobbin_btns.size() != groups.size()
	if not need_recreate:
		for g: Variant in groups:
			var bkey: String = g["key"]
			if not _bobbin_btns.has(bkey) or not is_instance_valid(_bobbin_btns[bkey]):
				need_recreate = true
				break
	if need_recreate:
		for child in _bobbin_flow.get_children():
			child.queue_free()
		_bobbin_btns.clear()
		for g: Variant in groups:
			var bkey: String = g["key"]
			var left: int = int(_board.remaining.get(bkey, 0))
			var b := BobbinButton.new()
			b.configure(bkey, String(g["color"]), int(g["len"]), left, _board.selected_key == bkey)
			b.pressed.connect(func() -> void:
				_board.set_selected_bobbin(bkey)
				if _audio:
					_audio.play_bobbin()
				_rebuild_bobbins()
			)
			_bobbin_flow.add_child(b)
			_bobbin_btns[bkey] = b
	else:
		for g: Variant in groups:
			var bkey: String = g["key"]
			var left: int = int(_board.remaining.get(bkey, 0))
			var b: BobbinButton = _bobbin_btns[bkey]
			b.configure(bkey, String(g["color"]), int(g["len"]), left, _board.selected_key == bkey)
	var can_u := _board.can_undo()
	_undo_btn.disabled = not can_u
	_undo_btn.set_badge("1" if can_u else "")
	if can_u or _board.placed_moves.is_empty():
		_undo_btn.set_label(tr("UI_UNDO"))
	else:
		_undo_btn.set_label(tr("UI_UNDO_USED"))
	if _hint_btn != null:
		_hint_btn.set_badge(str(_board.hints_remaining))
		_hint_btn.disabled = _board.won or _board.hints_remaining <= 0

func _update_progress_pill(locked: int, total: int) -> void:
	var mech := String(_active_level.get("mechanic", "classic"))
	var sym := String(_active_level.get("symmetry", "none"))
	var diff_tier := int(_active_level.get("difficulty", 1))
	var diff_txt := tr(LevelCatalog.difficulty_key(diff_tier))
	var suffix := " · %s" % diff_txt
	var has_cutwork: bool = not _active_level.get("cutwork", {}).is_empty()
	var has_pins: bool = not _active_level.get("pins", {}).is_empty()
	var has_contrast: bool = not _active_level.get("contrast_beads", {}).is_empty()
	var has_chalk: bool = not _active_level.get("chalk", {}).is_empty()
	if has_cutwork:
		suffix += " · %s" % tr("UI_BADGE_CUTWORK").capitalize()
	elif has_pins:
		suffix += " · %s" % tr("UI_BADGE_PINS").capitalize()
	elif has_contrast:
		suffix += " · %s" % tr("UI_BADGE_CONTRAST").capitalize()
	elif has_chalk:
		suffix += " · %s" % tr("UI_BADGE_CHALK").capitalize()
	elif mech == "variegated" or bool(_active_level.get("has_variegated", false)):
		suffix += " · %s" % tr("UI_BADGE_VARIEGATED").capitalize()
		if sym == "quad":
			suffix += " · 4x"
		elif sym == "mirror":
			suffix += " · 2x"
	elif mech == "beads":
		suffix += " · %s" % tr("UI_BADGE_BEADS").capitalize()
	elif sym == "quad":
		suffix += " · 4x"
	elif sym == "mirror" or mech == "mirror":
		suffix += " · 2x"
	var vp_w := size.x if size.x > 0.0 else get_viewport_rect().size.x
	if vp_w > 0.0 and vp_w < 640.0:
		_prog_lbl.text = "%d/%d%s" % [locked, total, suffix]
	else:
		_prog_lbl.text = tr("UI_STITCHES_HUD") % [locked, total, suffix]

func _set_status(msg: String, col: Color) -> void:
	_status_lbl.text = msg
	_status_lbl.add_theme_color_override("font_color", col)

func _persist_win_immediately() -> void:
	_last_win_stitches = _board.export_player_stitches()
	if _progress == null or _active_level.is_empty():
		return
	var pkey := _progress_key()
	var fp := LevelCatalog.level_fingerprint(_active_level)
	if _is_daily:
		_progress.complete_daily(String(_active_level.get("daily_key", "")), _last_win_stitches, pkey, fp)
	else:
		_progress.complete_level(int(_active_level.get("id", 0)), _last_win_stitches, pkey, fp)

func _on_stroke_placed(_bkey: String, lock_count: int, total_locked: int, total_cells: int) -> void:
	_update_progress_pill(total_locked, total_cells)
	if lock_count > 0:
		if not _active_tip_key.is_empty():
			_dismiss_tip()
		var lmsg := tr("UI_STATUS_LOCKED_ONE") if lock_count == 1 else tr("UI_STATUS_LOCKED_MANY") % lock_count
		_set_status(lmsg, CraftStyle.COL_GOOD)
	else:
		_set_status(tr("UI_STATUS_HALF"), CraftStyle.COL_INK_SOFT)
	_rebuild_bobbins()
	if _board.won:
		_persist_win_immediately()
	else:
		_save_mid_progress()

func _refresh_mechanic_tip(lvl: Dictionary) -> void:
	_active_tip_key = ""
	_tip_banner.visible = false
	if _progress == null:
		return
	var sym := String(lvl.get("symmetry", "none"))
	var mech := String(lvl.get("mechanic", "classic"))
	var has_fil: bool = not lvl.get("filigree", {}).is_empty()
	var has_variegated := bool(lvl.get("has_variegated", false)) or mech == "variegated"
	var has_cutwork: bool = not lvl.get("cutwork", {}).is_empty()
	var has_pins: bool = not lvl.get("pins", {}).is_empty()
	var has_contrast: bool = not lvl.get("contrast_beads", {}).is_empty()
	var has_chalk: bool = not lvl.get("chalk", {}).is_empty()
	var key := ""
	var text := ""
	if has_cutwork and not _progress.has_seen_tip("cutwork"):
		key = "cutwork"
		text = tr("UI_TIP_CUTWORK")
	elif has_pins and not _progress.has_seen_tip("pins"):
		key = "pins"
		text = tr("UI_TIP_PINS")
	elif has_contrast and not _progress.has_seen_tip("contrast"):
		key = "contrast"
		text = tr("UI_TIP_CONTRAST")
	elif has_chalk and not _progress.has_seen_tip("chalk"):
		key = "chalk"
		text = tr("UI_TIP_CHALK")
	elif has_variegated and not _progress.has_seen_tip("variegated"):
		key = "variegated"
		text = tr("UI_TIP_VARIEGATED")
	elif sym == "quad" and not _progress.has_seen_tip("quad"):
		key = "quad"
		text = tr("UI_TIP_QUAD")
	elif sym == "mirror" and not _progress.has_seen_tip("mirror"):
		key = "mirror"
		text = tr("UI_TIP_MIRROR")
	elif mech == "beads" and not _progress.has_seen_tip("beads"):
		key = "beads"
		text = tr("UI_TIP_BEADS")
	elif has_fil and not _progress.has_seen_tip("filigree"):
		key = "filigree"
		text = tr("UI_TIP_FILIGREE")
	elif int(lvl.get("id", 0)) == 1 and not _progress.has_seen_tip("classic"):
		key = "classic"
		text = tr("UI_TIP_CLASSIC")

	if not key.is_empty():
		_active_tip_key = key
		_tip_lbl.text = text
		_tip_banner.visible = true

func _dismiss_tip() -> void:
	if not _active_tip_key.is_empty() and _progress != null:
		_progress.mark_tip_seen(_active_tip_key)
	_active_tip_key = ""
	_tip_banner.visible = false

func _on_stroke_unpicked(_bkey: String, total_locked: int, total_cells: int) -> void:
	_update_progress_pill(total_locked, total_cells)
	_set_status(tr("UI_STATUS_UNDID"), CraftStyle.COL_INK_SOFT)
	_rebuild_bobbins()
	_save_mid_progress()

func _on_stroke_rejected(reason: String) -> void:
	_set_status(reason, CraftStyle.COL_BAD)
	if reason == tr("UI_ERR_UNDO_LIMIT") and _reset_btn != null:
		_reset_btn.pulse_attention()

func _on_reset_pressed() -> void:
	if _audio:
		_audio.play_ui_tap()
	if _board == null or _board.placed_moves.is_empty():
		return
	if _reset_confirm_overlay != null:
		_reset_confirm_overlay.visible = true

func _confirm_reset() -> void:
	if _audio:
		_audio.play_ui_tap()
	_hide_reset_confirm()
	if _progress != null:
		_progress.clear_in_progress(_progress_key())
	_load_level_dict(_active_level, false)

func _refresh_victory_text() -> void:
	if _active_level.is_empty():
		return
	var lvl := _active_level
	_win_title.text = String(lvl["title"])
	var lore_txt := _level_lore(lvl)
	_win_lore.text = lore_txt
	_win_lore.visible = not lore_txt.is_empty()
	if _is_daily:
		_win_kicker_lbl.text = tr("UI_PATTERN_COMPLETE")
		_win_kicker_lbl.add_theme_color_override("font_color", CraftStyle.COL_GOLD_TEXT)
		_win_metric_progress_title.text = tr("UI_WORLD")
		var solved_all := _progress.solved_count() if _progress != null else 0
		_win_metric_progress.text = "%d / %d" % [solved_all, LevelCatalog.count()]
		_win_next_btn.text = tr("UI_WORLD_COLLECTIONS_CTA")
	else:
		var cid := String(lvl.get("collection", "romania"))
		var col := LevelCatalog.get_collection(cid)
		var col_total := LevelCatalog.get_collection_levels(cid).size()
		var col_solved := _progress.solved_count_for_collection(cid) if _progress != null else 0
		var col_done := col_total > 0 and col_solved >= col_total
		if col_done:
			_win_kicker_lbl.text = tr("UI_COLLECTION_COMPLETE")
			_win_kicker_lbl.add_theme_color_override("font_color", CraftStyle.COL_GOOD)
		else:
			_win_kicker_lbl.text = tr("UI_PATTERN_COMPLETE")
			_win_kicker_lbl.add_theme_color_override("font_color", CraftStyle.COL_GOLD_TEXT)
		var cname := _tr_or("COL_%s_NAME" % cid, String(col["name"]))
		_win_metric_progress_title.text = cname.to_upper()
		_win_metric_progress.text = "%d / %d" % [col_solved, col_total]
		var has_next := LevelCatalog.next_index_in_collection(_current_idx) >= 0
		_win_next_btn.text = tr("UI_NEXT_PATTERN") if has_next else tr("UI_VIEW_COLLECTION")

func _on_level_completed(_level_id: int, total_cells: int) -> void:
	if not is_visible_in_tree():
		return
	if _last_win_stitches.is_empty():
		_persist_win_immediately()
	_win_preview.configure(_active_level, true, true, true, _last_win_stitches)
	_win_metric_stitches.text = str(total_cells)
	_refresh_victory_text()
	_win_overlay.visible = true

func _on_undo_pressed() -> void:
	_board.undo_last()

func _on_hint_pressed() -> void:
	var res: Dictionary = _board.apply_hint()
	var msg := String(res.get("message", ""))
	if not msg.is_empty():
		var ok := bool(res.get("ok", false))
		_set_status(msg, CraftStyle.COL_GOOD if ok else CraftStyle.COL_BAD)
		_rebuild_bobbins()

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _play_split != null:
		_update_orientation_layout()
		if not _active_level.is_empty() and _board != null:
			_update_progress_pill(_board.count_locked_x(), _active_level["cells"].size())

func _update_orientation_layout() -> void:
	var want_landscape := size.x > size.y * 1.08 and size.x >= 720.0
	if want_landscape == _is_landscape_layout:
		return
	_is_landscape_layout = want_landscape

	_play_split.vertical = not want_landscape
	_play_split.add_theme_constant_override("separation", 16 if want_landscape else 10)

	if want_landscape:
		_tray_card.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		_tray_card.custom_minimum_size = Vector2(368, 0)
		_tray_card.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		CraftStyle.style_card_surface(_tray_card, 22, 14)
	else:
		_tray_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_tray_card.custom_minimum_size = Vector2(0, 0)
		_tray_card.size_flags_vertical = Control.SIZE_SHRINK_END
		_tray_card.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
