extends SceneTree

## Captures 6 crisp, in-use gameplay showcase frames directly from the live Folkstitch engine
## at exact native aspect ratios for iPhone 6.9" (880x1912 -> 1320x2868), Google Play Phone (1080x1920),
## and iPad 13" (1536x2048 -> 2064x2752). Every screenshot shows real active gameplay (Guideline 2.3.3).

var _out_dir: String = ""


func _initialize() -> void:
	_out_dir = OS.get_environment("FOLKSTITCH_STORE_RAW_DIR")
	if _out_dir.is_empty():
		_out_dir = ProjectSettings.globalize_path("user://store_raw")
	call_deferred("_run")


func _wait_frames(n: int) -> void:
	for _i in range(n):
		await process_frame


func _capture(sz: Vector2i, sub: String, filename: String) -> void:
	DisplayServer.window_set_size(sz)
	root.size = sz
	await _wait_frames(12)
	var img := root.get_texture().get_image()
	if img != null:
		var folder := _out_dir.path_join(sub)
		DirAccess.make_dir_recursive_absolute(folder)
		var path := folder.path_join(filename)
		img.save_png(path)
		print("  Raw capture: %s/%s (%dx%d)" % [sub, filename, img.get_width(), img.get_height()])


func _run() -> void:
	TranslationServer.set_locale("en")
	var main_scene := load("res://scenes/Main.tscn") as PackedScene
	var main := main_scene.instantiate() as Main
	root.add_child(main)
	await _wait_frames(4)

	var profiles := [
		{"name": "iphone69", "sz": Vector2i(880, 1912)},
		{"name": "iphone_duo", "sz": Vector2i(1338, 1902)},
		{"name": "phone", "sz": Vector2i(1080, 1920)},
		{"name": "ipad", "sz": Vector2i(1536, 2048)},
	]

	for prof: Dictionary in profiles:
		var pname := String(prof["name"])
		var sz: Vector2i = prof["sz"]

		main.progress.solved_ids.clear()
		main.progress.saved_stitches.clear()
		main.progress.in_progress.clear()
		main.progress.seen_tips = {
			"classic": true, "beads": true, "mirror": true, "quad": true, "variegated": true,
			"cutwork": true, "pins": true, "contrast": true, "chalk": true,
		}

		# Shot 01 (Lead Hero): Active Classic Cross-Stitch Mid-Swipe (#15 Pomul Vieții)
		var lv15 := LevelCatalog.get_level_by_id(15)
		main.show_play(int(lv15["global_idx"]))
		await _wait_frames(3)
		for _s in range(6):
			main.play_view._board.apply_hint(true)
		var b1 := main.play_view._board
		var next_st: Dictionary = {}
		for st: Dictionary in lv15["solution_strokes"]:
			var cs: Array = st["cells"]
			if cs.size() >= 3:
				var c0: Vector2i = cs[0]
				var c1: Vector2i = cs[1]
				var du := c1.x - c0.x
				var dv := c1.y - c0.y
				var ev := b1._evaluate_move(c0, du, dv, cs.size(), String(st["color"]))
				if bool(ev["valid"]) and int(ev["lock_count"]) >= 1:
					next_st = {"c0": c0, "du": du, "dv": dv, "bk": LevelCatalog.bobbin_key(String(st["color"]), cs.size())}
					break
		if not next_st.is_empty():
			b1.set_demo_drag(next_st["c0"], int(next_st["du"]), int(next_st["dv"]), String(next_st["bk"]))
		await _capture(sz, pname, "01_swipe_drag.png")
		b1.clear_demo_drag()

		# Shot 02: Variegated Multi-Tone Floss (#513 Tri-Tone Loom)
		var lv513 := LevelCatalog.get_level_by_id(513)
		main.progress.in_progress.clear()
		main.show_play(int(lv513["global_idx"]))
		await _wait_frames(3)
		main.play_view._board.apply_hint(true)
		main.play_view._board.apply_hint(true)
		main.play_view._board.apply_hint(true)
		main.play_view._board.set_demo_drag(Vector2i(1, 5), 0, -1, "BBYYRR:6")
		await _capture(sz, pname, "02_variegated.png")
		main.play_view._board.clear_demo_drag()

		# Shot 03: Four-Craft Grandmaster showcasing Reticella Cutwork, Pearl Sewing Pins, Contrast Beads & Chalk Dots!
		var lv532 := LevelCatalog.get_level_by_id(532)
		main.progress.in_progress.clear()
		main.show_play(int(lv532["global_idx"]))
		await _wait_frames(3)
		for _s in range(6):
			main.play_view._board.apply_hint(true)
		await _capture(sz, pname, "03_beads.png")

		# Shot 04: 4-Way Mirror Symmetry (#910 Grand Phulkari)
		var lv910 := LevelCatalog.get_level_by_id(910)
		main.progress.in_progress.clear()
		main.show_play(int(lv910["global_idx"]))
		await _wait_frames(3)
		for _s in range(5):
			main.play_view._board.apply_hint(true)
		await _capture(sz, pname, "04_mirror_4x.png")

		# Shot 05: 14 World Heritage Collections Shelf (with Japan completed to showcase glanceable flat cards!)
		for lvl_j: Dictionary in LevelCatalog.get_collection_levels("japan"):
			main.progress.solved_ids[str(int(lvl_j["id"]))] = true
		main.show_collections()
		await _wait_frames(4)
		await _capture(sz, pname, "05_collections.png")
		main.progress.solved_ids.clear()

		# Shot 06: Folk Lore Victory Card (#30 Ia Românească)
		var lv30 := LevelCatalog.get_level_by_id(30)
		main.progress.in_progress.clear()
		main.show_play(int(lv30["global_idx"]))
		await _wait_frames(2)
		for _s in range(int(lv30["solution_strokes"].size())):
			main.play_view._board.apply_hint(true)
		await create_timer(1.2).timeout
		await _wait_frames(6)
		await _capture(sz, pname, "06_victory.png")

	main.progress.solved_ids.clear()
	main.progress.in_progress.clear()
	main.queue_free()
	await _wait_frames(3)
	print("DONE: All raw iPhone 6.9, Play phone, and iPad store shots captured!")
	quit(0)
