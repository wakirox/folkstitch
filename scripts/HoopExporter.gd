class_name HoopExporter
extends RefCounted

## Renders a high-resolution 720x840 keepsake PNG of any completed embroidered hoop
## (maple desk + beechwood hoop + finished silk motif + Country/Motif Lora title + folklore note).
## On HTML5 Web, triggers an instant browser download; on Desktop/Mobile, saves to user://exports/.

static func _tr_key(key: String, fallback: String) -> String:
	var val := TranslationServer.translate(key)
	return fallback if val == key or val.is_empty() else val

static func _localized_lore(lvl: Dictionary) -> String:
	var lid := int(lvl.get("id", 0))
	if lid == 9000 and lvl.has("daily_region_idx"):
		return _tr_key("DAILY_LORE_%d" % int(lvl["daily_region_idx"]), String(lvl.get("lore", "")))
	if lid > 0 and lid != 9000:
		return _tr_key("LVL_%d_LORE" % lid, String(lvl.get("lore", "")))
	return String(lvl.get("lore", ""))

static func export_keepsake(host: Node, lvl: Dictionary, custom_stitches: Dictionary = {}) -> Dictionary:
	if host == null or not is_instance_valid(host) or not host.is_inside_tree():
		return {"ok": false, "location": "none", "message": "Host not in tree."}
	var vp := SubViewport.new()
	vp.size = Vector2i(720, 840)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	vp.transparent_bg = false
	host.add_child(vp)

	var root_ctrl := Control.new()
	root_ctrl.size = Vector2(720, 840)
	vp.add_child(root_ctrl)

	var bg := TextureRect.new()
	bg.size = Vector2(720, 840)
	bg.texture = FlossAtlas.get_oak_table()
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	root_ctrl.add_child(bg)

	var margin := MarginContainer.new()
	margin.size = Vector2(720, 840)
	margin.add_theme_constant_override("margin_left", 44)
	margin.add_theme_constant_override("margin_right", 44)
	margin.add_theme_constant_override("margin_top", 44)
	margin.add_theme_constant_override("margin_bottom", 40)
	root_ctrl.add_child(margin)

	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 12)
	margin.add_child(vb)

	var cid := String(lvl.get("collection", "romania"))
	var col := LevelCatalog.get_collection(cid)
	var col_name := _tr_key("COL_%s_NAME" % cid, String(col["name"]))
	var col_craft := _tr_key("COL_%s_CRAFT" % cid, String(col["craft"]))
	var kicker := Label.new()
	kicker.text = "HALF-STITCH · %s · %s" % [col_name.to_upper(), col_craft.to_upper()]
	kicker.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_ui(kicker, 16, CraftStyle.COL_CRIMSON, true)
	vb.add_child(kicker)

	var title := Label.new()
	title.text = String(lvl.get("title", "Folk Motif"))
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	CraftStyle.apply_serif(title, 38, CraftStyle.COL_INK)
	vb.add_child(title)

	var hoop_center := CenterContainer.new()
	hoop_center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(hoop_center)

	var prev := MiniPreview.new()
	prev.custom_minimum_size = Vector2(510, 510)
	prev.configure(lvl, true, true, false, custom_stitches)
	hoop_center.add_child(prev)

	var lore_txt := _localized_lore(lvl)
	if not lore_txt.is_empty():
		var lore := Label.new()
		lore.text = lore_txt
		lore.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lore.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		CraftStyle.apply_ui(lore, 18, CraftStyle.COL_INK_SOFT, false)
		vb.add_child(lore)

	# Wait 2 frames for SubViewport GPU render (guarded against host/vp teardown!)
	var tree := host.get_tree()
	await tree.process_frame
	if not is_instance_valid(host) or not host.is_inside_tree() or not is_instance_valid(vp):
		if is_instance_valid(vp):
			vp.queue_free()
		return {"ok": false, "location": "none", "message": "Export cancelled."}
	await tree.process_frame
	if not is_instance_valid(host) or not host.is_inside_tree() or not is_instance_valid(vp):
		if is_instance_valid(vp):
			vp.queue_free()
		return {"ok": false, "location": "none", "message": "Export cancelled."}

	var img := vp.get_texture().get_image()
	vp.queue_free()

	if img == null:
		return {"ok": false, "location": "none", "message": "Could not render keepsake."}

	var slug := String(lvl.get("title", "motif")).to_lower().replace(" ", "_")
	var safe_slug := ""
	for i in range(slug.length()):
		var ch := slug.substr(i, 1)
		if (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9") or ch == "_":
			safe_slug += ch
	if safe_slug.is_empty():
		safe_slug = "motif"
	var fname := "half_stitch_%s_%s.png" % [cid, safe_slug]

	if OS.has_feature("web"):
		var png_buf := img.save_png_to_buffer()
		JavaScriptBridge.download_buffer(png_buf, fname, "image/png")
		return {"ok": true, "location": "web", "message": "Downloaded %s!" % fname, "bytes": png_buf.size()}

	# On iOS, write into Documents/HalfStitch (exposed in the iOS Files app via UIFileSharingEnabled)
	# and trigger native Share sheet plugin if installed.
	if OS.has_feature("ios"):
		var docs_base := OS.get_system_dir(OS.SYSTEM_DIR_DOCUMENTS)
		if not docs_base.is_empty():
			var docs_dir := docs_base.path_join("HalfStitch")
			if DirAccess.make_dir_recursive_absolute(docs_dir) == OK:
				var ios_path := docs_dir.path_join(fname)
				if img.save_png(ios_path) == OK:
					_try_native_share(ios_path, String(lvl.get("title", "Half-Stitch")))
					return {"ok": true, "location": "pictures", "message": "Saved to Files/HalfStitch!", "path": ios_path}

	# On Android, save to private cache & trigger native MediaStore/Share plugin if installed;
	# otherwise try Pictures/HalfStitch on devices where writable, falling back cleanly to user://exports/.
	if OS.has_feature("android"):
		var pic_base := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES)
		if not pic_base.is_empty():
			var pic_dir := pic_base.path_join("HalfStitch")
			if DirAccess.make_dir_recursive_absolute(pic_dir) == OK:
				var android_path := pic_dir.path_join(fname)
				if img.save_png(android_path) == OK:
					_try_native_share(android_path, String(lvl.get("title", "Half-Stitch")))
					return {"ok": true, "location": "pictures", "message": "Saved to Pictures/HalfStitch!", "path": android_path}

	DirAccess.make_dir_recursive_absolute("user://exports")
	var out_path := "user://exports/" + fname
	var err := img.save_png(out_path)
	if err != OK:
		return {"ok": false, "location": "none", "message": "Save failed (err %d)" % err}
	var abs_out := ProjectSettings.globalize_path(out_path)
	if OS.has_feature("android") or OS.has_feature("ios"):
		if _try_native_share(abs_out, String(lvl.get("title", "Half-Stitch"))):
			return {"ok": true, "location": "pictures", "message": "Shared keepsake PNG!", "path": out_path}
	return {"ok": true, "location": "app", "message": "Saved keepsake PNG!", "path": out_path}

static func _try_native_share(abs_path: String, title_txt: String) -> bool:
	for sname: Variant in ["GodotShare", "Share", "NativeShare"]:
		if Engine.has_singleton(sname):
			var plugin: Object = Engine.get_singleton(sname)
			if plugin.has_method("sharePic"):
				plugin.call("sharePic", abs_path, title_txt, "Half-Stitch", title_txt)
				return true
			if plugin.has_method("share_image"):
				plugin.call("share_image", abs_path, title_txt)
				return true
	return false
