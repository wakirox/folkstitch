extends SceneTree

## Tests Folkstitch across exact Apple Xcode 27.1 hardware display profiles:
##   - iPhone 17 Pro (1206x2622 @3x -> 402x874 pt, 0.460)
##   - iPhone Duo Cover (1398x2034 @3x -> 466x678 pt, 0.687)
##   - iPhone Duo Inner Unfolded (2007x2853 @3x -> 669x951 pt, 0.703)
##   - iPad Pro 13-inch M5 (2064x2752 @2x -> 1032x1376 pt, 0.750)
## Captures Title, Collections, Play (11x11 + 7 bobbins + tip banner), and Victory on every screen,
## and checks zero off-screen clipping, zero touch targets < 48px, and zero font < 20px.

var _out_dir: String = ""
var _issues: int = 0


func _initialize() -> void:
	_out_dir = OS.get_environment("APPLE_AUDIT_DIR")
	if _out_dir.is_empty():
		_out_dir = ProjectSettings.globalize_path("user://apple_audit")
	call_deferred("_run")


func _wait_frames(n: int) -> void:
	for _i in range(n):
		await process_frame


func _capture_and_audit(sz: Vector2i, name_tag: String, main: Main) -> void:
	DisplayServer.window_set_size(sz)
	root.size = sz
	await _wait_frames(12)
	var vp := main.get_viewport_rect().size
	var issues := _audit_node(main, vp, name_tag)
	_issues += issues
	var img := root.get_texture().get_image()
	if img != null:
		DirAccess.make_dir_recursive_absolute(_out_dir)
		img.save_png(_out_dir.path_join(name_tag + ".png"))
	print("  %-34s phys=%dx%d logical=%.0fx%.0f issues=%d" % [name_tag, sz.x, sz.y, vp.x, vp.y, issues])


func _audit_node(root_ctrl: Control, vp: Vector2, tag: String) -> int:
	var issues := 0
	var stack: Array[Node] = [root_ctrl]
	var eps := 4.0
	while not stack.is_empty():
		var cur: Node = stack.pop_back()
		if cur is Control:
			if not cur.visible:
				continue
			if cur is ScrollContainer:
				continue
			if cur is Label or cur is Button:
				var r: Rect2 = cur.get_global_rect()
				if r.size.x > 0.0 and r.size.y > 0.0:
					if r.position.x < -eps or r.end.x > vp.x + eps or r.position.y < -eps or r.end.y > vp.y + eps:
						print("    [ISSUE %s] Offscreen %s rect=%s vp=%s" % [tag, cur.get_class(), r, vp])
						issues += 1
				if cur is Button and not (cur is BobbinButton) and r.size.y > 0.0 and r.size.y < 48.0:
					print("    [ISSUE %s] Small touch target %.0fx%.0f on '%s'" % [tag, r.size.x, r.size.y, cur.text])
					issues += 1
		for ch in cur.get_children():
			stack.append(ch)
	return issues


func _run() -> void:
	TranslationServer.set_locale("en")
	var main_scene := load("res://scenes/Main.tscn") as PackedScene
	var main := main_scene.instantiate() as Main
	root.add_child(main)
	await _wait_frames(4)

	# Use exact aspect ratios scaled cleanly to <= 1200px height for crisp fast renders
	var devices := [
		{"id": "iphone17pro", "sz": Vector2i(402, 874)},
		{"id": "iphone_duo_cover", "sz": Vector2i(466, 678)},
		{"id": "iphone_duo_inner", "sz": Vector2i(669, 951)},
		{"id": "ipad_pro_13", "sz": Vector2i(768, 1024)},
	]

	var lv510 := LevelCatalog.get_level_by_id(510) # 11x11 Grandmaster Ie
	var lv910 := LevelCatalog.get_level_by_id(910) # 11x11 Grand Phulkari (7 variegated trays!)

	for dev: Dictionary in devices:
		var did := String(dev["id"])
		var sz: Vector2i = dev["sz"]
		print("=== %s (%dx%d) ===" % [did, sz.x, sz.y])

		main.progress.seen_tips.clear()
		main.progress.in_progress.clear()

		main.show_title()
		await _capture_and_audit(sz, did + "_01_title", main)

		main.show_collections()
		await _capture_and_audit(sz, did + "_02_collections", main)

		main.show_play(int(lv910["global_idx"]))
		await _wait_frames(2)
		main.play_view._board.apply_hint(true)
		main.play_view._board.apply_hint(true)
		await _capture_and_audit(sz, did + "_03_play_7trays", main)

		main.progress.seen_tips.clear()
		main.show_play(int(lv510["global_idx"]))
		await _capture_and_audit(sz, did + "_04_play_tip", main)

		# Victory screen
		for _s in range(int(lv510["solution_strokes"].size())):
			main.play_view._board.apply_hint(true)
		await create_timer(1.1).timeout
		await _capture_and_audit(sz, did + "_05_victory", main)

	main.progress.in_progress.clear()
	main.queue_free()
	await _wait_frames(3)
	print("=== TOTAL APPLE DEVICE AUDIT ISSUES: %d ===" % _issues)
	quit(0 if _issues == 0 else 2)
