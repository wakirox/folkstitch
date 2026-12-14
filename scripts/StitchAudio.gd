class_name StitchAudio
extends Node

## Studio 44.1 kHz stereo cozy-craft audio engine for Half-Stitch.
## Plays organic silk-through-linen ASMR swishes, warm F-major pentatonic rosewood marimba
## cross-lock chimes, hollow maple bobbin clicks, muted hoop knocks, and a plucked harp win bloom.

const SFX_STITCH := [
	preload("res://assets/audio/sfx_stitch_0.wav"),
	preload("res://assets/audio/sfx_stitch_1.wav"),
	preload("res://assets/audio/sfx_stitch_2.wav"),
	preload("res://assets/audio/sfx_stitch_3.wav"),
]

const SFX_LOCK := [
	preload("res://assets/audio/sfx_lock_0.wav"),
	preload("res://assets/audio/sfx_lock_1.wav"),
	preload("res://assets/audio/sfx_lock_2.wav"),
	preload("res://assets/audio/sfx_lock_3.wav"),
	preload("res://assets/audio/sfx_lock_4.wav"),
	preload("res://assets/audio/sfx_lock_5.wav"),
]

const SFX_BOBBIN := preload("res://assets/audio/sfx_bobbin.wav")
const SFX_UI_TAP := preload("res://assets/audio/sfx_ui_tap.wav")
const SFX_UNPICK := preload("res://assets/audio/sfx_unpick.wav")
const SFX_REJECT := preload("res://assets/audio/sfx_reject.wav")
const SFX_WIN := preload("res://assets/audio/sfx_win.wav")
const BGM_COZY := preload("res://assets/audio/bgm_cozy_loom.ogg")

const BGM_VOL_DB := -17.0
const BGM_TRACKS := {
	"home": "res://assets/audio/bgm_cozy_loom.ogg",
	"romania": "res://assets/audio/bgm_romania.ogg",
	"japan": "res://assets/audio/bgm_japan.ogg",
	"norway": "res://assets/audio/bgm_norway.ogg",
	"mexico": "res://assets/audio/bgm_mexico.ogg",
	"morocco": "res://assets/audio/bgm_morocco.ogg",
	"ukraine": "res://assets/audio/bgm_ukraine.ogg",
	"peru": "res://assets/audio/bgm_peru.ogg",
	"greece": "res://assets/audio/bgm_greece.ogg",
	"india": "res://assets/audio/bgm_india.ogg",
	"italy": "res://assets/audio/bgm_italy.ogg",
	"hungary": "res://assets/audio/bgm_hungary.ogg",
	"scotland": "res://assets/audio/bgm_scotland.ogg",
	"portugal": "res://assets/audio/bgm_portugal.ogg",
	"master": "res://assets/audio/bgm_master.ogg",
}

var enabled: bool = true
var music_enabled: bool = true
var current_theme: String = "home"
var _app_paused: bool = false
var _players: Array[AudioStreamPlayer] = []
var _bgm_player: AudioStreamPlayer = null
var _bgm_alt: AudioStreamPlayer = null
var _bgm_tween: Tween = null
var _pool_idx: int = 0

func _is_dummy_audio() -> bool:
	return AudioServer.get_driver_name() == "Dummy"

func _ready() -> void:
	for i in range(12):
		var p := AudioStreamPlayer.new()
		p.volume_db = -6.0
		add_child(p)
		_players.append(p)
	_bgm_player = AudioStreamPlayer.new()
	_bgm_player.stream = BGM_COZY
	_bgm_player.volume_db = BGM_VOL_DB
	add_child(_bgm_player)
	_bgm_alt = AudioStreamPlayer.new()
	_bgm_alt.volume_db = -46.0
	add_child(_bgm_alt)
	if music_enabled and not _app_paused and not _is_dummy_audio():
		_bgm_player.play()

func _exit_tree() -> void:
	if _bgm_tween != null and _bgm_tween.is_valid():
		_bgm_tween.kill()
	_bgm_tween = null
	for bp: AudioStreamPlayer in [_bgm_player, _bgm_alt]:
		if bp != null:
			bp.stop()
			bp.stream = null
	for p in _players:
		if p != null:
			p.stop()
			p.stream = null

func _load_theme_stream(theme_id: String) -> AudioStream:
	if theme_id == "home":
		return BGM_COZY
	var path := String(BGM_TRACKS.get(theme_id, BGM_TRACKS["home"]))
	var res := load(path) as AudioStream
	return res if res != null else BGM_COZY

func set_bgm_theme(theme_id: String, crossfade_sec: float = 1.1) -> void:
	var target := theme_id if BGM_TRACKS.has(theme_id) else "home"
	if target == current_theme:
		return
	current_theme = target
	if _bgm_player == null:
		return
	if _bgm_tween != null and _bgm_tween.is_valid():
		_bgm_tween.kill()
	_bgm_tween = null
	if _bgm_alt != null:
		_bgm_alt.stop()
		_bgm_alt.stream = null

	var next_stream := _load_theme_stream(target)
	if not music_enabled or _app_paused or _is_dummy_audio():
		_bgm_player.stop()
		_bgm_player.stream = next_stream
		_bgm_player.volume_db = BGM_VOL_DB
		return

	if not _bgm_player.playing or _bgm_alt == null or crossfade_sec <= 0.05:
		_bgm_player.stream = next_stream
		_bgm_player.volume_db = BGM_VOL_DB
		_bgm_player.stream_paused = false
		_bgm_player.play()
		return

	# Swap decks so the outgoing track fades smoothly while the incoming country theme rises!
	var outgoing := _bgm_player
	var incoming := _bgm_alt
	_bgm_player = incoming
	_bgm_alt = outgoing

	incoming.stop()
	incoming.stream = next_stream
	incoming.volume_db = -42.0
	incoming.stream_paused = false
	incoming.play()

	_bgm_tween = create_tween().set_parallel(true)
	_bgm_tween.tween_property(incoming, "volume_db", BGM_VOL_DB, crossfade_sec).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_bgm_tween.tween_property(outgoing, "volume_db", -46.0, crossfade_sec).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	_bgm_tween.chain().tween_callback(func() -> void:
		if outgoing != null and is_instance_valid(outgoing) and outgoing != _bgm_player:
			outgoing.stop()
			outgoing.stream = null
	)

func set_app_paused(paused: bool) -> void:
	if _app_paused == paused:
		return
	_app_paused = paused
	if _bgm_player == null:
		return
	if paused:
		if _bgm_tween != null and _bgm_tween.is_valid():
			_bgm_tween.kill()
		_bgm_tween = null
		_bgm_player.stream_paused = true
		_bgm_player.volume_db = BGM_VOL_DB
		if _bgm_alt != null and _bgm_alt.playing:
			_bgm_alt.stop()
			_bgm_alt.stream = null
		for p in _players:
			if p.playing:
				p.stop()
	else:
		_bgm_player.volume_db = BGM_VOL_DB
		_bgm_player.stream_paused = false
		if music_enabled and not _bgm_player.playing and not _is_dummy_audio():
			_bgm_player.play()

func set_music_enabled(on: bool) -> void:
	music_enabled = on
	if _bgm_player == null:
		return
	if _bgm_tween != null and _bgm_tween.is_valid():
		_bgm_tween.kill()
	_bgm_tween = null
	if _bgm_alt != null:
		_bgm_alt.stop()
		_bgm_alt.stream = null
	if on:
		if _app_paused or _is_dummy_audio():
			return
		if not _bgm_player.playing:
			_bgm_player.volume_db = -36.0
			_bgm_player.play()
		_bgm_player.stream_paused = false
		_bgm_tween = create_tween()
		_bgm_tween.tween_property(_bgm_player, "volume_db", BGM_VOL_DB, 0.55)
	else:
		if _bgm_player.playing:
			_bgm_tween = create_tween()
			_bgm_tween.tween_property(_bgm_player, "volume_db", -42.0, 0.35)
			_bgm_tween.tween_callback(func() -> void:
				if not music_enabled and _bgm_player != null:
					_bgm_player.stop()
			)

func _play_stream(stream: AudioStream, vol_db: float = -6.0, pitch: float = 1.0) -> void:
	if not enabled or _app_paused or _is_dummy_audio() or _players.is_empty() or stream == null:
		return
	var p := _players[_pool_idx]
	_pool_idx = (_pool_idx + 1) % _players.size()
	p.stream = stream
	p.volume_db = vol_db
	p.pitch_scale = pitch
	p.play()

func play_zip(step_idx: int) -> void:
	var idx := clampi(step_idx % SFX_STITCH.size(), 0, SFX_STITCH.size() - 1)
	var micro := randf_range(0.94, 1.01) + clampf(float(step_idx) * 0.008, 0.0, 0.04)
	_play_stream(SFX_STITCH[idx], -6.5, micro)

func play_cross_pop(chain_idx: int) -> void:
	var idx := clampi(chain_idx, 0, SFX_LOCK.size() - 1)
	_play_stream(SFX_LOCK[idx], -4.5, 1.0)

func play_bobbin() -> void:
	_play_stream(SFX_BOBBIN, -7.5, randf_range(0.96, 1.05))

func play_ui_tap() -> void:
	_play_stream(SFX_UI_TAP, -9.5, randf_range(0.97, 1.03))

func play_unpick() -> void:
	_play_stream(SFX_UNPICK, -6.5, randf_range(0.97, 1.03))

func play_reject() -> void:
	_play_stream(SFX_REJECT, -7.0, randf_range(0.97, 1.03))

func play_win() -> void:
	_play_stream(SFX_WIN, -3.5, 1.0)
