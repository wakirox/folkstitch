class_name GalleryView
extends Control

## Country Pattern Book Gallery displaying a single country's regional chapters & motifs
## with Lora Serif headings, Nunito labels, and carved wooden Back button (to World Collections).

signal back_requested()
signal level_selected(level_idx: int)

const CHAPTER_KEYS := {
	"Chapter I · Sibiu & Maramureș": "CH_Chapter_I_Sibiu_Maramures",
	"Chapter II · Moldova & Bucovina": "CH_Chapter_II_Moldova_Bucovina",
	"Chapter III · Oltenia & Vrancea": "CH_Chapter_III_Oltenia_Vrancea",
	"Chapter IV · Argeș & Muscel": "CH_Chapter_IV_Arges_Muscel",
	"Tsugaru · Kogin & Sashiko": "CH_Tsugaru_Indigo_Modoko",
	"Kyoto · Classical Wagara": "CH_Kyoto_Imperial_Crest",
	"Fjord & Valley · Bunad": "CH_Hardanger_Cutwork_Fjord",
	"Hardanger & Selbu · Stars": "CH_Selbu_Nordic_Stars",
	"Sierra Madre · Folk Craft": "CH_Sierra_Madre_Ojo_de_Dios",
	"Mazahua & Wixárika": "CH_Wixarika_Sacred_Mandalas",
	"Atlas · Amazigh & Fez": "CH_Atlas_Amazigh_Fez",
	"Medina · Zellij Stars": "CH_Medina_Zellij_Stars",
	"Master I · Split & Color Logic": "CH_Master_I_Split_Color_Logic",
	"Master II · Grandmaster Loom": "CH_Master_II_Grandmaster_Loom",
	"Master III · Variegated Floss": "CH_Master_III_Variegated_Floss",
	"Podillia · Red & Black": "CH_Podillia_Red_Black",
	"Carpathians · Hutsul Loom": "CH_Carpathians_Hutsul_Loom",
	"Sacred Valley · Chinchero": "CH_Sacred_Valley_Chinchero",
	"Lake Titicaca · Taquile": "CH_Lake_Titicaca_Taquile",
	"Cyclades · Aegean Blue": "CH_Cyclades_Aegean_Blue",
	"Epirus & Crete · Heritage": "CH_Epirus_Crete_Heritage",
	"Punjab · Phulkari Silk": "CH_Punjab_Phulkari_Silk",
	"Kutch · Suf & Bagh": "CH_Kutch_Suf_Bagh",
	"Venice · Reticella Lace": "CH_Venice_Reticella_Lace",
	"Sicily · Sfilato & Ajur": "CH_Sicily_Sfilato_Ajur",
	"Kalocsa · Pinned Borders": "CH_Kalocsa_Pinned_Borders",
	"Mezőkövesd · Matyó Silk": "CH_Mezokovesd_Matyo_Silk",
	"Highlands · Tartan Weave": "CH_Highlands_Tartan_Weave",
	"Isles · Clans & Loom": "CH_Isles_Clans_Loom",
	"Viana · Chalk Stencils": "CH_Viana_Chalk_Stencils",
	"Lisbon · Azulejo Tile": "CH_Lisbon_Azulejo_Tile",
}

var _progress: ProgressStore
var _collection_id: String = "romania"
var _back_btn: CraftIconButton
var _title_lbl: Label
var _subtitle_lbl: Label
var _tagline_lbl: Label
var _header_trim: StitchTrim
var _scroll: ScrollContainer
var _chapters_box: VBoxContainer
var _progress_lbl: Label
var _grids: Array[GridContainer] = []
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

func set_collection(col_id: String) -> void:
	var changed := col_id != _collection_id
	_collection_id = col_id
	refresh()
	if changed and _scroll != null:
		_scroll.scroll_vertical = 0

func get_collection_id() -> String:
	return _collection_id

func _build_ui() -> void:
	var outer := MarginContainer.new()
	outer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	outer.add_theme_constant_override("margin_left", 20)
	outer.add_theme_constant_override("margin_right", 20)
	outer.add_theme_constant_override("margin_top", 16)
	outer.add_theme_constant_override("margin_bottom", 0)
	add_child(outer)

	var vbox := VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 12)
	outer.add_child(vbox)

	# Top Header Bar
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 12)
	vbox.add_child(header)

	_back_btn = CraftIconButton.new()
	_back_btn.configure("back", 50, tr("UI_TOOLTIP_BACK_COLLECTIONS"))
	_back_btn.pressed.connect(func() -> void: back_requested.emit())
	header.add_child(_back_btn)

	var title_col := VBoxContainer.new()
	title_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_col.alignment = BoxContainer.ALIGNMENT_CENTER
	title_col.add_theme_constant_override("separation", 1)
	header.add_child(title_col)

	_title_lbl = Label.new()
	_title_lbl.text = "Romania"
	_title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_title_lbl.custom_minimum_size = Vector2(1, 0)
	_title_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	CraftStyle.apply_serif(_title_lbl, 30, CraftStyle.COL_INK)
	title_col.add_child(_title_lbl)

	_subtitle_lbl = Label.new()
	_subtitle_lbl.text = "Ia Românească"
	_subtitle_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_subtitle_lbl.custom_minimum_size = Vector2(1, 0)
	_subtitle_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	CraftStyle.apply_ui(_subtitle_lbl, 20, CraftStyle.COL_INK_SOFT, true)
	title_col.add_child(_subtitle_lbl)

	var pill := PanelContainer.new()
	CraftStyle.style_pill(pill)
	header.add_child(pill)

	_progress_lbl = Label.new()
	CraftStyle.apply_ui(_progress_lbl, 20, CraftStyle.COL_INK, true)
	pill.add_child(_progress_lbl)

	# Readable full-width collection description + subtle half-stitch flourish (never truncated!)
	var desc_row := HBoxContainer.new()
	desc_row.alignment = BoxContainer.ALIGNMENT_CENTER
	desc_row.add_theme_constant_override("separation", 10)
	vbox.add_child(desc_row)

	_header_trim = StitchTrim.new()
	_header_trim.configure(CraftStyle.COL_CRIMSON, 3, "diamond", CraftStyle.COL_GOLD)
	desc_row.add_child(_header_trim)

	_tagline_lbl = Label.new()
	_tagline_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tagline_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	CraftStyle.apply_ui(_tagline_lbl, 22, CraftStyle.COL_INK_SOFT, false)
	desc_row.add_child(_tagline_lbl)

	# Scrollable Chapters Container (touch/wheel scrollable, clean edge-to-edge without desktop scrollbar)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_scroll.scroll_deadzone = 12
	_scroll.follow_focus = false
	vbox.add_child(_scroll)

	_chapters_box = VBoxContainer.new()
	_chapters_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_chapters_box.add_theme_constant_override("separation", 18)
	_scroll.add_child(_chapters_box)

func refresh_locale() -> void:
	refresh()

func _tr_chapter(ch: String) -> String:
	var key := String(CHAPTER_KEYS.get(ch, ""))
	if key.is_empty():
		return ch
	var val := tr(key)
	return ch if val == key else val

func _col_tr(cid: String, suffix: String, fallback: String) -> String:
	var key := "COL_%s_%s" % [cid, suffix]
	var val := tr(key)
	return fallback if val == key else val

func refresh() -> void:
	if _progress == null:
		return
	if _back_btn != null:
		_back_btn.tooltip_text = tr("UI_TOOLTIP_BACK_COLLECTIONS")
	var col := LevelCatalog.get_collection(_collection_id)
	var lvls := LevelCatalog.get_collection_levels(_collection_id)
	var solved_in_col := _progress.solved_count_for_collection(_collection_id)

	_title_lbl.text = _col_tr(_collection_id, "NAME", String(col["name"]))
	_subtitle_lbl.text = _col_tr(_collection_id, "CRAFT", String(col["craft"]))
	_tagline_lbl.text = _col_tr(_collection_id, "TAG", String(col["tagline"]))
	_header_trim.configure(col["accent"], 3, "diamond", CraftStyle.COL_GOLD)
	_progress_lbl.text = "%d / %d" % [solved_in_col, lvls.size()]

	for child in _chapters_box.get_children():
		child.queue_free()
	_grids.clear()

	var chapter_order: Array[String] = []
	var by_chapter: Dictionary = {}
	for lvl in lvls:
		var ch := String(lvl["chapter"])
		if not by_chapter.has(ch):
			chapter_order.append(ch)
			by_chapter[ch] = []
		by_chapter[ch].append(lvl)

	var cols := _calc_columns()
	for ch in chapter_order:
		var ch_row := HBoxContainer.new()
		ch_row.alignment = BoxContainer.ALIGNMENT_CENTER
		ch_row.add_theme_constant_override("separation", 10)
		_chapters_box.add_child(ch_row)

		var ch_lbl := Label.new()
		ch_lbl.text = _tr_chapter(ch)
		ch_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ch_lbl.custom_minimum_size = Vector2(1, 0)
		ch_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ch_lbl.add_theme_constant_override("line_spacing", -2)
		CraftStyle.apply_serif(ch_lbl, 22, CraftStyle.COL_WALNUT_DARK)
		ch_row.add_child(ch_lbl)

		var has_beads := false
		var has_quad := false
		var has_mirror := false
		var has_variegated := false
		var has_cutwork := false
		var has_pins := false
		var has_contrast := false
		var has_chalk := false
		for item: Variant in by_chapter[ch]:
			var m := String(item["mechanic"])
			if not item.get("cutwork", {}).is_empty(): has_cutwork = true
			if not item.get("pins", {}).is_empty(): has_pins = true
			if not item.get("contrast_beads", {}).is_empty(): has_contrast = true
			if not item.get("chalk", {}).is_empty(): has_chalk = true
			if bool(item.get("has_variegated", false)) or m == "variegated": has_variegated = true
			if m == "beads": has_beads = true
			elif m == "quad": has_quad = true
			elif m == "mirror": has_mirror = true

		var badge_txt := ""
		if has_cutwork and not has_pins and not has_contrast and not has_chalk:
			badge_txt = tr("UI_BADGE_CUTWORK")
		elif has_pins and not has_cutwork and not has_contrast and not has_chalk:
			badge_txt = tr("UI_BADGE_PINS")
		elif has_contrast and not has_chalk and not has_cutwork and not has_pins:
			badge_txt = tr("UI_BADGE_CONTRAST")
		elif has_chalk and not has_contrast and not has_cutwork and not has_pins:
			badge_txt = tr("UI_BADGE_CHALK")
		elif has_variegated:
			badge_txt = tr("UI_BADGE_VARIEGATED")
		elif has_quad and has_mirror:
			badge_txt = tr("UI_BADGE_MIRROR_BOTH")
		elif has_quad:
			badge_txt = tr("UI_BADGE_QUAD")
		elif has_beads:
			badge_txt = tr("UI_BADGE_BEADS")
		elif has_mirror:
			badge_txt = tr("UI_BADGE_MIRROR")

		if not badge_txt.is_empty():
			var badge_panel := PanelContainer.new()
			badge_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
			badge_panel.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			CraftStyle.style_pill(badge_panel, Color(0.89, 0.62, 0.17, 0.22))
			ch_row.add_child(badge_panel)
			var blbl := Label.new()
			blbl.text = badge_txt
			CraftStyle.apply_ui(blbl, 20, CraftStyle.COL_WALNUT_DARK, true)
			badge_panel.add_child(blbl)

		var grid := GridContainer.new()
		grid.columns = cols
		grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		grid.add_theme_constant_override("h_separation", 14)
		grid.add_theme_constant_override("v_separation", 14)
		_chapters_box.add_child(grid)
		_grids.append(grid)

		for lvl: Variant in by_chapter[ch]:
			grid.add_child(_make_level_card(int(lvl["global_idx"]), lvl))

	# True edge-to-edge bottom safe-area spacer inside the scroll container
	_bottom_spacer = Control.new()
	_bottom_spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bottom_spacer.custom_minimum_size = Vector2(0, 24 + _bottom_inset)
	_chapters_box.add_child(_bottom_spacer)

func _make_level_card(global_idx: int, lvl: Dictionary) -> Button:
	var lid := int(lvl["id"])
	var solved := _progress.is_solved(lid)
	var idx_txt := "%02d" % int(lvl["num"])
	var btn := LinenCardButton.new()
	btn.configure_card(solved, CraftStyle.COL_GOOD if solved else CraftStyle.COL_GOLD, Vector2(150, 260), solved, idx_txt, true)
	btn.pressed.connect(func() -> void: level_selected.emit(global_idx))

	var pad := MarginContainer.new()
	pad.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	pad.clip_contents = true
	pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pad.add_theme_constant_override("margin_left", 18)
	pad.add_theme_constant_override("margin_right", 18)
	pad.add_theme_constant_override("margin_top", 12)
	pad.add_theme_constant_override("margin_bottom", 12)
	btn.add_child(pad)

	var inner := VBoxContainer.new()
	inner.clip_contents = true
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.alignment = BoxContainer.ALIGNMENT_CENTER
	inner.add_theme_constant_override("separation", 6)
	pad.add_child(inner)

	var prev_center := CenterContainer.new()
	prev_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.add_child(prev_center)

	var prev := MiniPreview.new()
	prev.custom_minimum_size = Vector2(108, 108)
	var saved_st := _progress.get_saved_stitches(lid, lvl) if solved else {}
	var in_prog := {} if solved else _progress.get_in_progress(str(lid))
	prev.configure(lvl, solved, true, false, saved_st, in_prog, false)
	prev_center.add_child(prev)

	var name_lbl := Label.new()
	name_lbl.text = String(lvl["title"])
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_lbl.custom_minimum_size = Vector2(1, 56)
	name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	name_lbl.max_lines_visible = 2
	name_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	name_lbl.add_theme_constant_override("line_spacing", -2)
	name_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	CraftStyle.apply_ui(name_lbl, 20, CraftStyle.COL_INK, true)
	inner.add_child(name_lbl)

	var diff_tier := int(lvl.get("difficulty", 1))
	var dstyle := CraftStyle.difficulty_style(diff_tier)
	var diff_center := CenterContainer.new()
	diff_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.add_child(diff_center)

	var diff_pill := PanelContainer.new()
	diff_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	diff_pill.add_theme_stylebox_override(
		"panel",
		CraftStyle.make_panel(dstyle["bg"], dstyle["border"], 99, 1, 0, 0.0, 14, 2)
	)
	diff_center.add_child(diff_pill)

	var diff_lbl := Label.new()
	diff_lbl.text = tr(String(dstyle["key"]))
	diff_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	diff_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	CraftStyle.apply_ui(diff_lbl, 20, dstyle["fg"], true)
	diff_pill.add_child(diff_lbl)

	return btn

func _calc_columns() -> int:
	if size.x >= 960.0:
		return 4
	if size.x >= 680.0:
		return 3
	return 2

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and not _grids.is_empty():
		var cols := _calc_columns()
		for g in _grids:
			g.columns = cols
