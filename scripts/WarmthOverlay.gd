class_name WarmthOverlay
extends Control

## Subtle living craft-table atmosphere: soft sunlit diagonal window glow and
## 14 dreamy golden dust motes drifting lazily across the warm maple desk.
## Purely non-blocking (MOUSE_FILTER_IGNORE) and ultra-lightweight.

const REDRAW_INTERVAL := 0.08  # ~12.5 Hz: smooth for slow dust motes, gentle on mobile battery

var _t: float = 0.0
var _accum: float = 0.0
var _paused: bool = false
var _motes: Array[Dictionary] = []
var _sun_pts: PackedVector2Array = PackedVector2Array()
var _sun_cols: PackedColorArray = PackedColorArray([
	Color(1.0, 0.96, 0.84, 0.09),
	Color(1.0, 0.96, 0.84, 0.02),
	Color(1.0, 0.96, 0.84, 0.00),
	Color(1.0, 0.96, 0.84, 0.04),
])

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261209
	for i in range(14):
		_motes.append({
			"nx": rng.randf(),
			"ny": rng.randf(),
			"vx": rng.randf_range(0.004, 0.011),
			"vy": rng.randf_range(-0.008, -0.003),
			"r": rng.randf_range(1.6, 3.8),
			"phase": rng.randf_range(0.0, TAU),
			"spd": rng.randf_range(0.6, 1.3),
		})
	_rebuild_sun_poly()
	_sync_process()

func set_paused(paused: bool) -> void:
	if _paused == paused:
		return
	_paused = paused
	_sync_process()

func _sync_process() -> void:
	set_process(not _paused and is_visible_in_tree())

func _rebuild_sun_poly() -> void:
	var w := size.x
	var h := size.y
	if w <= 0.0 or h <= 0.0:
		_sun_pts = PackedVector2Array()
		return
	_sun_pts = PackedVector2Array([
		Vector2(0.0, 0.0),
		Vector2(w * 0.72, 0.0),
		Vector2(w * 0.28, h * 0.65),
		Vector2(0.0, h * 0.42),
	])

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_rebuild_sun_poly()
		queue_redraw()
	elif what == NOTIFICATION_VISIBILITY_CHANGED:
		_sync_process()

func _process(delta: float) -> void:
	_t += delta
	_accum += delta
	if _accum < REDRAW_INTERVAL:
		return
	var step := _accum
	_accum = 0.0
	for m in _motes:
		m["nx"] = fposmod(float(m["nx"]) + float(m["vx"]) * step, 1.0)
		m["ny"] = fposmod(float(m["ny"]) + float(m["vy"]) * step, 1.0)
	queue_redraw()

func _draw() -> void:
	var w := size.x
	var h := size.y
	if w <= 0.0 or h <= 0.0:
		return
	if _sun_pts.size() == 4:
		draw_polygon(_sun_pts, _sun_cols)

	# Dreamy drifting golden sunlight motes
	for m in _motes:
		var shimmer := 0.35 + 0.65 * (0.5 + 0.5 * sin(_t * float(m["spd"]) + float(m["phase"])))
		var pos := Vector2(float(m["nx"]) * w, float(m["ny"]) * h)
		var r := float(m["r"])
		draw_circle(pos, r * 2.1, Color(1.0, 0.93, 0.72, 0.06 * shimmer))
		draw_circle(pos, r, Color(1.0, 0.97, 0.86, 0.16 * shimmer))
