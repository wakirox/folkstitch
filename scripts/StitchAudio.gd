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

var enabled: bool = true
var music_enabled: bool = true
var _app_paused: bool = false
var _players: Array[AudioStreamPlayer] = []
var _bgm_player: AudioStreamPlayer = null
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
	_bgm_player.volume_db = -17.0
	add_child(_bgm_player)
	if music_enabled and not _app_paused and not _is_dummy_audio():
		_bgm_player.play()

func _exit_tree() -> void:
	if _bgm_tween != null and _bgm_tween.is_valid():
		_bgm_tween.kill()
	_bgm_tween = null
	if _bgm_player != null:
		_bgm_player.stop()
		_bgm_player.stream = null
	for p in _players:
		if p != null:
			p.stop()
			p.stream = null

func set_app_paused(paused: bool) -> void:
	if _app_paused == paused:
		return
	_app_paused = paused
	if _bgm_player == null:
		return
	if paused:
		_bgm_player.stream_paused = true
		for p in _players:
			if p.playing:
				p.stop()
	else:
		_bgm_player.stream_paused = false
		if music_enabled and not _bgm_player.playing and not _is_dummy_audio():
			_bgm_player.volume_db = -17.0
			_bgm_player.play()

func set_music_enabled(on: bool) -> void:
	music_enabled = on
	if _bgm_player == null:
		return
	if _bgm_tween != null and _bgm_tween.is_valid():
		_bgm_tween.kill()
	_bgm_tween = null
	if on:
		if _app_paused or _is_dummy_audio():
			return
		if not _bgm_player.playing:
			_bgm_player.volume_db = -36.0
			_bgm_player.play()
		_bgm_player.stream_paused = false
		_bgm_tween = create_tween()
		_bgm_tween.tween_property(_bgm_player, "volume_db", -17.0, 0.55)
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
