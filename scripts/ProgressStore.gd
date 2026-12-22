class_name ProgressStore
extends RefCounted

## Persists completed folk motifs across all World Collections, Daily Star dates,
## and audio/haptics settings.

const SAVE_PATH := "user://progress.json"
const SAVE_TMP_PATH := "user://progress.json.tmp"
const SAVE_BAK_PATH := "user://progress.json.bak"
const IN_PROGRESS_PATH := "user://in_progress.json"
const IN_PROGRESS_TMP_PATH := "user://in_progress.json.tmp"

var solved_ids: Dictionary = {}            # String(level_id) -> true
var solved_dailies: Dictionary = {}        # "YYYY-MM-DD" -> true
var saved_stitches: Dictionary = {}        # String(level_id) -> { "u,v": [slash_col, bslash_col] }
var saved_daily_stitches: Dictionary = {}  # "YYYY-MM-DD" -> { "u,v": [slash_col, bslash_col] }
var stitch_fps: Dictionary = {}            # "L<level_id>" / "D<YYYY-MM-DD>" -> LevelCatalog.level_fingerprint() at save time
var in_progress: Dictionary = {}           # progress_key -> { moves, hints_remaining, undo_available }
var seen_tips: Dictionary = {}             # tip_key -> true
var music_enabled: bool = true
var sound_enabled: bool = true
var haptics_enabled: bool = true
var locale_override: String = ""

func _try_load_file(path: String) -> bool:
	if not FileAccess.file_exists(path):
		return false
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return false
	var raw := f.get_as_text()
	f.close()
	if raw.is_empty():
		return false
	var json := JSON.new()
	if json.parse(raw) != OK or not (json.data is Dictionary):
		return false
	var d: Dictionary = json.data
	solved_ids = d.get("solved_ids", {}) if d.get("solved_ids") is Dictionary else {}
	solved_dailies = d.get("solved_dailies", {}) if d.get("solved_dailies") is Dictionary else {}
	saved_stitches = d.get("saved_stitches", {}) if d.get("saved_stitches") is Dictionary else {}
	saved_daily_stitches = d.get("saved_daily_stitches", {}) if d.get("saved_daily_stitches") is Dictionary else {}
	in_progress = d.get("in_progress", {}) if d.get("in_progress") is Dictionary else {}
	stitch_fps = d.get("stitch_fps", {}) if d.get("stitch_fps") is Dictionary else {}
	seen_tips = d.get("seen_tips", {}) if d.get("seen_tips") is Dictionary else {}
	music_enabled = bool(d.get("music_enabled", true))
	sound_enabled = bool(d.get("sound_enabled", true))
	haptics_enabled = bool(d.get("haptics_enabled", true))
	var loc_v: Variant = d.get("locale_override", "")
	locale_override = String(loc_v) if loc_v is String else ""
	return true

func _load_in_progress_file() -> void:
	if not FileAccess.file_exists(IN_PROGRESS_PATH):
		return
	var f := FileAccess.open(IN_PROGRESS_PATH, FileAccess.READ)
	if f == null:
		return
	var raw := f.get_as_text()
	f.close()
	if raw.is_empty():
		return
	var json := JSON.new()
	if json.parse(raw) == OK and json.data is Dictionary:
		in_progress = json.data

## Writes payload to tmp_path then renames over path. When bak_path is non-empty, the previous file is copied there first.
func _write_json_atomic(path: String, tmp_path: String, payload: Dictionary, bak_path: String = "") -> void:
	var json_str := JSON.stringify(payload)
	var f := FileAccess.open(tmp_path, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(json_str)
	f.flush()
	f.close()

	var tmp_abs := ProjectSettings.globalize_path(tmp_path)
	var save_abs := ProjectSettings.globalize_path(path)
	if not bak_path.is_empty() and FileAccess.file_exists(path):
		DirAccess.copy_absolute(save_abs, ProjectSettings.globalize_path(bak_path))
	if DirAccess.rename_absolute(tmp_abs, save_abs) != OK:
		var direct := FileAccess.open(path, FileAccess.WRITE)
		if direct != null:
			direct.store_string(json_str)
			direct.flush()
			direct.close()

func _save_in_progress_only() -> void:
	_write_json_atomic(IN_PROGRESS_PATH, IN_PROGRESS_TMP_PATH, in_progress)

func load_data() -> void:
	if not _try_load_file(SAVE_PATH):
		_try_load_file(SAVE_BAK_PATH)
	_load_in_progress_file()

func save_data() -> void:
	var payload := {
		"solved_ids": solved_ids,
		"solved_dailies": solved_dailies,
		"saved_stitches": saved_stitches,
		"saved_daily_stitches": saved_daily_stitches,
		"stitch_fps": stitch_fps,
		"seen_tips": seen_tips,
		"music_enabled": music_enabled,
		"sound_enabled": sound_enabled,
		"haptics_enabled": haptics_enabled,
		"locale_override": locale_override,
	}
	_write_json_atomic(SAVE_PATH, SAVE_TMP_PATH, payload, SAVE_BAK_PATH)
	_save_in_progress_only()

func save_in_progress(key: String, state: Dictionary) -> void:
	if state.is_empty():
		in_progress.erase(key)
	else:
		in_progress[key] = state.duplicate(true)
	_save_in_progress_only()

func get_in_progress(key: String) -> Dictionary:
	var val: Variant = in_progress.get(key, {})
	return val if val is Dictionary else {}

func clear_in_progress(key: String) -> void:
	if in_progress.has(key):
		in_progress.erase(key)
		_save_in_progress_only()

func complete_level(level_id: int, stitches: Dictionary = {}, progress_key: String = "", pattern_fp: String = "") -> void:
	if not progress_key.is_empty():
		in_progress.erase(progress_key)
	solved_ids[str(level_id)] = true
	if not stitches.is_empty():
		saved_stitches[str(level_id)] = stitches.duplicate(true)
		_set_fp("L%d" % level_id, pattern_fp)
	save_data()

func mark_solved(level_id: int, stitches: Dictionary = {}) -> void:
	solved_ids[str(level_id)] = true
	if not stitches.is_empty():
		saved_stitches[str(level_id)] = stitches.duplicate(true)
		stitch_fps.erase("L%d" % level_id)
	save_data()

func get_saved_stitches(level_id: int, lvl: Dictionary = {}) -> Dictionary:
	var val: Variant = saved_stitches.get(str(level_id), {})
	var st: Dictionary = val if val is Dictionary else {}
	if lvl.is_empty():
		return st
	return _stitches_if_current(st, String(stitch_fps.get("L%d" % level_id, "")), lvl)

func is_solved(level_id: int) -> bool:
	return bool(solved_ids.get(str(level_id), false))

func complete_daily(date_key: String, stitches: Dictionary = {}, progress_key: String = "", pattern_fp: String = "") -> void:
	if not progress_key.is_empty():
		in_progress.erase(progress_key)
	solved_dailies[date_key] = true
	if not stitches.is_empty():
		saved_daily_stitches[date_key] = stitches.duplicate(true)
		_set_fp("D%s" % date_key, pattern_fp)
	save_data()

func mark_daily_solved(date_key: String, stitches: Dictionary = {}) -> void:
	solved_dailies[date_key] = true
	if not stitches.is_empty():
		saved_daily_stitches[date_key] = stitches.duplicate(true)
		stitch_fps.erase("D%s" % date_key)
	save_data()

func get_saved_daily_stitches(date_key: String, lvl: Dictionary = {}) -> Dictionary:
	var val: Variant = saved_daily_stitches.get(date_key, {})
	var st: Dictionary = val if val is Dictionary else {}
	if lvl.is_empty():
		return st
	return _stitches_if_current(st, String(stitch_fps.get("D%s" % date_key, "")), lvl)

func _set_fp(fp_key: String, pattern_fp: String) -> void:
	if pattern_fp.is_empty():
		stitch_fps.erase(fp_key)
	else:
		stitch_fps[fp_key] = pattern_fp

static func _stitches_if_current(st: Dictionary, fp: String, lvl: Dictionary) -> Dictionary:
	if st.is_empty() or lvl.is_empty():
		return {}
	if not fp.is_empty():
		return st if fp == LevelCatalog.level_fingerprint(lvl) else {}
	# Legacy saves (before fingerprints): only trust them when they cover exactly the current cell set.
	var cells: Dictionary = lvl["cells"]
	if st.size() != cells.size():
		return {}
	for cell: Vector2i in cells.keys():
		if not st.has("%d,%d" % [cell.x, cell.y]):
			return {}
	return st

func is_daily_solved(date_key: String) -> bool:
	return bool(solved_dailies.get(date_key, false))

func has_seen_tip(tip_key: String) -> bool:
	return bool(seen_tips.get(tip_key, false))

func mark_tip_seen(tip_key: String) -> void:
	if not seen_tips.has(tip_key):
		seen_tips[tip_key] = true
		save_data()

func solved_count() -> int:
	var n := 0
	for lvl in LevelCatalog.get_all():
		if is_solved(int(lvl["id"])):
			n += 1
	return n

func solved_count_for_collection(col_id: String) -> int:
	var n := 0
	for lvl in LevelCatalog.get_collection_levels(col_id):
		if is_solved(int(lvl["id"])):
			n += 1
	return n

func next_unsolved_index() -> int:
	var all := LevelCatalog.get_all()
	for i in range(all.size()):
		if not is_solved(int(all[i]["id"])):
			return i
	return 0

func next_unsolved_index_for_collection(col_id: String) -> int:
	var lvls := LevelCatalog.get_collection_levels(col_id)
	for lvl in lvls:
		if not is_solved(int(lvl["id"])):
			return int(lvl["global_idx"])
	return int(lvls[0]["global_idx"]) if not lvls.is_empty() else 0
