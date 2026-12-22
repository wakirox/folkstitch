extends SceneTree

## Fast headless per-issue regression & memory-soak test suite for Half-Stitch.
## Standing rule: every new bug or review finding MUST get a named test_reg_XX_* test here!
##
## Run headless in ~2 seconds:
##   godot --headless --path . --script res://tests/test_regressions.gd

var _passed: int = 0
var _failed: int = 0
var _main: Main = null


func _initialize() -> void:
	call_deferred("_run_suite")


func _check(cond: bool, msg: String) -> void:
	if not cond:
		_failed += 1
		printerr("  [FAIL] ", msg)


func _run_test(tname: String, fn: Callable) -> void:
	var before := _failed
	await fn.call()
	if _failed == before:
		_passed += 1
		print("  [PASS] ", tname)
	else:
		printerr("  [FAIL] ", tname)


func _wait_frames(n: int) -> void:
	for _i in range(n):
		await process_frame


func _run_suite() -> void:
	print("=== HALF-STITCH REGRESSION & MEMORY-SOAK SUITE ===")
	var main_scene := load("res://scenes/Main.tscn") as PackedScene
	_main = main_scene.instantiate() as Main
	root.add_child(_main)
	await _wait_frames(3)
	_reset_progress()

	await _run_test("test_reg_01_low_processor_and_60fps_config", _test_reg_01)
	await _run_test("test_reg_02_ogg_import_loops_and_cleanup", _test_reg_02)
	await _run_test("test_reg_03_winning_move_clears_in_progress", _test_reg_03)
	await _run_test("test_reg_04_atomic_save_and_bak_recovery", _test_reg_04)
	await _run_test("test_reg_05_corrupt_in_progress_schema_rejected", _test_reg_05)
	await _run_test("test_reg_06_minipreview_symmetry_uses_u_dim", _test_reg_06)
	await _run_test("test_reg_07_apply_hint_returns_structured_dict_all_locales", _test_reg_07)
	await _run_test("test_reg_08_undo_bumps_session_token", _test_reg_08)
	await _run_test("test_reg_09_multitouch_filters_emulated_mouse_and_second_finger", _test_reg_09)
	await _run_test("test_reg_10_mobile_lifecycle_pause_resume", _test_reg_10)
	await _run_test("test_reg_11_idle_process_gating_saves_battery", _test_reg_11)
	await _run_test("test_reg_12_export_presets_no_secrets_or_duplicate_plist", _test_reg_12)
	await _run_test("test_reg_13_translations_no_emdash_or_backslash", _test_reg_13)
	await _run_test("test_reg_14_memory_soak_zero_orphans_and_flat_objects", _test_reg_14)
	await _run_test("test_reg_15_minipreview_shimmer_throttled", _test_reg_15)
	await _run_test("test_reg_16_folklore_authenticity_and_no_trademarks", _test_reg_16)
	await _run_test("test_reg_17_unique_world_pattern_geometries", _test_reg_17)
	await _run_test("test_reg_18_variegated_floss_direction_and_mirror", _test_reg_18)
	await _run_test("test_reg_19_308_patterns_14_collections_and_100pct_solvability", _test_reg_19)
	await _run_test("test_reg_20_hoop_position_locked_on_tips_and_status", _test_reg_20)
	await _run_test("test_reg_21_scroll_lists_pass_touch_through_cards", _test_reg_21)
	await _run_test("test_reg_22_android_back_button_does_not_auto_quit", _test_reg_22)
	await _run_test("test_reg_23_gallery_resets_scroll_between_categories", _test_reg_23)
	await _run_test("test_reg_24_knots_preplaced_decorative_no_len1_bobbins", _test_reg_24)
	await _run_test("test_reg_25_puzzle_difficulty_tiers_and_i18n", _test_reg_25)
	await _run_test("test_reg_26_ios_audio_session_playback_and_focus_recovery", _test_reg_26)
	await _run_test("test_reg_27_plain_language_hints_and_no_jargon", _test_reg_27)
	await _run_test("test_reg_28_regional_bgm_tracks_loop_and_switch", _test_reg_28)
	await _run_test("test_reg_29_android_reopen_lifecycle_and_audio_pause_reset", _test_reg_29)
	await _run_test("test_reg_30_title_hero_preview_no_spoilers_and_partial_progress", _test_reg_30)
	await _run_test("test_reg_31_all_solved_suggests_daily_star_on_title", _test_reg_31)
	await _run_test("test_reg_32_220_patterns_monotonic_difficulty_and_i18n", _test_reg_32)
	await _run_test("test_reg_33_daily_star_always_medium_or_hard", _test_reg_33)
	await _run_test("test_reg_34_cutwork_bridges_and_brass_pins_mechanics", _test_reg_34)
	await _run_test("test_reg_35_contrast_beads_and_chalk_dye_dots_mechanics", _test_reg_35)
	await _run_test("test_reg_36_cards_no_text_overflow_and_glanceable_solved_state", _test_reg_36)
	await _run_test("test_reg_37_minipreview_variegated_showcase_colors", _test_reg_37)
	await _run_test("test_reg_38_win_timer_race_and_immediate_persistence", _test_reg_38)
	await _run_test("test_reg_39_progress_store_compact_and_restore_validation", _test_reg_39)
	await _run_test("test_reg_40_pin_split_guard_and_localized_tooltips", _test_reg_40)
	await _run_test("test_reg_41_packaging_and_export_version_hygiene", _test_reg_41)
	await _run_test("test_reg_42_unique_patterns_and_engaging_gold_beads", _test_reg_42)
	await _run_test("test_reg_43_saved_stitches_ignored_after_pattern_redesign", _test_reg_43)
	await _run_test("test_reg_44_visible_restart_button_in_play_view", _test_reg_44)
	await _run_test("test_reg_45_android_monochrome_themed_icon", _test_reg_45)
	await _run_test("test_reg_46_home_theme_colors_and_crisp_cta_shadow", _test_reg_46)

	# Clean teardown so headless --verbose verifies 0 exit leaks and clean save state
	TranslationServer.set_locale("en")
	_reset_progress()
	_main.progress.save_data()
	_main.queue_free()
	await _wait_frames(3)

	print("=== SUMMARY: %d passed, %d failed ===" % [_passed, _failed])
	quit(0 if _failed == 0 else 1)


func _reset_progress() -> void:
	_main.progress.solved_ids.clear()
	_main.progress.solved_dailies.clear()
	_main.progress.saved_stitches.clear()
	_main.progress.saved_daily_stitches.clear()
	_main.progress.stitch_fps.clear()
	_main.progress.in_progress.clear()
	_main.progress.seen_tips.clear()


func _test_reg_01() -> void:
	var max_fps: int = int(ProjectSettings.get_setting("application/run/max_fps", 0))
	var low_proc: bool = bool(ProjectSettings.get_setting("application/run/low_processor_mode", false))
	_check(max_fps > 0 and max_fps <= 60, "Expected max_fps in 1..60, got %d" % max_fps)
	_check(low_proc, "Expected application/run/low_processor_mode=true")


func _test_reg_02() -> void:
	var txt := FileAccess.get_file_as_string("res://assets/audio/bgm_cozy_loom.ogg.import")
	_check(txt.contains("loop=true"), "bgm_cozy_loom.ogg.import must have loop=true")
	var tmp_audio := StitchAudio.new()
	root.add_child(tmp_audio)
	await _wait_frames(1)
	tmp_audio.queue_free()
	await _wait_frames(2)
	_check(not is_instance_valid(tmp_audio), "StitchAudio should free cleanly")


func _test_reg_03() -> void:
	_reset_progress()
	_main.show_play(0)
	var b := _main.play_view._board
	var steps: int = b.level["solution_strokes"].size()
	for _s in range(steps):
		var hres: Dictionary = b.apply_hint(true)
		_check(bool(hres["ok"]), "Hint step should succeed")
	_check(b.won, "Board should be marked won immediately on final stroke")
	_check(_main.progress.get_in_progress("1").is_empty(), "Winning move must clear in_progress immediately")
	_main.show_play(0)
	_check(not _main.play_view._board.won, "Reopening level 1 must start fresh, not restore won state")


func _test_reg_04() -> void:
	_reset_progress()
	_main.progress.mark_solved(1)
	_main.progress.mark_solved(2)
	var corrupt := FileAccess.open(ProgressStore.SAVE_PATH, FileAccess.WRITE)
	_check(corrupt != null, "Should open save path for corruption test")
	if corrupt != null:
		corrupt.store_string("{TRUNCATED_JSON")
		corrupt.close()
	var recovered := ProgressStore.new()
	recovered.load_data()
	_check(recovered.is_solved(1), "ProgressStore must recover from .bak when primary save is corrupt")
	# Also verify non-dict JSON field never crashes. Remove the in_progress.json sidecar first so the
	# legacy progress.json in_progress field is what actually gets coerced (not a leftover sidecar).
	_remove_user_file(ProgressStore.IN_PROGRESS_PATH)
	var bad_types := FileAccess.open(ProgressStore.SAVE_PATH, FileAccess.WRITE)
	if bad_types != null:
		bad_types.store_string('{"solved_ids": null, "in_progress": 123, "locale_override": 99}')
		bad_types.close()
	var safe_store := ProgressStore.new()
	safe_store.load_data()
	_check(safe_store.solved_ids is Dictionary and safe_store.in_progress is Dictionary, "Non-dict JSON fields must coerce safely")
	_check(safe_store.in_progress.is_empty(), "Non-dict legacy in_progress must coerce to an empty Dictionary")

	# Legacy migration: an old progress.json carrying in_progress (no sidecar) must load it,
	# and the next save must move it into the in_progress.json sidecar.
	_remove_user_file(ProgressStore.IN_PROGRESS_PATH)
	var legacy := FileAccess.open(ProgressStore.SAVE_PATH, FileAccess.WRITE)
	if legacy != null:
		legacy.store_string('{"solved_ids": {"1": true}, "in_progress": {"7": {"moves": [], "hints_remaining": 2}}}')
		legacy.close()
	var migrated := ProgressStore.new()
	migrated.load_data()
	_check(migrated.is_solved(1) and migrated.in_progress.has("7"), "Legacy progress.json in_progress must load without a sidecar")
	migrated.save_data()
	_check(FileAccess.file_exists(ProgressStore.IN_PROGRESS_PATH), "First save after migration must write the in_progress.json sidecar")
	_check(not FileAccess.get_file_as_string(ProgressStore.SAVE_PATH).contains("in_progress"), "Migrated progress.json must no longer embed in_progress")
	var reloaded := ProgressStore.new()
	reloaded.load_data()
	_check(reloaded.in_progress.has("7"), "Migrated in_progress must reload from the sidecar")
	_main.progress.save_data()


func _remove_user_file(path: String) -> void:
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))


func _test_reg_05() -> void:
	_main.show_play(4)
	var b := _main.play_view._board
	var cases := [
		{"moves": ["not_a_dict"]},
		{"moves": [{"key": "R:2", "strokes": "bad"}]},
		{"moves": [{"key": "R:2", "strokes": [{"axis": "invalid", "cells": [[0, 0]]}]}]},
		{"moves": [{"key": "R:2", "strokes": [{"axis": "slash", "cells": [[99, 99]]}]}]},
		{"moves": [{"key": "R:2", "strokes": [{"axis": "slash", "cells": [[0]]}]}]},
	]
	for bad: Variant in cases:
		_check(not b.restore_in_progress_state(bad), "Corrupt in_progress state must be rejected: %s" % str(bad))


func _test_reg_06() -> void:
	# Verify MiniPreview expands quad symmetry using level["U"] (no "n" key exists in compiled levels)
	var lvl := LevelCatalog.get_level_by_id(510) # 11x11 quad-symmetric Grandmaster Ie
	_check(not lvl.has("n") and int(lvl.get("U", 0)) == 11, "Expected level 510 to have U=11 and no 'n' key")
	var mp := MiniPreview.new()
	var expanded := mp._expand_sym_preview("slash", [Vector2i(0, 1), Vector2i(1, 1)], "quad", int(lvl["U"]))
	_check(expanded.size() == 4, "Quad symmetry must expand into 4 strokes, got %d" % expanded.size())
	var mirror_exp := mp._expand_sym_preview("slash", [Vector2i(0, 1)], "mirror", 0)
	_check(mirror_exp.size() == 2, "2-way mirror must expand even without n_dim")
	mp.free()


func _test_reg_07() -> void:
	TranslationServer.set_locale("de")
	_main.show_play(0)
	var b := _main.play_view._board
	var res: Dictionary = b.apply_hint()
	_check(bool(res.get("ok", false)), "apply_hint() must return ok=true in German locale")
	var msg := String(res.get("message", ""))
	_check(msg.contains("Hilfe"), "Expected German hint message, got: %s" % msg)
	TranslationServer.set_locale("en")


func _test_reg_08() -> void:
	_main.show_play(0)
	var b := _main.play_view._board
	var s0: Dictionary = b.level["solution_strokes"][0]
	var ev0 := b._evaluate_move(s0["cells"][0], 1 if s0["axis"] == "slash" else 0, 1 if s0["axis"] == "bslash" else 0, int(s0["len"]), String(s0["color"]))
	b._commit_move("%s:%d" % [s0["color"], s0["len"]], ev0, false)
	var tok_before := b._session_token
	_check(not b.undo_last().is_empty(), "Undo should succeed after player move")
	_check(b._session_token > tok_before, "undo_last() must bump _session_token to cancel pending timers")


func _test_reg_09() -> void:
	_main.show_play(0)
	await _wait_frames(2)
	var b := _main.play_view._board
	b.size = Vector2(540, 620)
	b._update_layout_metrics()
	var p0 := b._cell_to_screen(Vector2i(0, 0))
	# 1. Emulated mouse button (arrives BEFORE ScreenTouch in Godot 4.7) MUST be ignored!
	var emu_mb := InputEventMouseButton.new()
	emu_mb.device = InputEvent.DEVICE_ID_EMULATION
	emu_mb.button_index = MOUSE_BUTTON_LEFT
	emu_mb.pressed = true
	emu_mb.position = p0
	b._gui_input(emu_mb)
	_check(not b._drag_active, "Emulated mouse event must not hijack drag before ScreenTouch")
	# 2. Primary finger (index 0) starts native touch drag
	var t0 := InputEventScreenTouch.new()
	t0.index = 0
	t0.pressed = true
	t0.position = p0
	b._gui_input(t0)
	_check(b._drag_active and b._active_touch_idx == 0, "Finger 0 must own active touch drag")
	# 3. Secondary palm/finger (index 1) release MUST NOT drop finger 0's drag
	var t1 := InputEventScreenTouch.new()
	t1.index = 1
	t1.pressed = false
	t1.position = p0 + Vector2(50, 50)
	b._gui_input(t1)
	_check(b._drag_active and b._active_touch_idx == 0, "Secondary finger release must not cancel finger 0 drag")
	# 4. Finger 0 release finishes drag cleanly
	var t0_up := InputEventScreenTouch.new()
	t0_up.index = 0
	t0_up.pressed = false
	t0_up.position = p0
	b._gui_input(t0_up)
	_check(not b._drag_active and b._active_touch_idx == -1, "Finger 0 release must end drag cleanly")


func _test_reg_10() -> void:
	_main.show_play(0)
	_main.play_view._board.set_demo_drag(Vector2i(0, 0), 1, 0, "R:3")
	_main._notification(Main.NOTIFICATION_APPLICATION_PAUSED)
	_check(not _main.play_view._board._drag_active, "Active drag must cancel on pause")
	_check(_main.audio._app_paused, "Audio must pause on APPLICATION_PAUSED")
	_main._notification(Main.NOTIFICATION_APPLICATION_RESUMED)
	_check(not _main.audio._app_paused, "Audio must resume on APPLICATION_RESUMED")


func _test_reg_11() -> void:
	_main.show_play(0)
	await _wait_frames(2)
	_check(not _main._warmth.is_processing(), "WarmthOverlay must pause during gameplay")
	_main.show_collections()
	await _wait_frames(2)
	_check(not _main.play_view._board.is_processing(), "Hidden HoopBoard must disable _process()")
	var static_mp := MiniPreview.new()
	static_mp.configure(LevelCatalog.get_level(0), true, true, false)
	root.add_child(static_mp)
	await _wait_frames(1)
	_check(not static_mp.is_processing(), "Static MiniPreview must disable _process()")
	static_mp.queue_free()
	await _wait_frames(1)


func _test_reg_12() -> void:
	var cfg := FileAccess.get_file_as_string("res://export_presets.cfg")
	_check(not cfg.contains("/home/"), "export_presets.cfg must not contain absolute host paths")
	_check(not cfg.contains("keystore/release_password=\"halfstitch\""), "export_presets.cfg must not contain plaintext keystore password")
	_check(cfg.contains('exclude_filter="tests/*, tools/*, build/*, store/*, assets/icons/*"'), "Presets must exclude build/*, store/*, and icons")
	_check(not cfg.contains("UIFileSharingEnabled"), "iOS preset must not duplicate UIFileSharingEnabled in additional_plist_content")
	_check(not cfg.contains("ITSAppUsesNonExemptEncryption"), "iOS preset must not duplicate ITSAppUsesNonExemptEncryption (Godot 4.7 emits it natively)")
	_check(cfg.contains('icons/icon_1024x1024="res://assets/icons/app_icon_1024.png"'), "iOS preset must set base 1024x1024 icon")
	_check(cfg.contains("CFBundleLocalizations"), "iOS preset must declare all 7 languages in CFBundleLocalizations")
	_check(cfg.contains('application/signature="FLKS"'), "iOS preset must set 4-char CFBundleSignature")
	_check(cfg.contains('gradle_build/target_sdk="36"'), "Play Store AAB preset must target API 36")
	_check(cfg.contains("user_data_backup/allow=true"), "Android presets must enable user_data_backup/allow=true for Auto Backup")
	_check(cfg.contains("screen/background_color=Color(0.92, 0.85, 0.73, 1)"), "Android presets must set light background_color for dark status bar icons")
	_check(cfg.contains("UIStatusBarStyleDarkContent"), "iOS preset must set UIStatusBarStyleDarkContent for dark status bar icons")
	var tool_scripts: Array[String] = [
		"tools/build_translations.py", "tools/generate_audio.py", "tools/generate_levels.py",
		"tools/expand_to_128.py", "tools/append_128_translations.py",
		"tools/expand_to_220.py", "tools/append_220_translations.py",
		"tools/expand_to_264_mechanics.py", "tools/append_264_translations.py",
		"tools/generate_regional_bgm_phase1.py",
		"tools/expand_to_308_phase2.py", "tools/append_308_translations.py",
		"tools/generate_regional_bgm_phase2.py",
		"tools/compose_store_screenshots.py", "tools/compute_difficulty.py",
	]
	for tool_script: String in tool_scripts:
		var raw_tool := FileAccess.get_file_as_string("res://" + tool_script)
		_check(not raw_tool.contains("/home/"), "%s must not contain hardcoded /home/ paths" % tool_script)
	var bad_apk_sdk := 'gradle_build/use_gradle_build=false\ngradle_build/export_format=0\ngradle_build/min_sdk="24"'
	_check(not cfg.contains(bad_apk_sdk), "Non-Gradle APK presets must keep min_sdk empty")
	_check(String(ProjectSettings.get_setting("application/config/name", "")) == "Folkstitch", "Project name must be Folkstitch")
	_check(cfg.contains('package/unique_name="app.wakirox.folkstitch"'), "Android package ID must be app.wakirox.folkstitch")
	_check(cfg.contains('application/bundle_identifier="app.wakirox.folkstitch"'), "iOS bundle ID must be app.wakirox.folkstitch")


func _test_reg_13() -> void:
	var raw := FileAccess.get_file_as_string("res://assets/i18n/translations.csv")
	_check(not raw.contains("—"), "translations.csv must contain zero em-dashes")
	_check(not raw.contains("\\"), "translations.csv must not contain raw backslashes that Godot CSV unescapes")
	var locales := ["en", "ro", "de", "fr", "es", "it", "pt"]
	for loc: Variant in locales:
		TranslationServer.set_locale(String(loc))
		var sub := TranslationServer.translate("LVL_506_SUB")
		_check(not sub.contains("''"), "LVL_506_SUB must not have corrupted empty quotes in %s: %s" % [loc, sub])
	TranslationServer.set_locale("en")


func _test_reg_14() -> void:
	# 50-cycle memory & ObjectDB soak across all views, levels, hints, undos, Settings & 7 locales
	var locales := ["en", "ro", "de", "fr", "es", "it", "pt"]
	var baseline_objs := 0
	var baseline_res := 0
	for cycle in range(50):
		var lvl_idx := cycle % 10
		_main.show_play(lvl_idx)
		_main.play_view._on_hint_pressed()
		_main.play_view._board.undo_last()
		_main.show_gallery("romania" if cycle % 2 == 0 else "master")
		_main.show_collections()
		_main._open_settings()
		_main.settings_modal.close_modal()
		if cycle % 7 == 0:
			TranslationServer.set_locale(locales[(cycle / 7) % locales.size()])
			_main._refresh_all_locales()
		await _wait_frames(1)
		if cycle == 10:
			await _wait_frames(3)
			baseline_objs = int(Performance.get_monitor(Performance.OBJECT_COUNT))
			baseline_res = int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT))

	TranslationServer.set_locale("en")
	_main._refresh_all_locales()
	_main.show_title()
	await _wait_frames(4)

	var end_orphans := int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	var end_objs := int(Performance.get_monitor(Performance.OBJECT_COUNT))
	var end_res := int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT))
	var delta_objs := end_objs - baseline_objs
	var delta_res := end_res - baseline_res
	print("    Soak (50 cycles): orphans=%d | objects=%d (%+d) | resources=%d (%+d)" % [end_orphans, end_objs, delta_objs, end_res, delta_res])
	_check(end_orphans == 0, "Memory soak leaked %d orphan node(s)!" % end_orphans)
	_check(delta_objs <= 25, "ObjectDB count grew by %d over 40 post-warmup cycles (potential leak!)" % delta_objs)
	_check(delta_res <= 15, "Resource count grew by %d over 40 post-warmup cycles (potential leak!)" % delta_res)


func _test_reg_15() -> void:
	_check(MiniPreview.SHIMMER_INTERVAL >= 0.05, "MiniPreview shimmer must be throttled (<=20 Hz) for low_processor_mode battery savings")
	var mp := MiniPreview.new()
	mp.configure(LevelCatalog.get_level(0), true, true, true)
	root.add_child(mp)
	mp._process(0.016)
	_check(mp._shimmer_accum > 0.0, "Single 16ms frame should accumulate without triggering immediate redraw")
	mp._process(0.060)
	_check(mp._shimmer_accum == 0.0, "Accumulating past SHIMMER_INTERVAL should trigger throttled redraw and reset")
	mp.queue_free()
	await _wait_frames(1)


func _test_reg_16() -> void:
	var raw_levels := FileAccess.get_file_as_string("res://assets/data/levels.json").to_lower()
	var raw_csv := FileAccess.get_file_as_string("res://assets/i18n/translations.csv").to_lower()
	var banned: Array[String] = ["marius", "voroneț", "paiete", "berber", "huichol", "să cosi"]
	for term: String in banned:
		_check(not raw_levels.contains(term), "levels.json must not contain inaccurate/trademarked term: %s" % term)
		_check(not raw_csv.contains(term), "translations.csv must not contain inaccurate/trademarked term: %s" % term)

	var lv21 := LevelCatalog.get_level_by_id(21)
	var lv21_cols := {}
	for st: Dictionary in lv21["clue_strokes"]:
		lv21_cols[String(st["color"])] = true
	for st: Dictionary in lv21["solution_strokes"]:
		lv21_cols[String(st["color"])] = true
	_check(lv21_cols.has("R") and lv21_cols.has("K") and not lv21_cols.has("G"), "Level 21 Vrancea sash must use crimson+charcoal")

	var lv401 := LevelCatalog.get_level_by_id(401)
	_check(String(lv401["title"]) == "Tit Amazigh", "Level 401 should be authentic Tit Amazigh")
	_check(lv401["cells"].values().has("R") and not lv401["cells"].values().has("G"), "Level 401 Tit Amazigh must be crimson+gold")

	var lv304 := LevelCatalog.get_level_by_id(304)
	_check(String(lv304["chapter"]).contains("Mazahua"), "Level 304 Estrella Mazahua must not be filed under Wixárika-only chapter")

	for day in range(1, 31):
		var daily := DailyStarGenerator.build_daily("2026-12-%02d" % day)
		var dtitle := String(daily["title"])
		_check(dtitle.contains(" · "), "Daily title must use clean 'Motif · Region' format, got: %s" % dtitle)
		_check(not dtitle.contains(" de Vrancea"), "Daily title must not generate Mad-Libs 'de Vrancea': %s" % dtitle)
	await _wait_frames(1)


func _test_reg_17() -> void:
	var seen_sig := {}
	for lvl: Dictionary in LevelCatalog.get_all():
		var cid := String(lvl["collection"])
		var u_dim := int(lvl["U"])
		var v_dim := int(lvl["V"])
		var cells: Dictionary = lvl["cells"]
		var rows: PackedStringArray = []
		for u in range(u_dim):
			var mask := ""
			for v in range(v_dim):
				mask += "#" if cells.has(Vector2i(u, v)) else "."
			rows.append(mask)
		var sig := "|".join(rows)
		if seen_sig.has(sig):
			var prev: Dictionary = seen_sig[sig]
			_check(
				false,
				"Duplicate pattern geometry across game: #%d (%s) == #%d (%s)" % [
					int(prev["id"]), String(prev["collection"]), int(lvl["id"]), cid
				]
			)
		else:
			seen_sig[sig] = {"id": int(lvl["id"]), "collection": cid}
		var b_groups: Array = lvl["bobbin_groups"]
		_check(b_groups.size() <= 7, "Level #%d exceeds 7 bobbin groups (%d)" % [int(lvl["id"]), b_groups.size()])
		var sym := String(lvl.get("symmetry", "none"))
		if sym == "mirror" or sym == "quad":
			for u in range(u_dim):
				for v in range(v_dim):
					var c1 := String(cells.get(Vector2i(u, v), "."))
					var c2 := String(cells.get(Vector2i(v, u), "."))
					_check(c1 == c2, "Level #%d (%s) breaks mirror symmetry at (%d,%d)" % [int(lvl["id"]), sym, u, v])
					if sym == "quad":
						var c3 := String(cells.get(Vector2i(u_dim - 1 - u, v_dim - 1 - v), "."))
						_check(c1 == c3, "Level #%d (quad) breaks 180 symmetry at (%d,%d)" % [int(lvl["id"]), u, v])
	await _wait_frames(1)


func _test_reg_18() -> void:
	_check(LevelCatalog.is_variegated("RRYY"), "RRYY must be detected as variegated")
	_check(not LevelCatalog.is_variegated("R"), "Single dye R must not be variegated")
	_check(LevelCatalog.bobbin_key("YYRR", 4) == "RRYY:4", "Reversed variegated sequence must share canonical bobbin key")
	_check(LevelCatalog.color_at("BYYR", 0) == "B" and LevelCatalog.color_at("BYYR", 3) == "R", "color_at must index sequence")

	# Test directional orientation on #511 Fir Înspicat (clue is slash RRYY on col 0 -> (0,0)=R)
	var lv511 := LevelCatalog.get_level_by_id(511)
	_main.progress.in_progress.clear()
	_main.show_play(int(lv511["global_idx"]))
	await _wait_frames(2)
	var board := _main.play_view._board
	# Col 0 row 0 is R (from clue RRYY). Dragging RRRYYY backward from (0,5)->(0,0) puts Y at (0,0) -> MUST clash!
	var bad_ev := board._evaluate_move(Vector2i(0, 5), 0, -1, 6, "RRRYYY")
	_check(not bool(bad_ev["valid"]), "Reversed variegated swipe clashing with clue must be rejected")
	# Dragging RRRYYY forward from (0,0)->(0,5) puts R at (0,0) -> MUST lock cleanly!
	var good_ev := board._evaluate_move(Vector2i(0, 0), 0, 1, 6, "RRRYYY")
	_check(bool(good_ev["valid"]) and int(good_ev["lock_count"]) == 1, "Correctly oriented variegated swipe must lock")

	# Test mid-puzzle save/restore preserves variegated directional moves
	board._commit_move("RRRYYY:6", good_ev, false)
	var saved := board.export_in_progress_state()
	board.load_level(lv511)
	_check(board.restore_in_progress_state(saved), "Variegated mid-puzzle state must restore cleanly")
	_check(board.count_locked_x() == 1, "Restored variegated state must preserve locked X count")
	_main.progress.in_progress.clear()

	# Verify all 5 Master III variegated levels (#511..#515, incl. beads & Twin Mirror) solve end-to-end
	for lid: int in [511, 512, 513, 514, 515]:
		var lvl := LevelCatalog.get_level_by_id(lid)
		_check(bool(lvl.get("has_variegated", false)), "Level #%d must have has_variegated=true" % lid)
		_main.show_play(int(lvl["global_idx"]))
		await _wait_frames(1)
		var b := _main.play_view._board
		for _step in range(int(lvl["solution_strokes"].size())):
			var res := b.apply_hint(true)
			_check(bool(res["ok"]), "Variegated level #%d hint failed: %s" % [lid, String(res.get("message", ""))])
		_check(b.won, "Variegated level #%d did not reach won=true" % lid)
	await _wait_frames(1)


func _test_reg_19() -> void:
	var cols := LevelCatalog.get_collections()
	_check(cols.size() == 14, "Expected 14 collections, got %d" % cols.size())
	_check(LevelCatalog.count() == 308, "Expected 308 total patterns, got %d" % LevelCatalog.count())

	var expected_counts := {
		"romania": 36, "japan": 20, "norway": 20, "mexico": 20, "morocco": 20,
		"ukraine": 20, "peru": 20, "greece": 20, "india": 20,
		"italy": 20, "hungary": 20, "scotland": 20, "portugal": 20, "master": 32,
	}
	var var_total := 0
	for col: Dictionary in cols:
		var cid := String(col["id"])
		var lvls := LevelCatalog.get_collection_levels(cid)
		_check(lvls.size() == int(expected_counts.get(cid, -1)), "Collection %s count=%d" % [cid, lvls.size()])
		var sc := LevelCatalog.get_level_by_id(int(col["showcase_level_id"]))
		_check(not sc.is_empty(), "Missing showcase level for %s" % cid)
		var col_var := 0
		for lvl: Dictionary in lvls:
			if bool(lvl.get("has_variegated", false)):
				col_var += 1
				var_total += 1
			var ch := String(lvl["chapter"])
			_check(GalleryView.CHAPTER_KEYS.has(ch), "Unmapped chapter in GalleryView: %s" % ch)
		_check(col_var >= 2, "Collection %s should include variegated floss patterns (got %d)" % [cid, col_var])
	_check(var_total >= 40, "Expected >= 40 variegated patterns across catalog, got %d" % var_total)

	# Verify all 4 new collections render cleanly in GalleryView
	for cid: String in ["ukraine", "peru", "greece", "india"]:
		_main.show_gallery(cid)
		await _wait_frames(1)

	# Solve ALL 308 world & Master Loom patterns end-to-end via HoopBoard.apply_hint(true)
	_main.progress.in_progress.clear()
	for lvl: Dictionary in LevelCatalog.get_all():
		var lid := int(lvl["id"])
		_main.show_play(int(lvl["global_idx"]))
		var b := _main.play_view._board
		for _step in range(int(lvl["solution_strokes"].size())):
			var res := b.apply_hint(true)
			_check(bool(res["ok"]), "Level #%d (%s) hint failed: %s" % [lid, String(lvl["title"]), String(res.get("message", ""))])
		_check(b.won, "Level #%d (%s) did not reach won=true" % [lid, String(lvl["title"])])
	await _wait_frames(1)


func _test_reg_20() -> void:
	# Verify embroidery hoop NEVER moves or resizes when tip banner toggles or status text changes 1-line <-> 2-line!
	_main.progress.seen_tips.clear()
	_main.progress.in_progress.clear()
	var lv513 := LevelCatalog.get_level_by_id(513)
	_main.show_play(int(lv513["global_idx"]))
	await _wait_frames(3)
	_check(_main.play_view._tip_banner.visible, "Tip banner should be visible on unseen variegated mechanic")
	var rect_with_tip := _main.play_view._board.get_global_rect()

	_main.play_view._dismiss_tip()
	await _wait_frames(2)
	var rect_no_tip := _main.play_view._board.get_global_rect()
	_check(rect_no_tip == rect_with_tip, "Dismissing tip banner shifted hoop: %s -> %s" % [rect_with_tip, rect_no_tip])

	_main.play_view._set_status("Locked 1 cross-stitch!", CraftStyle.COL_GOOD)
	await _wait_frames(2)
	var rect_1line := _main.play_view._board.get_global_rect()
	_check(rect_1line == rect_with_tip, "1-line status shifted hoop: %s -> %s" % [rect_with_tip, rect_1line])

	_main.play_view._on_hint_pressed()
	await _wait_frames(2)
	var rect_hint := _main.play_view._board.get_global_rect()
	_check(rect_hint == rect_with_tip, "Hint text shifted hoop: %s -> %s" % [rect_with_tip, rect_hint])

	_main.play_view._set_status(
		"Very long two-line status or error message that wraps cleanly inside the fixed slot without moving the loom.",
		CraftStyle.COL_BAD
	)
	await _wait_frames(2)
	var rect_long := _main.play_view._board.get_global_rect()
	_check(rect_long == rect_with_tip, "Long wrapped status shifted hoop: %s -> %s" % [rect_with_tip, rect_long])
	_main.progress.in_progress.clear()
	await _wait_frames(1)


func _test_reg_21() -> void:
	# Verify ZERO descendants inside CollectionsView & GalleryView ScrollContainers use MOUSE_FILTER_STOP
	# (which swallows Android touch drags and breaks scrolling!).
	_main.show_collections()
	await _wait_frames(2)
	_assert_scrollable_tree(_main.collections_view, "CollectionsView")

	_main.show_gallery("romania")
	await _wait_frames(2)
	_assert_scrollable_tree(_main.gallery_view, "GalleryView")
	await _wait_frames(1)


func _assert_scrollable_tree(view: Control, vname: String) -> void:
	var scrolls := view.find_children("*", "ScrollContainer", true, false)
	_check(scrolls.size() == 1, "%s must contain 1 ScrollContainer" % vname)
	var sc := scrolls[0] as ScrollContainer
	_check(sc.scroll_deadzone >= 8, "%s ScrollContainer must configure touch scroll_deadzone >= 8" % vname)
	_check(sc.vertical_scroll_mode != ScrollContainer.SCROLL_MODE_DISABLED, "%s vertical scroll must be enabled" % vname)
	for child: Node in sc.find_children("*", "Control", true, false):
		if child is ScrollBar:
			continue
		var ctrl := child as Control
		_check(
			ctrl.mouse_filter != Control.MOUSE_FILTER_STOP,
			"%s ScrollContainer child %s (%s) has MOUSE_FILTER_STOP which blocks touch scrolling!" % [vname, ctrl.name, ctrl.get_class()]
		)


func _test_reg_22() -> void:
	_check(not is_quit_on_go_back(), "SceneTree.quit_on_go_back must be false so Android Back navigates in-app instead of closing")
	_check(not is_auto_accept_quit(), "SceneTree.auto_accept_quit must be false")
	_main.show_play(0)
	_main._open_settings()
	await _wait_frames(1)
	_check(_main.handle_back_action(false) == "close_settings", "Back from Settings should close Settings")
	_check(_main.handle_back_action(false) == "play_to_gallery", "Back from Play should go to Gallery")
	_check(_main.handle_back_action(false) == "gallery_to_collections", "Back from Gallery should go to Collections")
	_check(_main.handle_back_action(false) == "collections_to_title", "Back from Collections should go to Title")
	_check(_main.handle_back_action(false) == "quit", "Back from Title should request quit")
	await _wait_frames(1)


func _test_reg_23() -> void:
	_main.size = Vector2(540, 960)
	_main.show_gallery("romania")
	await _wait_frames(4)
	var sc := _main.gallery_view._scroll
	_check(sc != null, "GalleryView must expose its ScrollContainer")
	sc.scroll_vertical = 400
	await _wait_frames(2)
	_check(sc.scroll_vertical > 0, "Romania gallery should scroll down before switching category")
	# Returning to the same category preserves scroll position
	_main.show_gallery("romania")
	await _wait_frames(2)
	_check(sc.scroll_vertical > 0, "Returning to the same category should preserve scroll position")
	# Switching to a different category resets scroll to top
	_main.show_gallery("japan")
	await _wait_frames(2)
	_check(sc.scroll_vertical == 0, "Switching to another category must reset scroll_vertical to 0, got %d" % sc.scroll_vertical)
	await _wait_frames(1)


func _test_reg_24() -> void:
	# Verify 1-stitch accent knots are pre-placed automatically as decoration (zero len-1 bobbins anywhere!)
	for lvl: Dictionary in LevelCatalog.get_all():
		for g: Dictionary in lvl["bobbin_groups"]:
			_check(int(g["len"]) >= 2, "Level #%d must not expose trivial len-1 bobbin %s" % [int(lvl["id"]), String(g["key"])])
		for st: Dictionary in lvl["solution_strokes"]:
			_check(String(st["axis"]) != "knot" and int(st["len"]) >= 2, "Level #%d must not require knot solution move" % int(lvl["id"]))
	# Check Floarea Soarelui (#13, 5 knots) starts with all 5 knots already locked as decoration
	var lv13 := LevelCatalog.get_level_by_id(13)
	_main.progress.in_progress.clear()
	_main.show_play(int(lv13["global_idx"]))
	await _wait_frames(2)
	var b := _main.play_view._board
	_check(b.count_locked_x() >= 5, "Floarea Soarelui should start with >=5 locked (5 knots + filigree clues), got %d" % b.count_locked_x())
	var occ := b._get_occupancy()
	for kn: Vector2i in lv13["knots"].keys():
		_check(occ[kn]["slash"] != null and occ[kn]["bslash"] != null, "Decorative knot at %s must start locked" % str(kn))
	# Daily Stars must also have zero len-1 bobbins
	for day in range(1, 15):
		var daily := DailyStarGenerator.build_daily("2026-12-%02d" % day)
		for g: Dictionary in daily["bobbin_groups"]:
			_check(int(g["len"]) >= 2, "Daily 2026-12-%02d must not expose len-1 bobbin" % day)
	await _wait_frames(1)


func _test_reg_25() -> void:
	# Verify every level + Daily Star has a valid difficulty tier (1..4) and all 7 locales translate UI_DIFF_1..4
	var tier_counts := {1: 0, 2: 0, 3: 0, 4: 0}
	for lvl: Dictionary in LevelCatalog.get_all():
		var d := int(lvl.get("difficulty", 0))
		_check(d >= 1 and d <= 4, "Level #%d has invalid difficulty %d" % [int(lvl["id"]), d])
		if tier_counts.has(d):
			tier_counts[d] = int(tier_counts[d]) + 1
	for t: int in [1, 2, 3, 4]:
		_check(int(tier_counts[t]) > 0, "Expected at least one level in difficulty tier %d" % t)
	# Sanity check known extremes: Rombul (#1) is Easy (1), Golden Axis (#505) & Telemark Band (#205) are Expert (4)
	_check(int(LevelCatalog.get_level_by_id(1)["difficulty"]) == 1, "Rombul (#1) should be Easy (1)")
	_check(int(LevelCatalog.get_level_by_id(505)["difficulty"]) == 4, "Golden Axis (#505) should be Expert (4)")
	_check(int(LevelCatalog.get_level_by_id(208)["difficulty"]) == 4, "Telemark Band (#208) should be Expert (4)")
	for loc: String in ["en", "ro", "de", "fr", "es", "it", "pt"]:
		TranslationServer.set_locale(loc)
		for t: int in [1, 2, 3, 4]:
			var key := LevelCatalog.difficulty_key(t)
			var val := TranslationServer.translate(key)
			_check(not val.is_empty() and val != key, "Missing %s translation for locale %s" % [key, loc])
	TranslationServer.set_locale("en")
	var daily := DailyStarGenerator.build_daily("2026-12-12")
	var dd := int(daily.get("difficulty", 0))
	_check(dd >= 1 and dd <= 4, "Daily Star must have valid difficulty tier 1..4, got %d" % dd)
	await _wait_frames(1)


func _test_reg_26() -> void:
	# iOS audio session must use Playback (3) so iPhone Silent Mode does not mute game audio,
	# with mix_with_others=true so background music/podcasts are not forcibly killed.
	var cat := int(ProjectSettings.get_setting("audio/general/ios/session_category", 0))
	var mix := bool(ProjectSettings.get_setting("audio/general/ios/mix_with_others", false))
	_check(cat == 3, "audio/general/ios/session_category must be 3 (Playback), got %d" % cat)
	_check(mix, "audio/general/ios/mix_with_others should be true")
	# Also verify active touch recovers audio if FOCUS_OUT ever got stuck without FOCUS_IN on iOS
	_main._notification(Main.NOTIFICATION_APPLICATION_FOCUS_OUT)
	_check(_main.audio._app_paused, "Audio should pause on FOCUS_OUT")
	var tap := InputEventScreenTouch.new()
	tap.index = 0
	tap.pressed = true
	tap.position = Vector2(100, 100)
	_main._input(tap)
	_check(not _main.audio._app_paused, "Active touch press must recover audio if FOCUS_OUT was stuck")
	await _wait_frames(1)


func _test_reg_27() -> void:
	# Verify plain-language under-hoop hints across all 7 locales and zero technical jargon in UI tips/badges
	var hint_keys: Array[String] = [
		"UI_HINT_TUTORIAL_1", "UI_HINT_TUTORIAL_2", "UI_HINT_FILIGREE", "UI_HINT_BEADS",
		"UI_HINT_MIRROR", "UI_HINT_QUAD", "UI_HINT_VARIEGATED", "UI_HINT_VAR_BEADS",
		"UI_HINT_VAR_MIRROR", "UI_HINT_VAR_QUAD", "UI_HINT_NO_CLUES",
	]
	for loc: String in ["en", "ro", "de", "fr", "es", "it", "pt"]:
		TranslationServer.set_locale(loc)
		for k: String in hint_keys:
			var val := TranslationServer.translate(k)
			_check(not val.is_empty() and val != k, "Missing %s for locale %s" % [k, loc])
	TranslationServer.set_locale("en")
	_check(not TranslationServer.translate("UI_BADGE_VARIEGATED").to_lower().contains("variegated"), "UI_BADGE_VARIEGATED must use plain language")
	_check(not TranslationServer.translate("UI_TIP_FILIGREE").to_lower().contains("filigree"), "UI_TIP_FILIGREE must use plain language")
	_check(not TranslationServer.translate("UI_ERR_FILIGREE_DIR").to_lower().contains("filigree"), "UI_ERR_FILIGREE_DIR must use plain language")
	# Ordinary classic puzzle (Romania #4) stays blank/calm until stitching; special mechanics get a plain hint
	var lv4 := LevelCatalog.get_level_by_id(4)
	_main.show_play(int(lv4["global_idx"]))
	await _wait_frames(1)
	_check(_main.play_view._status_lbl.text.is_empty(), "Ordinary classic puzzle (#4) should keep status text blank at start")
	var lv910 := LevelCatalog.get_level_by_id(910)
	_main.show_play(int(lv910["global_idx"]))
	await _wait_frames(1)
	var h910 := _main.play_view._status_lbl.text.to_lower()
	_check(not h910.is_empty() and not h910.contains("variegated") and not h910.contains("11x11"), "Grand Phulkari hint must be plain language: %s" % h910)
	await _wait_frames(1)


func _test_reg_28() -> void:
	# Every collection must have a looping regional BGM track that switches cleanly with navigation
	for col: Dictionary in LevelCatalog.get_collections():
		var cid := String(col["id"])
		_check(StitchAudio.BGM_TRACKS.has(cid), "Missing BGM_TRACKS entry for collection %s" % cid)
		var path := String(StitchAudio.BGM_TRACKS.get(cid, ""))
		var imp := FileAccess.get_file_as_string(path + ".import")
		_check(imp.contains("loop=true"), "%s.import must have loop=true" % path)
		var st := load(path) as AudioStream
		_check(st != null, "Failed to load AudioStream %s" % path)

	_main.show_title()
	_check(_main.audio.current_theme == "home", "Title must play 'home' theme")
	_main.show_gallery("japan")
	_check(_main.audio.current_theme == "japan", "Japan gallery must switch to 'japan' theme")
	var lv401 := LevelCatalog.get_level_by_id(401)
	_main.show_play(int(lv401["global_idx"]))
	_check(_main.audio.current_theme == "morocco", "Morocco level must switch to 'morocco' theme")
	_main.show_daily()
	_check(_main.audio.current_theme == "romania", "Daily Star must switch to 'romania' theme")
	_main.show_collections()
	_check(_main.audio.current_theme == "home", "Collections must return to 'home' theme")
	await _wait_frames(1)


func _test_reg_29() -> void:
	# Verify tracked Android lifecycle hardening artifacts exist and cover background config-change flags
	_check(FileAccess.file_exists("res://tools/patch_android_lifecycle.py"), "Missing tools/patch_android_lifecycle.py")
	_check(
		FileAccess.file_exists("res://tools/godot_android_jni_terminate_uaf.patch"),
		"Missing tools/godot_android_jni_terminate_uaf.patch"
	)
	var manifest_path := "res://android/build/src/main/AndroidManifest.xml"
	if FileAccess.file_exists(manifest_path):
		var mtxt := FileAccess.get_file_as_string(manifest_path)
		for flag: String in ["mcc", "mnc", "fontScale", "colorMode", "fontWeightAdjustment", "touchscreen"]:
			_check(mtxt.contains(flag), "AndroidManifest.xml configChanges missing '%s'" % flag)
	var app_java_path := "res://android/build/src/main/java/com/godot/game/GodotApp.java"
	if FileAccess.file_exists(app_java_path):
		var jtxt := FileAccess.get_file_as_string(app_java_path)
		_check(jtxt.contains("ProcessPhoenix.triggerRebirth"), "GodotApp.java must restart via ProcessPhoenix on recreation")
		_check(jtxt.contains("Godot.RunStatus.TERMINATING"), "GodotApp.java must guard onCreate against TERMINATING engine")
		_check(jtxt.contains("isChangingConfigurations()"), "GodotApp.java must guard onDestroy/onGodotForceQuit on config change")

	# Verify background pause mid-crossfade kills pending tween and restores full BGM volume on resume
	_main.audio._bgm_player.volume_db = -42.0
	_main.audio._bgm_tween = _main.audio.create_tween()
	_main.audio._bgm_tween.tween_property(_main.audio._bgm_player, "volume_db", StitchAudio.BGM_VOL_DB, 2.0)
	_main._notification(Main.NOTIFICATION_APPLICATION_PAUSED)
	_check(_main.audio._bgm_tween == null, "Pausing app must kill in-flight BGM crossfade tween")
	_main._notification(Main.NOTIFICATION_APPLICATION_RESUMED)
	_check(
		is_equal_approx(_main.audio._bgm_player.volume_db, StitchAudio.BGM_VOL_DB),
		"Resuming app must restore full BGM_VOL_DB"
	)
	for _i in range(5):
		_main._notification(Main.NOTIFICATION_APPLICATION_PAUSED)
		_main._notification(Main.NOTIFICATION_APPLICATION_RESUMED)
	_check(not _main._app_paused and not _main.audio._app_paused, "Repeated pause/resume cycles must leave app active")
	await _wait_frames(1)


func _test_reg_30() -> void:
	# Home screen hero hoop must never spoil unsolved puzzles: show starting clue state + player's in_progress moves.
	_reset_progress()
	_main.show_title()
	await _wait_frames(1)
	var hero := _main.title_view._hero_preview
	_check(not hero.solved, "Fresh home screen preview must not render next puzzle as solved")
	_check(int(hero.level.get("id", 0)) == 1, "Fresh home screen preview must match first unsolved level (#1)")
	_check(not hero._has_partial_stitches, "Level #1 has no clue strokes so fresh preview has zero pre-filled silk")
	_check(not hero.is_processing(), "Unsolved preview with zero stitched threads must pause _process() for battery")

	# Starting a puzzle and placing one move must show only that partial progress on the home screen (still unsolved)
	_main.show_play(0)
	var hint_res := _main.play_view._board.apply_hint()
	_check(bool(hint_res.get("ok", false)), "Hint should place a valid starting move on level #1")
	_main.play_view._save_mid_progress()
	_main.show_title()
	await _wait_frames(1)
	_check(not hero.solved, "Mid-puzzle home screen preview must remain unsolved")
	_check(hero._has_partial_stitches and not hero._partial_occ.is_empty(), "Mid-puzzle preview must render saved in_progress stitches")
	_check(hero._partial_occ.size() < hero.level["cells"].size(), "Mid-puzzle preview must not spoil the full solution")

	# An unsolved level with pre-placed clues must display its clue strokes without solution strokes
	_reset_progress()
	var clue_idx := -1
	var clue_lid := -1
	for i in range(LevelCatalog.count()):
		var lv := LevelCatalog.get_level(i)
		if not (lv.get("clue_strokes", []) as Array).is_empty():
			clue_idx = i
			clue_lid = int(lv["id"])
			break
		_main.progress.solved_ids[str(int(lv["id"]))] = true
	_check(clue_idx > 0, "Expected a level with pre-placed clues after Tutorial #1")
	_main.show_title()
	await _wait_frames(1)
	_check(int(hero.level.get("id", 0)) == clue_lid, "Home screen should advance to next unsolved clue level (#%d)" % clue_lid)
	_check(not hero.solved, "Next unsolved level (#%d) must not render as completed" % clue_lid)
	_check(hero._has_partial_stitches, "Level #%d preview must show its pre-placed clue strokes" % clue_lid)
	_check(hero._partial_occ.size() < hero.level["cells"].size(), "Level #%d preview must only show clues, not full solution" % clue_lid)
	_reset_progress()
	await _wait_frames(1)


func _test_reg_31() -> void:
	# Once all 128 collection puzzles are solved, the Title screen must suggest today's Daily Star
	# instead of replaying easy Level #1, showing it unsolved until today's Daily Star is completed.
	_reset_progress()
	for lvl: Dictionary in LevelCatalog.get_all():
		_main.progress.solved_ids[str(int(lvl["id"]))] = true
	var today := DailyStarGenerator.today_date_key()
	_main.show_title()
	await _wait_frames(1)

	var tv := _main.title_view
	_check(String(tv._hero_preview.level.get("daily_key", "")) == today, "All-solved home hero must feature today's Daily Star")
	_check(not tv._hero_preview.solved, "Unsolved Daily Star on home screen must not show completed solution")
	_check(not tv._daily_btn.visible, "Redundant secondary Daily Star button should hide when Hero CTA is Daily Star")
	_check(tv._play_btn.text == tr("UI_DAILY_STAR").to_upper(), "Hero CTA must invite player to today's Daily Star")

	# Pressing Hero CTA when all solved must open today's Daily Star in PlayView
	tv._play_btn.pressed.emit()
	await _wait_frames(1)
	_check(_main.play_view.visible and _main.play_view._is_daily, "Hero CTA must launch Daily Star when all 128 puzzles are solved")

	# Once today's Daily Star is solved, home screen celebrates it completed and offers Replay Daily Star
	_main.progress.solved_dailies[today] = true
	_main.show_title()
	await _wait_frames(1)
	_check(tv._hero_preview.solved, "Completed Daily Star should display finished embroidery on home screen")
	_check(tv._play_btn.text.contains(tr("UI_DAILY_STAR").to_upper()), "Completed Daily Star CTA should offer replaying Daily Star")

	_reset_progress()
	_main.show_title()
	await _wait_frames(1)
	_check(tv._daily_btn.visible, "Secondary Daily Star button must reappear when collection puzzles remain unsolved")


func _test_reg_32() -> void:
	# Verify 308-puzzle roster preserves all 128 legacy IDs, sorts every collection strictly
	# monotonically by difficulty (zero Easy-after-Hard drops), solves expansion levels end-to-end,
	# and covers all 7 locales + font glyphs cleanly.
	_check(LevelCatalog.count() == 308, "Expected 308 total levels, got %d" % LevelCatalog.count())

	# 1. Verify all 128 original IDs still exist (save compatibility)
	var legacy_ids: Array[int] = []
	for lid in range(1, 33):
		legacy_ids.append(lid)
	for base_id: int in [100, 200, 300, 400, 600, 700, 800, 900]:
		for off in range(1, 11):
			legacy_ids.append(base_id + off)
	for lid in range(501, 517):
		legacy_ids.append(lid)
	_check(legacy_ids.size() == 128, "Legacy ID list should contain 128 IDs")
	for lid: int in legacy_ids:
		_check(not LevelCatalog.get_level_by_id(lid).is_empty(), "Missing legacy level #%d (save compatibility!)" % lid)

	# 2. Verify monotonic difficulty progression (0 drops), sequential numbering, and Tutorial #1 pin
	var ro_lvls := LevelCatalog.get_collection_levels("romania")
	_check(not ro_lvls.is_empty() and int(ro_lvls[0]["id"]) == 1, "Romania #01 must remain Tutorial id=1")
	for col: Dictionary in LevelCatalog.get_collections():
		var cid := String(col["id"])
		var cl := LevelCatalog.get_collection_levels(cid)
		var prev_d := 0
		for i in range(cl.size()):
			var lv := cl[i]
			var d := int(lv.get("difficulty", 0))
			_check(int(lv["num"]) == i + 1, "%s index %d has num=%d" % [cid, i, int(lv["num"])])
			_check(d >= prev_d, "%s difficulty dropped at #%02d (id=%d, d=%d < prev %d)" % [cid, i + 1, int(lv["id"]), d, prev_d])
			prev_d = d

	# 3. Solve all 92 new patterns end-to-end via HoopBoard.apply_hint(true)
	var new_ids: Array[int] = []
	for lid in range(33, 37):
		new_ids.append(lid)
	for base_id: int in [100, 200, 300, 400, 600, 700, 800, 900]:
		for off in range(11, 21):
			new_ids.append(base_id + off)
	for lid in range(517, 525):
		new_ids.append(lid)
	_check(new_ids.size() == 92, "Expected 92 new level IDs, got %d" % new_ids.size())
	_main.progress.in_progress.clear()
	for lid: int in new_ids:
		var lvl := LevelCatalog.get_level_by_id(lid)
		_check(not lvl.is_empty(), "Missing new level #%d" % lid)
		_main.show_play(int(lvl["global_idx"]))
		var b := _main.play_view._board
		for _step in range(int(lvl["solution_strokes"].size())):
			var res := b.apply_hint(true)
			_check(bool(res["ok"]), "New level #%d (%s) hint failed: %s" % [lid, String(lvl["title"]), String(res.get("message", ""))])
		_check(b.won, "New level #%d (%s) did not reach won=true" % [lid, String(lvl["title"])])

	# 4. Verify 7-locale lore & subtitle coverage + bundled TTF glyph coverage across all 220 levels
	var font_display := load("res://assets/fonts/Lora-Bold.ttf") as FontFile
	var font_ui := load("res://assets/fonts/Nunito-Bold.ttf") as FontFile
	_check(font_display != null and font_ui != null, "Bundled fonts must load")
	var locales: Array[String] = ["en", "ro", "de", "fr", "es", "it", "pt"]
	for loc: String in locales:
		TranslationServer.set_locale(loc)
		for lvl: Dictionary in LevelCatalog.get_all():
			var lid := int(lvl["id"])
			var lore_key := "LVL_%d_LORE" % lid
			var lore := TranslationServer.translate(lore_key)
			_check(not lore.is_empty() and lore != lore_key, "Missing %s for locale %s" % [lore_key, loc])
			var sub_key := "LVL_%d_SUB" % lid
			var sub := TranslationServer.translate(sub_key)
			_check(sub != sub_key, "Untranslated %s for locale %s" % [sub_key, loc])
			for ch_idx in range(lore.length()):
				var cp := lore.unicode_at(ch_idx)
				if cp > 32:
					_check(font_ui.has_char(cp), "Nunito-Bold missing U+%04X in %s (%s)" % [cp, lore_key, loc])
			var title := String(lvl["title"])
			for ch_idx in range(title.length()):
				var cp := title.unicode_at(ch_idx)
				if cp > 32:
					_check(font_display.has_char(cp), "Lora-Bold missing U+%04X in title '%s'" % [cp, title])
	TranslationServer.set_locale("en")
	await _wait_frames(1)


func _test_reg_33() -> void:
	# Every Daily Star across the calendar must be Medium (2) or Hard (3) with <= 7 bobbin groups,
	# rotating cleanly across quad, mirror, and beads, and solving 100% end-to-end through HoopBoard.
	var diff_counts := {1: 0, 2: 0, 3: 0, 4: 0}
	var modes_seen := {}
	for m: int in [11, 12]:
		for d in range(1, 31):
			var dkey := "2026-%02d-%02d" % [m, d]
			var daily := DailyStarGenerator.build_daily(dkey)
			var tier := int(daily.get("difficulty", 0))
			_check(tier == 2 or tier == 3, "Daily %s must be Medium (2) or Hard (3), got %d" % [dkey, tier])
			diff_counts[tier] = int(diff_counts.get(tier, 0)) + 1
			modes_seen[String(daily.get("daily_mode", ""))] = true
			var bg: Array = daily["bobbin_groups"]
			_check(bg.size() >= 2 and bg.size() <= 7, "Daily %s bobbin group count out of range: %d" % [dkey, bg.size()])
			for g: Dictionary in bg:
				_check(int(g["len"]) >= 2, "Daily %s must not expose len-1 bobbin" % dkey)
	_check(int(diff_counts[2]) > 0 and int(diff_counts[3]) > 0, "60-day Daily Stars must include both Medium and Hard")
	for mode_name: String in ["quad", "mirror", "beads", "cutwork", "pins", "contrast", "chalk"]:
		_check(modes_seen.has(mode_name), "60-day Daily Stars must include mode '%s'" % mode_name)

	# Solve 30 consecutive Daily Stars end-to-end through HoopBoard
	_main.progress.in_progress.clear()
	for d in range(1, 31):
		var dkey := "2026-12-%02d" % d
		_main.play_view.load_daily_level(dkey)
		var b := _main.play_view._board
		var steps := int(b.level["solution_strokes"].size())
		for _s in range(steps):
			var res := b.apply_hint(true)
			_check(bool(res["ok"]), "Daily %s hint failed: %s" % [dkey, String(res.get("message", ""))])
		_check(b.won, "Daily %s did not reach won=true" % dkey)
	await _wait_frames(1)


func _test_reg_34() -> void:
	# Verify Openwork Bridges (Italy 1001..1020), Brass Tack Pins (Hungary 1101..1120),
	# and Master Loom Cutwork+Pins Grandmasters (525..528): rules, rejection, solvability, and 7-locale i18n.
	_main.progress.in_progress.clear()

	# 1. Verify Italy Cutwork Bridges: >= 2 bridged solution strokes each + direct bridge walk + solve all 20
	for lid in range(1001, 1021):
		var lvl := LevelCatalog.get_level_by_id(lid)
		_check(not lvl.is_empty() and String(lvl["collection"]) == "italy", "Missing Italy cutwork level #%d" % lid)
		_check(not (lvl.get("cutwork", {}) as Dictionary).is_empty(), "Italy #%d must have cutwork holes" % lid)
		var bridged_cnt := 0
		for st: Dictionary in lvl["solution_strokes"]:
			var cs: Array = st["cells"]
			for i in range(cs.size() - 1):
				var a: Vector2i = cs[i]
				var b: Vector2i = cs[i + 1]
				if maxi(absi(b.x - a.x), absi(b.y - a.y)) > 1:
					bridged_cnt += 1
					break
		_check(bridged_cnt >= 2, "Italy #%d must have >=2 bridged strokes, got %d" % [lid, bridged_cnt])
		_main.show_play(int(lvl["global_idx"]))
		var board := _main.play_view._board
		for _s in range(int(lvl["solution_strokes"].size())):
			var res := board.apply_hint(true)
			_check(bool(res["ok"]), "Italy #%d hint failed: %s" % [lid, String(res.get("message", ""))])
		_check(board.won, "Italy #%d did not reach won=true" % lid)

	# 2. Verify Hungary Brass Tack Pins: >= 2 pins each + interior-pass rejection test + solve all 20
	var tested_pin_reject := false
	for lid in range(1101, 1121):
		var lvl := LevelCatalog.get_level_by_id(lid)
		_check(not lvl.is_empty() and String(lvl["collection"]) == "hungary", "Missing Hungary pin level #%d" % lid)
		var pins: Dictionary = lvl.get("pins", {})
		_check(pins.size() >= 2, "Hungary #%d must have >=2 brass pins" % lid)
		_main.show_play(int(lvl["global_idx"]))
		var board := _main.play_view._board
		if not tested_pin_reject:
			# Pick a pin cell that has valid neighbors on both sides along slash or bslash and verify interior pass is blocked
			for pcell: Variant in pins.keys():
				var pc: Vector2i = pcell
				for step: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
					if lvl["cells"].has(pc - step) and lvl["cells"].has(pc + step):
						var col := String(lvl["cells"][pc])
						var ev := board._evaluate_move(pc - step, step.x, step.y, 3, col)
						_check(not bool(ev["valid"]), "Swiping straight through brass pin %s must be rejected" % str(pc))
						_check(String(ev["reason"]) == tr("UI_ERR_PIN_BLOCK"), "Expected UI_ERR_PIN_BLOCK, got '%s'" % String(ev["reason"]))
						tested_pin_reject = true
						break
				if tested_pin_reject:
					break
		for _s in range(int(lvl["solution_strokes"].size())):
			var res := board.apply_hint(true)
			_check(bool(res["ok"]), "Hungary #%d hint failed: %s" % [lid, String(res.get("message", ""))])
		_check(board.won, "Hungary #%d did not reach won=true" % lid)
	_check(tested_pin_reject, "Expected to verify brass pin interior-pass rejection on Hungary")

	# 3. Verify Master Loom Cutwork+Pins Grandmasters (525..528)
	for lid in range(525, 529):
		var lvl := LevelCatalog.get_level_by_id(lid)
		_check(not lvl.is_empty() and String(lvl["collection"]) == "master", "Missing Master Loom combo #%d" % lid)
		_check(not (lvl.get("cutwork", {}) as Dictionary).is_empty(), "Master #%d must include cutwork" % lid)
		_check(not (lvl.get("pins", {}) as Dictionary).is_empty(), "Master #%d must include brass pins" % lid)
		_main.show_play(int(lvl["global_idx"]))
		var board := _main.play_view._board
		for _s in range(int(lvl["solution_strokes"].size())):
			var res := board.apply_hint(true)
			_check(bool(res["ok"]), "Master #%d hint failed: %s" % [lid, String(res.get("message", ""))])
		_check(board.won, "Master #%d did not reach won=true" % lid)

	# 4. Verify new mechanic UI & collection keys across all 7 locales
	var req_keys: Array[String] = [
		"UI_BADGE_CUTWORK", "UI_BADGE_PINS", "UI_TIP_CUTWORK", "UI_TIP_PINS",
		"UI_HINT_CUTWORK", "UI_HINT_PINS", "UI_HINT_CUTWORK_PINS", "UI_ERR_PIN_BLOCK",
		"DAILY_SUB_CUTWORK", "DAILY_SUB_PINS",
		"COL_italy_NAME", "COL_italy_CRAFT", "COL_italy_TAG",
		"COL_hungary_NAME", "COL_hungary_CRAFT", "COL_hungary_TAG",
	]
	for loc: String in ["en", "ro", "de", "fr", "es", "it", "pt"]:
		TranslationServer.set_locale(loc)
		for k: String in req_keys:
			var val := TranslationServer.translate(k)
			_check(not val.is_empty() and val != k, "Missing %s for locale %s" % [k, loc])
	TranslationServer.set_locale("en")
	await _wait_frames(1)


func _test_reg_35() -> void:
	# Verify Contrast Beads (Scotland 1201..1220), Chalk Dye Dots (Portugal 1301..1320),
	# and Master Loom Phase 2 Grandmasters (529..532): rule enforcement, rejection, and 7-locale i18n.
	_main.progress.in_progress.clear()

	# 1. Scotland Contrast Beads: every level has contrast_beads & same-color crossing is strictly rejected!
	var tested_contrast_reject := false
	for lid in range(1201, 1221):
		var lvl := LevelCatalog.get_level_by_id(lid)
		_check(not lvl.is_empty() and String(lvl["collection"]) == "scotland", "Missing Scotland level #%d" % lid)
		var cbeads: Dictionary = lvl.get("contrast_beads", {})
		_check(not cbeads.is_empty(), "Scotland #%d must have contrast_beads" % lid)
		if not tested_contrast_reject:
			_main.show_play(int(lvl["global_idx"]))
			var b := _main.play_view._board
			# Place one slash stroke across an open contrast bead, then cross it with the SAME color on bslash!
			var occ_now := b._get_occupancy()
			for st: Dictionary in lvl["solution_strokes"]:
				if String(st["axis"]) == "slash":
					var cs: Array = st["cells"]
					var hit_cb := Vector2i(-99, -99)
					for c: Vector2i in cs:
						if (
							cbeads.has(c)
							and occ_now[c]["bslash"] == null
							and lvl["cells"].has(c + Vector2i(0, 1))
							and occ_now[c + Vector2i(0, 1)]["bslash"] == null
						):
							hit_cb = c
							break
					if hit_cb.x != -99:
						var du := clampi(cs[1].x - cs[0].x, -1, 1)
						var dv := clampi(cs[1].y - cs[0].y, -1, 1)
						var col := String(st["color"])
						var ev1 := b._evaluate_move(cs[0], du, dv, int(st["len"]), col)
						if bool(ev1["valid"]):
							b._commit_move(LevelCatalog.bobbin_key(col, int(st["len"])), ev1, true)
							var same_c := LevelCatalog.color_at(col, cs.find(hit_cb))
							var ev_bad := b._evaluate_move(hit_cb, 0, 1, 2, same_c)
							_check(not bool(ev_bad["valid"]), "Same-color crossing on contrast bead %s must be rejected" % str(hit_cb))
							_check(String(ev_bad["reason"]) == tr("UI_ERR_CONTRAST_SAME"), "Expected UI_ERR_CONTRAST_SAME, got '%s'" % String(ev_bad["reason"]))
							tested_contrast_reject = true
							break
	_check(tested_contrast_reject, "Expected to verify Contrast Bead same-color rejection")

	# 2. Portugal Chalk Dye Dots: every level has >= 3 chalk dots & wrong-color swipe is strictly rejected!
	var tested_chalk_reject := false
	for lid in range(1301, 1321):
		var lvl := LevelCatalog.get_level_by_id(lid)
		_check(not lvl.is_empty() and String(lvl["collection"]) == "portugal", "Missing Portugal level #%d" % lid)
		var chalk: Dictionary = lvl.get("chalk", {})
		_check(chalk.size() >= 3, "Portugal #%d must have >=3 chalk dots" % lid)
		if not tested_chalk_reject:
			_main.show_play(int(lvl["global_idx"]))
			var b := _main.play_view._board
			for ch_cell: Variant in chalk.keys():
				var cc: Vector2i = ch_cell
				var req_col := String(chalk[cc])
				var wrong_col := "G" if req_col != "G" else "R"
				for step: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
					var ax := "slash" if step.x != 0 else "bslash"
					if (
						lvl["cells"].has(cc + step)
						and b._filigree_auto_axis(cc) != ax
						and b._filigree_auto_axis(cc + step) != ax
					):
						var ev_bad := b._evaluate_move(cc, step.x, step.y, 2, wrong_col)
						_check(not bool(ev_bad["valid"]), "Wrong color on chalk dot %s must be rejected" % str(cc))
						_check(String(ev_bad["reason"]) == tr("UI_ERR_CHALK_COLOR"), "Expected UI_ERR_CHALK_COLOR, got '%s'" % String(ev_bad["reason"]))
						tested_chalk_reject = true
						break
				if tested_chalk_reject:
					break
	_check(tested_chalk_reject, "Expected to verify Chalk Dye Dot wrong-color rejection")

	# 3. Verify Master Loom #532 combines ALL 4 new mechanics (cutwork + pins + contrast_beads + chalk)
	var lv532 := LevelCatalog.get_level_by_id(532)
	_check(not lv532.is_empty(), "Missing Master #532 Four-Craft Grandmaster")
	_check(not (lv532.get("cutwork", {}) as Dictionary).is_empty(), "#532 must include cutwork")
	_check(not (lv532.get("pins", {}) as Dictionary).is_empty(), "#532 must include brass pins")
	_check(not (lv532.get("contrast_beads", {}) as Dictionary).is_empty(), "#532 must include contrast beads")
	_check(not (lv532.get("chalk", {}) as Dictionary).is_empty(), "#532 must include chalk dots")

	# 4. Verify Phase 2 UI & collection keys across all 7 locales
	var req_keys: Array[String] = [
		"UI_BADGE_CONTRAST", "UI_BADGE_CHALK", "UI_TIP_CONTRAST", "UI_TIP_CHALK",
		"UI_HINT_CONTRAST", "UI_HINT_CHALK", "UI_HINT_CONTRAST_CHALK",
		"UI_ERR_CONTRAST_SAME", "UI_ERR_CHALK_COLOR",
		"DAILY_SUB_CONTRAST", "DAILY_SUB_CHALK",
		"COL_scotland_NAME", "COL_scotland_CRAFT", "COL_scotland_TAG",
		"COL_portugal_NAME", "COL_portugal_CRAFT", "COL_portugal_TAG",
	]
	for loc: String in ["en", "ro", "de", "fr", "es", "it", "pt"]:
		TranslationServer.set_locale(loc)
		for k: String in req_keys:
			var val := TranslationServer.translate(k)
			_check(not val.is_empty() and val != k, "Missing %s for locale %s" % [k, loc])
	TranslationServer.set_locale("en")
	await _wait_frames(1)


func _collect_cards(node: Node, out: Array[LinenCardButton]) -> void:
	if node is LinenCardButton and node.is_visible_in_tree():
		out.append(node)
	for ch in node.get_children():
		_collect_cards(ch, out)


func _collect_card_children(node: Node, out: Array[Control]) -> void:
	if (node is Label or node is StitchPill) and node.is_visible_in_tree():
		out.append(node)
	for ch in node.get_children():
		_collect_card_children(ch, out)


func _assert_cards_inside_bounds(root_ctrl: Control, ctx: String) -> Dictionary:
	var cards: Array[LinenCardButton] = []
	_collect_cards(root_ctrl, cards)
	_check(not cards.is_empty(), "%s: expected visible LinenCardButton cards" % ctx)
	var done_cnt := 0
	var todo_cnt := 0
	for card: LinenCardButton in cards:
		if card.is_completed:
			done_cnt += 1
		else:
			todo_cnt += 1
		var cr := card.get_global_rect()
		var children: Array[Control] = []
		_collect_card_children(card, children)
		for child: Control in children:
			var gr := child.get_global_rect()
			_check(
				gr.position.x >= cr.position.x + 7.5 and gr.end.x <= cr.end.x - 7.5,
				"%s: horizontal card overflow on %s (%s vs %s)" % [ctx, child.get_class(), str(gr), str(cr)]
			)
			_check(
				gr.position.y >= cr.position.y + 5.5 and gr.end.y <= cr.end.y - 5.5,
				"%s: vertical card overflow on %s (%s vs %s)" % [ctx, child.get_class(), str(gr), str(cr)]
			)
			if child is Label:
				var ltxt := String(child.text)
				_check(not ltxt.begins_with("01 · "), "%s: card title must not prepend '01 · ' prefix: %s" % [ctx, ltxt])
	return {"cards": cards, "done": done_cnt, "todo": todo_cnt}


func _test_reg_36() -> void:
	# Verify zero text overflow in Gallery & Collections cards across narrow/standard viewports and locales,
	# 2-line wrapped card titles without '01 · ' prefix, and unmistakable completed state (sage wash + seal + pill).
	_reset_progress()
	for lid: int in [1, 2, 501, 524, 532, 1320]:
		_main.progress.solved_ids[str(lid)] = true
	for lvl: Dictionary in LevelCatalog.get_collection_levels("japan"):
		_main.progress.solved_ids[str(int(lvl["id"]))] = true

	root.size = Vector2i(540, 960)
	_main.show_collections()
	await _wait_frames(4)
	var col_res := _assert_cards_inside_bounds(_main.collections_view, "Collections 540 EN")
	_check(int(col_res["done"]) >= 1 and int(col_res["todo"]) >= 1, "Collections must show both completed and incomplete books")
	var found_japan_seal := false
	for c: LinenCardButton in col_res["cards"]:
		if c.is_completed and c.show_check_seal:
			var has_pill := false
			var kids: Array[Control] = []
			_collect_card_children(c, kids)
			for k: Control in kids:
				if k is StitchPill:
					has_pill = true
			if has_pill:
				found_japan_seal = true
	_check(found_japan_seal, "Completed Country Book card must show checkmark seal + StitchPill")

	for col_id: String in ["romania", "master", "portugal"]:
		_main.show_gallery(col_id)
		await _wait_frames(4)
		var gres := _assert_cards_inside_bounds(_main.gallery_view, "Gallery %s 540 EN" % col_id)
		_check(int(gres["done"]) >= 1 and int(gres["todo"]) >= 1, "Gallery %s must show both solved and unsolved cards" % col_id)
		var solved_with_seal := 0
		var wrapped_titles := 0
		for c: LinenCardButton in gres["cards"]:
			_check(not c.corner_index.is_empty(), "Gallery %s card must stamp corner_index" % col_id)
			if c.is_completed:
				_check(c.show_check_seal, "Solved gallery card must show checkmark seal")
				var kids: Array[Control] = []
				_collect_card_children(c, kids)
				var has_woven_pill := false
				for k: Control in kids:
					if k is StitchPill:
						has_woven_pill = true
				_check(not has_woven_pill, "Solved gallery card should stay clean without redundant WOVEN pill")
				solved_with_seal += 1
			var all_k: Array[Control] = []
			_collect_card_children(c, all_k)
			for k: Control in all_k:
				if k is Label and k.autowrap_mode == TextServer.AUTOWRAP_WORD_SMART and k.max_lines_visible == 2:
					wrapped_titles += 1
					if k.text in ["Master's Counterpoint", "Four-Craft Grandmaster", "Sovereign Grand Tapestry", "Grande Azulejo Lusitano"]:
						var exp_vis := mini(2, k.get_line_count())
						_check(
							k.get_visible_line_count() == exp_vis,
							"Long title '%s' dropped visible line (%d visible, expected %d of %d)" % [k.text, k.get_visible_line_count(), exp_vis, k.get_line_count()]
						)
		_check(solved_with_seal >= 1, "Gallery %s must verify >=1 solved card with seal" % col_id)
		_check(wrapped_titles >= (gres["cards"] as Array).size(), "Every Gallery %s card title must allow 2-line word wrap" % col_id)

	# Narrow viewport + verbose locales check (FR longest craft name, DE/RO verbose labels)
	root.size = Vector2i(360, 780)
	for loc: String in ["fr", "de", "ro", "it"]:
		TranslationServer.set_locale(loc)
		_main.collections_view.refresh_locale()
		_main.show_collections()
		await _wait_frames(3)
		_assert_cards_inside_bounds(_main.collections_view, "Collections 360 %s" % loc)
		_main.gallery_view.refresh_locale()
		_main.show_gallery("master")
		await _wait_frames(3)
		_assert_cards_inside_bounds(_main.gallery_view, "Gallery master 360 %s" % loc)

	root.size = Vector2i(540, 960)
	TranslationServer.set_locale("en")
	_reset_progress()
	await _wait_frames(2)


func _test_reg_37() -> void:
	# Verify MiniPreview resolves variegated strokes per-cell (single-char FlossAtlas dye keys)
	# rather than storing multi-char strings that fall back to Crimson "R" on showcase cards.
	var mp := MiniPreview.new()
	var checked_variegated := 0
	for col: Dictionary in LevelCatalog.get_collections():
		var slvl := LevelCatalog.get_level_by_id(int(col["showcase_level_id"]))
		mp.configure(slvl, true, true, false)
		var is_var := bool(slvl.get("has_variegated", false))
		if is_var:
			checked_variegated += 1
		for cell: Variant in slvl["cells"].keys():
			_check(mp._resolved_pairs.has(cell), "Showcase %d missing resolved pair for %s" % [int(slvl["id"]), str(cell)])
			var pair: Array = mp._resolved_pairs[cell]
			var sc := String(pair[0])
			var bc := String(pair[1])
			_check(
				FlossAtlas.STITCH_TEXTURES.has(sc) and FlossAtlas.STITCH_TEXTURES.has(bc),
				"Showcase %d resolved invalid texture key [%s, %s] at %s" % [int(slvl["id"]), sc, bc, str(cell)]
			)
	_check(checked_variegated >= 7, "Expected >= 7 variegated collection showcases, checked %d" % checked_variegated)

	# Portugal showcase (#1312 Estrela de Lisboa) has palette B/T/Y only: zero Crimson "R" cells allowed!
	var pt_lvl := LevelCatalog.get_level_by_id(1312)
	mp.configure(pt_lvl, true, true, false)
	var saw_t := false
	var saw_y := false
	for cell: Variant in pt_lvl["cells"].keys():
		var pair: Array = mp._resolved_pairs[cell]
		_check(String(pair[0]) != "R" and String(pair[1]) != "R", "Portugal showcase #1312 leaked Crimson fallback at %s" % str(cell))
		if String(pair[0]) == "T" or String(pair[1]) == "T":
			saw_t = true
		if String(pair[0]) == "Y" or String(pair[1]) == "Y":
			saw_y = true
	_check(saw_t and saw_y, "Portugal showcase #1312 must preserve turquoise (T) and gold (Y) variegated bands")
	mp.free()


func _test_reg_38() -> void:
	# Winning stroke must persist solved state immediately (zero 0.55s data-loss window)
	# and leaving PlayView during the 0.55s celebration delay must cancel the victory overlay.
	_reset_progress()
	_main.show_play(0)
	await _wait_frames(2)
	var b := _main.play_view._board
	for _s in range(int(b.level["solution_strokes"].size())):
		var hres := b.apply_hint(true)
		_check(bool(hres["ok"]), "Hint step must succeed on level 1")
	_check(b.won, "Board must be won immediately on final stroke")
	_check(_main.progress.is_solved(1), "Level 1 must be persisted solved immediately before 0.55s delay")
	_check(not _main.progress.get_saved_stitches(1).is_empty(), "Saved stitches must be persisted immediately on win")
	_check(_main.progress.get_in_progress("1").is_empty(), "In-progress entry must be cleared on win")

	# Navigate back immediately (during the 0.55s win animation window)
	_main.play_view.request_back()
	await _wait_frames(2)
	_check(not _main.play_view.visible and _main.gallery_view.visible, "Back must reveal GalleryView")
	await create_timer(0.65).timeout
	_check(not _main.play_view.is_victory_open(), "Win timer must not open victory overlay after leaving PlayView")


func _test_reg_39() -> void:
	# 1. ProgressStore must write compact JSON (no pretty-print tab bloat) and round-trip cleanly.
	_reset_progress()
	_main.progress.complete_level(1, {"0,0": ["R", "R"]}, "1")
	var raw := FileAccess.get_file_as_string(ProgressStore.SAVE_PATH)
	_check(not raw.contains("\t") and not raw.contains("\n"), "progress.json must use compact JSON serialization")
	var reloaded := ProgressStore.new()
	reloaded.load_data()
	_check(reloaded.is_solved(1) and reloaded.get_saved_stitches(1).has("0,0"), "Compact progress.json must reload cleanly")

	# 2. restore_in_progress_state must reject rule-violating saves (key/len mismatch, double diagonal, chalk clash).
	_main.show_play(0)
	var b := _main.play_view._board
	var s0: Dictionary = b.level["solution_strokes"][0]
	var c0: Array = []
	for p: Vector2i in s0["cells"]:
		c0.append([p.x, p.y])
	var bkey := LevelCatalog.bobbin_key(String(s0["color"]), int(s0["len"]))
	var dup_diag := {"moves": [
		{"key": bkey, "color": String(s0["color"]), "len": int(s0["len"]), "strokes": [{"axis": String(s0["axis"]), "cells": c0}]},
		{"key": bkey, "color": String(s0["color"]), "len": int(s0["len"]), "strokes": [{"axis": String(s0["axis"]), "cells": c0}]},
	]}
	_check(not b.restore_in_progress_state(dup_diag), "Duplicate diagonal overlap in saved state must be rejected")
	var bad_len := {"moves": [{"key": bkey, "color": String(s0["color"]), "len": int(s0["len"]), "strokes": [{"axis": String(s0["axis"]), "cells": [c0[0]]}]}]}
	_check(not b.restore_in_progress_state(bad_len), "Cell count mismatch against move len must be rejected")

	# Chalk color violation on Portugal #1301 using a real bobbin with non-matching dye
	var pt_lvl := LevelCatalog.get_level_by_id(1301)
	_main.show_play(int(pt_lvl["global_idx"]))
	var pb := _main.play_view._board
	var chalk_cell: Vector2i = pb.level["chalk"].keys()[0]
	var req_col := String(pb.level["chalk"][chalk_cell])
	var wrong_grp: Dictionary = {}
	for g: Dictionary in pb.level["bobbin_groups"]:
		if LevelCatalog.color_at(String(g["color"]), 0) != req_col:
			wrong_grp = g
			break
	if not wrong_grp.is_empty():
		var wlen := int(wrong_grp["len"])
		var wcells: Array = []
		for _i in range(wlen):
			wcells.append([chalk_cell.x, chalk_cell.y])
		var wrong_chalk := {"moves": [{
			"key": String(wrong_grp["key"]),
			"color": String(wrong_grp["color"]),
			"len": wlen,
			"strokes": [{"axis": "slash", "cells": wcells}],
		}]}
		_check(not pb.restore_in_progress_state(wrong_chalk), "Chalk color violation in saved state must be rejected")
	_reset_progress()
	await _wait_frames(1)


func _test_reg_40() -> void:
	# 1. _split_run_at_pins must never emit a length-1 fragment (which compile_entry strips, making a board unsolvable).
	var len3_run := {"axis": "slash", "color": "R", "len": 3, "cells": [[0, 0], [1, 0], [2, 0]]}
	var center_pin := {Vector2i(1, 0): true}
	var pieces := DailyStarGenerator._split_run_at_pins(len3_run, center_pin)
	_check(pieces.size() == 1 and int(pieces[0]["len"]) == 3, "Length-3 run with center pin must not split into a length-1 fragment")
	var len4_run := {"axis": "slash", "color": "R", "len": 4, "cells": [[0, 0], [1, 0], [2, 0], [3, 0]]}
	var pieces4 := DailyStarGenerator._split_run_at_pins(len4_run, {Vector2i(1, 0): true})
	_check(pieces4.size() == 2 and int(pieces4[0]["len"]) == 2 and int(pieces4[1]["len"]) == 2, "Length-4 run with pin at idx 1 must split cleanly into 2+2")

	# Every curated PIN_TEMPLATES layout must keep all pins at stroke endpoints (none dropped)
	# and solve end to end, so template authoring mistakes fail here instead of in production.
	var pal: Array = DailyStarGenerator.REGIONS[0]["pal"]
	var pboard := HoopBoard.new()
	pboard.size = Vector2(600, 600)
	root.add_child(pboard)
	for ti in range(DailyStarGenerator.PIN_TEMPLATES.size()):
		var prng := RandomNumberGenerator.new()
		prng.seed = 40 + ti
		var pd := DailyStarGenerator._build_daily_pins("2026-01-01", "t", "l", 0, pal, prng, ti)
		var tpl_pins: Array = DailyStarGenerator.PIN_TEMPLATES[ti]["pins"]
		_check((pd["pins"] as Dictionary).size() == tpl_pins.size(), "PIN_TEMPLATES[%d] must keep all %d pins" % [ti, tpl_pins.size()])
		for s: Dictionary in pd["solution_strokes"] + pd["clue_strokes"]:
			var scs: Array = s["cells"]
			for si in range(1, scs.size() - 1):
				_check(not (pd["pins"] as Dictionary).has(scs[si]), "PIN_TEMPLATES[%d] stroke passes through a pin at %s" % [ti, str(scs[si])])
		pboard.load_level(pd)
		for _ps in range(int(pd["solution_strokes"].size())):
			pboard.apply_hint(true)
		_check(pboard.won, "PIN_TEMPLATES[%d] daily must solve end to end" % ti)
	pboard.free()

	# 2. All 6 HUD/navigation tooltips must translate across all 7 locales and refresh live on locale change.
	var tip_keys: Array[String] = [
		"UI_TOOLTIP_GALLERY", "UI_TOOLTIP_HINT", "UI_TOOLTIP_RESET",
		"UI_TOOLTIP_UNDO", "UI_TOOLTIP_BACK_TITLE", "UI_TOOLTIP_BACK_COLLECTIONS",
	]
	for loc: String in ["en", "ro", "de", "fr", "es", "it", "pt"]:
		TranslationServer.set_locale(loc)
		for k: String in tip_keys:
			var val := TranslationServer.translate(k)
			_check(not val.is_empty() and val != k, "Missing tooltip translation %s for locale %s" % [k, loc])
	TranslationServer.set_locale("de")
	_main._refresh_all_locales()
	_check(_main.play_view._hint_btn.tooltip_text == TranslationServer.translate("UI_TOOLTIP_HINT"), "PlayView hint tooltip must refresh on locale change")
	_check(_main.play_view._back_btn.tooltip_text == TranslationServer.translate("UI_TOOLTIP_GALLERY"), "PlayView back tooltip must refresh on locale change")
	_check(_main.collections_view._back_btn.tooltip_text == TranslationServer.translate("UI_TOOLTIP_BACK_TITLE"), "CollectionsView back tooltip must refresh")
	_check(_main.gallery_view._back_btn.tooltip_text == TranslationServer.translate("UI_TOOLTIP_BACK_COLLECTIONS"), "GalleryView back tooltip must refresh")
	TranslationServer.set_locale("en")
	_main._refresh_all_locales()
	await _wait_frames(1)


func _test_reg_41() -> void:
	# Verify packaging hygiene: compact levels.json (< 900 KB) and export paths matching config/version.
	var ver := String(ProjectSettings.get_setting("application/config/version", ""))
	var cfg := FileAccess.get_file_as_string("res://export_presets.cfg")
	_check(not cfg.contains("folkstitch-v0.5.8"), "export_presets.cfg must not keep stale v0.5.8 output filenames")
	_check(cfg.contains("folkstitch-v%s-release.apk" % ver), "Android APK export_path must match config/version %s" % ver)
	_check(cfg.contains("folkstitch-v%s-release.aab" % ver), "Android AAB export_path must match config/version %s" % ver)

	var lvls_bytes := FileAccess.get_file_as_bytes("res://assets/data/levels.json").size()
	_check(lvls_bytes > 0 and lvls_bytes < 900000, "assets/data/levels.json should stay compact (< 900 KB), got %d bytes" % lvls_bytes)
	await _wait_frames(1)


func _test_reg_42() -> void:
	# Enforce D4 rotation/flip uniqueness, <90% color-isomorphic near-duplicate ceiling,
	# and engaging Gold Bead balance (>=4 non-beaded crossings, <=67% beaded) across all 308 levels & Daily Stars.
	var audit_script := preload("res://tests/test_pattern_uniqueness.gd")
	var res: Dictionary = audit_script.audit_levels(LevelCatalog.get_all(), 0.90)
	_check((res["sil_dups"] as Array).is_empty(), "Expected 0 D4 silhouette duplicates, found %d" % (res["sil_dups"] as Array).size())
	_check((res["iso_dups"] as Array).is_empty(), "Expected 0 D4 color-isomorphic duplicates, found %d" % (res["iso_dups"] as Array).size())
	_check((res["near_pairs"] as Array).is_empty(), "Expected 0 >=90%% near-duplicate pairs, found %d" % (res["near_pairs"] as Array).size())
	_check((res["over_beaded"] as Array).is_empty(), "Expected 0 over-beaded Gold Bead levels, found %d" % (res["over_beaded"] as Array).size())

	# Also verify Daily Star Gold Beads mode mixes selective Gold Beads with >=4 non-beaded crossings!
	# Sample a full year so every BEAD_TEMPLATES entry is covered, not just one month.
	var checked_daily_beads := 0
	var day0 := int(Time.get_unix_time_from_datetime_string("2027-01-01T00:00:00"))
	for d in range(365):
		var dkey := Time.get_date_string_from_unix_time(day0 + d * 86400)
		var daily := DailyStarGenerator.build_daily(dkey)
		if String(daily.get("daily_mode", "")) == "beads":
			checked_daily_beads += 1
			var st: Dictionary = audit_script.bead_crossing_stats(daily)
			_check(
				int(st["beads"]) >= 4 and int(st["non_beaded"]) >= 4 and float(st["ratio"]) <= 0.67,
				"Daily Star Gold Beads %s must mix beads & non-beaded crossings: %s" % [dkey, str(st)]
			)
	_check(checked_daily_beads >= 20, "Expected to verify >=20 Daily Star Gold Beads dates, saw %d" % checked_daily_beads)
	await _wait_frames(1)


func _test_reg_43() -> void:
	# Saved player stitches recorded against an older version of a pattern must not be drawn
	# over a redesigned level (e.g. the 97 patterns redesigned by the uniqueness pass).
	_reset_progress()
	var lvl := LevelCatalog.get_level_by_id(1)
	var fp := LevelCatalog.level_fingerprint(lvl)
	_check(fp == LevelCatalog.level_fingerprint(LevelCatalog.get_level_by_id(1)), "Level fingerprint must be stable")
	_check(fp != LevelCatalog.level_fingerprint(LevelCatalog.get_level_by_id(2)), "Different patterns must fingerprint differently")
	var full := {}
	for cell: Vector2i in (lvl["cells"] as Dictionary).keys():
		full["%d,%d" % [cell.x, cell.y]] = [String(lvl["cells"][cell]), String(lvl["cells"][cell])]

	# 1. Fresh save tagged with the current fingerprint is used.
	_main.progress.complete_level(1, full, "1", fp)
	_check(_main.progress.get_saved_stitches(1, lvl).size() == full.size(), "Stitches saved with the current fingerprint must be used")
	# 2. Same save tagged with a stale fingerprint (pattern redesigned since) is ignored.
	_main.progress.stitch_fps["L1"] = "stale-fingerprint"
	_check(_main.progress.get_saved_stitches(1, lvl).is_empty(), "Stitches saved against an older pattern must be ignored")
	# 3. Legacy saves (no fingerprint) are trusted only if they cover exactly the current cell set.
	_main.progress.stitch_fps.erase("L1")
	_check(_main.progress.get_saved_stitches(1, lvl).size() == full.size(), "Legacy stitches matching the cell set must still be used")
	var shifted := {"99,99": ["R", "R"]}
	for k: String in full.keys():
		shifted[k] = full[k]
	_main.progress.saved_stitches["1"] = shifted
	_check(_main.progress.get_saved_stitches(1, lvl).is_empty(), "Legacy stitches for a different cell set must be ignored")

	# 4. Winning in PlayView records the fingerprint, and it round-trips through progress.json.
	_reset_progress()
	_main.show_play(0)
	await _wait_frames(1)
	var b := _main.play_view._board
	for _s in range(int(b.level["solution_strokes"].size())):
		b.apply_hint(true)
	_check(String(_main.progress.stitch_fps.get("L1", "")) == fp, "Winning must tag saved stitches with the level fingerprint")
	var reloaded := ProgressStore.new()
	reloaded.load_data()
	_check(not reloaded.get_saved_stitches(1, lvl).is_empty(), "Fingerprinted stitches must survive a save/load round-trip")
	_main.play_view.request_back()
	_reset_progress()
	_main.progress.save_data()
	await _wait_frames(1)


func _test_reg_44() -> void:
	# Restart must be a clearly labeled, >=48px craft pill in the PlayView bottom action bar,
	# translated across all 7 locales, and guarded by a confirmation dialog when moves are placed.
	for loc: String in ["en", "ro", "de", "fr", "es", "it", "pt"]:
		TranslationServer.set_locale(loc)
		for k: String in ["UI_RESTART", "UI_RESTART_TITLE", "UI_RESTART_BODY", "UI_KEEP_STITCHING"]:
			var label := TranslationServer.translate(k)
			_check(not label.is_empty() and label != k, "Missing %s translation for %s" % [k, loc])
	TranslationServer.set_locale("en")
	_main._refresh_all_locales()

	_reset_progress()
	_main.show_play(0)
	await _wait_frames(2)
	var pv := _main.play_view
	var rbtn: CraftIconButton = pv._reset_btn
	_check(rbtn != null and rbtn.is_visible_in_tree(), "Restart button must be visible in PlayView")
	_check(not rbtn.disabled, "Restart button must stay enabled at full contrast")
	_check(rbtn.label_text == TranslationServer.translate("UI_RESTART"), "Restart button must show localized label")
	_check(rbtn.icon_kind == "reset", "Restart button must render the carved craft reset glyph")
	_check(rbtn.size.y >= 48.0, "Restart button height must be >= 48px, got %.1f" % rbtn.size.y)

	# Verify zero horizontal/vertical overflow across narrow cover, phone, and tablet landscape viewports
	for sz: Vector2i in [Vector2i(320, 800), Vector2i(360, 640), Vector2i(540, 960), Vector2i(1024, 768)]:
		root.size = sz
		await _wait_frames(3)
		var vp := pv.get_viewport_rect().size
		var rrect := rbtn.get_global_rect()
		_check(rrect.position.x >= 0.0 and rrect.end.x <= vp.x + 1.0, "Restart button overflows X on %s (vp=%s): %s" % [str(sz), str(vp), str(rrect)])
		_check(rrect.position.y >= 0.0 and rrect.end.y <= vp.y + 1.0, "Restart button overflows Y on %s (vp=%s): %s" % [str(sz), str(vp), str(rrect)])
	root.size = Vector2i(540, 960)
	await _wait_frames(2)

	# Guard check: tapping Restart with placed moves must open confirmation without wiping progress;
	# Back cancels safely; confirming actually resets board and clears in_progress.
	pv._board.apply_hint(true)
	_check(pv._board.placed_moves.size() == 1, "Hint must place 1 move before Restart test")
	pv._on_reset_pressed()
	await _wait_frames(1)
	_check(pv._reset_confirm_overlay.visible, "Restart with placed moves must show confirmation overlay")
	_check(pv._board.placed_moves.size() == 1, "First tap on Restart must not wipe placed moves before confirmation")
	pv.request_back()
	await _wait_frames(1)
	_check(not pv._reset_confirm_overlay.visible and pv.visible, "Back must close Restart confirmation without leaving PlayView")
	_check(pv._board.placed_moves.size() == 1, "Canceling Restart confirmation must preserve placed moves")
	pv._on_reset_pressed()
	pv._confirm_reset()
	await _wait_frames(1)
	_check(not pv._reset_confirm_overlay.visible, "Confirming Restart must close confirmation overlay")
	_check(pv._board.placed_moves.is_empty(), "Confirmed Restart must clear placed moves on the board")
	_check(_main.progress.get_in_progress("1").is_empty(), "Confirmed Restart must clear saved in_progress for the level")
	pv.request_back()
	_reset_progress()
	_main.progress.save_data()
	await _wait_frames(1)


func _test_reg_45() -> void:
	# Android 13-16+ Material You themed icon compliance: all 3 Android presets must declare
	# adaptive_monochrome_432x432 pointing to a transparent white silhouette inside the 66/108dp safe zone.
	var cfg := FileAccess.get_file_as_string("res://export_presets.cfg")
	var mono_line := 'launcher_icons/adaptive_monochrome_432x432="res://assets/icons/app_icon_mono.png"'
	_check(cfg.count(mono_line) == 3, "All 3 Android presets must set %s (found %d)" % [mono_line, cfg.count(mono_line)])

	var img := Image.load_from_file(ProjectSettings.globalize_path("res://assets/icons/app_icon_mono.png"))
	_check(img != null and not img.is_empty(), "app_icon_mono.png must load cleanly")
	if img != null and not img.is_empty():
		var w := img.get_width()
		var h := img.get_height()
		_check(w >= 432 and h >= 432 and w == h, "Monochrome icon must be square >= 432px, got %dx%d" % [w, h])
		_check(img.get_pixel(0, 0).a < 0.05, "Monochrome icon background must be transparent")
		var r_safe_sq := pow(float(w) * 33.0 / 108.0, 2.0)
		var cx := float(w) * 0.5
		var cy := float(h) * 0.5
		var outside := 0
		var opaque := 0
		for y in range(0, h, 2):
			for x in range(0, w, 2):
				var p := img.get_pixel(x, y)
				if p.a > 0.1:
					opaque += 1
					if pow(float(x) - cx, 2.0) + pow(float(y) - cy, 2.0) > r_safe_sq:
						outside += 1
		_check(opaque > 1000, "Monochrome icon must contain visible silhouette pixels")
		_check(outside == 0, "Monochrome icon must keep 100%% of pixels inside 66/108dp safe circle (found %d outside)" % outside)
	await _wait_frames(1)


func _test_reg_46() -> void:
	# Home screen (TitleView) must adopt the active collection's theme accent color on its
	# kicker, stitched flourish, and Continue CTA, and keep the CTA shadow crisp (<= 4px)
	# to avoid GL Compatibility StyleBoxFlat shadow banding.
	_reset_progress()
	# Mark all Romania levels solved so the next collection is Japan (#21417A indigo)
	for lvl: Dictionary in LevelCatalog.get_collection_levels("romania"):
		_main.progress.solved_ids[str(int(lvl["id"]))] = true
	_main.show_title()
	await _wait_frames(2)
	var tv := _main.title_view
	var jp_acc: Variant = LevelCatalog.get_collection("japan")["accent"]
	var jp_accent: Color = jp_acc if jp_acc is Color else Color(String(jp_acc))
	var cta_sb := tv._play_btn.get_theme_stylebox("normal") as StyleBoxFlat
	_check(cta_sb != null, "TitleView Hero CTA must use StyleBoxFlat")
	if cta_sb != null:
		_check(
			cta_sb.bg_color.is_equal_approx(jp_accent),
			"TitleView CTA must use active collection theme color (%s), got %s" % [jp_accent.to_html(), cta_sb.bg_color.to_html()]
		)
		_check(
			cta_sb.shadow_size <= 4,
			"Hero CTA shadow_size must stay <= 4px to avoid low-quality banding, got %d" % cta_sb.shadow_size
		)
	_check(tv._kicker_lbl.get_theme_color("font_color").is_equal_approx(jp_accent), "TitleView kicker must adopt active collection theme color")
	_check(tv._daily_btn is CraftIconButton and tv._gallery_btn is CraftIconButton, "TitleView secondary buttons must use craft-stitched pills")
	_reset_progress()
	_main.progress.save_data()
	await _wait_frames(1)
