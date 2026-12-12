class_name Main
extends Control

## Root scene controller for Half-Stitch.
## Renders the edge-to-edge stylized maple desk, applies mobile safe-area insets,
## and coordinates TitleView, CollectionsView (World Shelf), GalleryView (Country Book), and PlayView.

var progress: ProgressStore
var audio: StitchAudio
var title_view: TitleView
var collections_view: CollectionsView
var gallery_view: GalleryView
var play_view: PlayView
var settings_modal: SettingsModal

var _safe_margin: MarginContainer
var _warmth: WarmthOverlay
var _reveal_tween: Tween = null
var _app_paused: bool = false

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	get_tree().set_auto_accept_quit(false)
	get_tree().set_quit_on_go_back(false)

	progress = ProgressStore.new()
	progress.load_data()
	if not progress.locale_override.is_empty():
		TranslationServer.set_locale(progress.locale_override)

	audio = StitchAudio.new()
	audio.enabled = progress.sound_enabled
	audio.music_enabled = progress.music_enabled
	add_child(audio)

	var bg := TextureRect.new()
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.texture = FlossAtlas.get_oak_table()
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	add_child(bg)

	_warmth = WarmthOverlay.new()
	add_child(_warmth)

	_safe_margin = MarginContainer.new()
	_safe_margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_safe_margin)

	title_view = TitleView.new()
	title_view.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	title_view.setup(progress)
	title_view.play_requested.connect(show_play)
	title_view.daily_requested.connect(show_daily)
	title_view.gallery_requested.connect(show_collections)
	title_view.settings_requested.connect(_open_settings)
	_safe_margin.add_child(title_view)

	collections_view = CollectionsView.new()
	collections_view.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	collections_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	collections_view.setup(progress)
	collections_view.back_requested.connect(show_title)
	collections_view.collection_selected.connect(show_gallery)
	collections_view.daily_selected.connect(show_daily)
	_safe_margin.add_child(collections_view)

	gallery_view = GalleryView.new()
	gallery_view.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gallery_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	gallery_view.setup(progress)
	gallery_view.back_requested.connect(show_collections)
	gallery_view.level_selected.connect(show_play)
	_safe_margin.add_child(gallery_view)

	play_view = PlayView.new()
	play_view.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	play_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	play_view.setup(progress, audio)
	play_view.gallery_requested.connect(_on_play_gallery_requested)
	play_view.settings_requested.connect(_open_settings)
	_safe_margin.add_child(play_view)

	settings_modal = SettingsModal.new()
	settings_modal.setup(progress)
	settings_modal.music_toggled.connect(func(on: bool) -> void:
		audio.play_ui_tap()
		audio.set_music_enabled(on)
	)
	settings_modal.sfx_toggled.connect(func(on: bool) -> void:
		audio.enabled = on
		if on:
			audio.play_ui_tap()
	)
	settings_modal.haptics_toggled.connect(func(_on: bool) -> void:
		audio.play_ui_tap()
		play_view.refresh_haptics()
	)
	settings_modal.language_changed.connect(func(_code: String) -> void:
		audio.play_ui_tap()
		_refresh_all_locales()
	)
	settings_modal.closed.connect(func() -> void:
		audio.play_ui_tap()
		_update_warmth_state()
	)
	add_child(settings_modal)

	_apply_safe_area()
	call_deferred("_apply_safe_area")
	show_title()

func _update_warmth_state() -> void:
	if _warmth == null:
		return
	var pause_bg := _app_paused or (settings_modal != null and settings_modal.visible) or (play_view != null and play_view.visible)
	_warmth.set_paused(pause_bg)

func _reveal_view(target: Control) -> void:
	for v: Variant in [title_view, collections_view, gallery_view, play_view]:
		v.visible = (v == target)
	_update_warmth_state()
	if _reveal_tween != null and _reveal_tween.is_valid():
		_reveal_tween.kill()
	target.modulate = Color(1.0, 1.0, 1.0, 0.0)
	_reveal_tween = create_tween()
	_reveal_tween.tween_property(target, "modulate:a", 1.0, 0.16).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)

func show_title() -> void:
	_reveal_view(title_view)
	title_view.refresh()
	if audio != null:
		audio.set_bgm_theme("home")

func show_collections() -> void:
	audio.play_ui_tap()
	_reveal_view(collections_view)
	collections_view.refresh()
	audio.set_bgm_theme("home")

func show_gallery(col_id: String = "") -> void:
	audio.play_ui_tap()
	_reveal_view(gallery_view)
	if not col_id.is_empty():
		gallery_view.set_collection(col_id)
	else:
		gallery_view.refresh()
	audio.set_bgm_theme(gallery_view.get_collection_id())

func show_play(level_idx: int) -> void:
	audio.play_ui_tap()
	_reveal_view(play_view)
	play_view.load_level(level_idx)

func show_daily() -> void:
	audio.play_ui_tap()
	_reveal_view(play_view)
	play_view.load_daily_level()

func _on_play_gallery_requested(col_id: String) -> void:
	if col_id.is_empty():
		show_collections()
	else:
		show_gallery(col_id)

func _open_settings() -> void:
	audio.play_ui_tap()
	if play_view != null:
		play_view.cancel_active_drag()
	settings_modal.open_modal()
	_update_warmth_state()

func _refresh_all_locales() -> void:
	title_view.refresh_locale()
	collections_view.refresh_locale()
	gallery_view.refresh_locale()
	play_view.refresh_locale()
	if settings_modal != null:
		settings_modal.refresh()

func handle_back_action(allow_quit: bool = true) -> String:
	if settings_modal != null and settings_modal.visible:
		settings_modal.close_modal()
		return "close_settings"
	if play_view != null and play_view.visible:
		if play_view.is_victory_open():
			play_view.close_victory_to_gallery()
			return "victory_to_gallery"
		play_view.request_back()
		return "play_to_gallery"
	if gallery_view != null and gallery_view.visible:
		show_collections()
		return "gallery_to_collections"
	if collections_view != null and collections_view.visible:
		show_title()
		return "collections_to_title"
	if allow_quit and not OS.has_feature("ios"):
		if progress != null:
			progress.save_data()
		get_tree().quit()
	return "quit"

func _input(event: InputEvent) -> void:
	# Safety net for iOS system overlays / TestFlight sheets: if an active touch/click arrives
	# while _app_paused was left true by a mismatched FOCUS_OUT, immediately restore audio & state.
	if _app_paused:
		var is_press := (event is InputEventScreenTouch and (event as InputEventScreenTouch).pressed)
		is_press = is_press or (event is InputEventMouseButton and (event as InputEventMouseButton).pressed)
		if is_press:
			_app_paused = false
			if audio != null:
				audio.set_app_paused(false)
			_update_warmth_state()

func _notification(what: int) -> void:
	match what:
		NOTIFICATION_RESIZED:
			if _safe_margin != null:
				_apply_safe_area()
		NOTIFICATION_WM_GO_BACK_REQUEST:
			handle_back_action(true)
		NOTIFICATION_WM_CLOSE_REQUEST:
			if progress != null:
				progress.save_data()
			get_tree().quit()
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT:
			_app_paused = true
			if audio != null:
				audio.set_app_paused(true)
			if play_view != null:
				play_view.cancel_active_drag()
			if what == NOTIFICATION_APPLICATION_PAUSED and progress != null:
				progress.save_data()
			_update_warmth_state()
		NOTIFICATION_APPLICATION_RESUMED, NOTIFICATION_APPLICATION_FOCUS_IN:
			_app_paused = false
			if audio != null:
				audio.set_app_paused(false)
			if _safe_margin != null:
				_apply_safe_area()
			_update_warmth_state()

func _apply_safe_area() -> void:
	if not OS.has_feature("mobile"):
		_safe_margin.add_theme_constant_override("margin_left", 0)
		_safe_margin.add_theme_constant_override("margin_top", 0)
		_safe_margin.add_theme_constant_override("margin_right", 0)
		_safe_margin.add_theme_constant_override("margin_bottom", 0)
		_apply_bottom_inset(0)
		return
	var vp_size := get_viewport_rect().size
	var win_size := Vector2(DisplayServer.window_get_size())
	if win_size.x <= 0.0 or win_size.y <= 0.0 or vp_size.x <= 0.0:
		return
	var safe := DisplayServer.get_display_safe_area()
	if safe.size.x <= 0 or safe.size.y <= 0:
		return
	var sx := vp_size.x / win_size.x
	var sy := vp_size.y / win_size.y
	var left_m := maxi(0, int(round(safe.position.x * sx)))
	var top_m := maxi(0, int(round(safe.position.y * sy)))
	var right_m := maxi(0, int(round((win_size.x - safe.end.x) * sx)))
	var bottom_m := maxi(0, int(round((win_size.y - safe.end.y) * sy)))
	# True edge-to-edge: keep bottom_margin=0 on root so ScrollContainers bleed to the bottom pixel;
	# pass bottom_m into each view for safe bottom spacers / dock clearance.
	_safe_margin.add_theme_constant_override("margin_left", left_m)
	_safe_margin.add_theme_constant_override("margin_top", top_m)
	_safe_margin.add_theme_constant_override("margin_right", right_m)
	_safe_margin.add_theme_constant_override("margin_bottom", 0)
	_apply_bottom_inset(bottom_m)

func _apply_bottom_inset(px: int) -> void:
	if title_view != null:
		title_view.set_bottom_safe_inset(px)
	if collections_view != null:
		collections_view.set_bottom_safe_inset(px)
	if gallery_view != null:
		gallery_view.set_bottom_safe_inset(px)
	if play_view != null:
		play_view.set_bottom_safe_inset(px)
