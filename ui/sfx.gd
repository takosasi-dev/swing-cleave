# 効果音の再生。audio/*.wav を読み、プレイヤーを順繰りに使って重ねて鳴らす。同じ音は同じフレームに 1 回だけ(共通 §4)。
# 知らない名前・読めないファイルは音なしで続ける。鳴らすのは効果音の母線(設定の「効果音の音量」が掛かる)。
# 写し元: parry-duel の audio/sfx.gd(コミット df8197f)。unlock(Web 用)を外し、同じフレームの重ねを止める形を足した。
extends Node

const B := preload("res://core/balance.gd")

const NAMES: Array = ["attach", "detach", "whiff", "tier_up", "tier_down", "fall", "cut", "bounce_off", "hurt", "slash", "shot",
	"checkpoint", "course_clear", "telegraph", "boss_hit", "boss_down", "rope_snap", "bullet_cut"]
# 何度も続けて鳴る音は、鳴らすたびに音程を少しだけ揺らす(同じ音の機械っぽさを消す。段の音程とゴール・チェックポイントの音は揺らさない)
const WOBBLE: Array = ["attach", "detach", "whiff", "cut", "bounce_off", "slash", "shot", "telegraph", "bullet_cut", "rope_snap"]
const VOICES := 8  # 1 つのプレイヤーで重ねると pitch_scale が鳴っている音まで動くので、分けて持つ

var dir := "res://audio/"
var volume := 75  # 0〜100
var played := 0  # 再生を始めた回数(テストが読む)

var _streams := {}
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _this_frame := {}  # このフレームに鳴らした名前
var _frame := -1
var _rng := RandomNumberGenerator.new()  # 音程の揺らしだけ(画面の物。core の乱数とは別)


## 効果音と曲の母線(B.SFX_BUS・B.BGM_BUS)を、無ければ Master の下に足す(設定の 2 行の音量はこの 2 本に掛ける)。何度呼んでも 1 本ずつ。
static func ensure_buses() -> void:
	for bus: String in [B.SFX_BUS, B.BGM_BUS]:
		if AudioServer.get_bus_index(bus) < 0:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, bus)
			AudioServer.set_bus_send(i, "Master")


## 母線の音量を 0〜1 で(0 は消す)。
static func set_bus_level(bus: String, v: float) -> void:
	ensure_buses()
	var i := AudioServer.get_bus_index(bus)
	AudioServer.set_bus_mute(i, v <= 0.0)
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v, 0.001)))


func _ready() -> void:
	ensure_buses()
	for sound_name: String in NAMES:
		var path := dir + sound_name + ".wav"
		if ResourceLoader.exists(path):
			var stream := load(path) as AudioStream
			if stream != null:
				_streams[sound_name] = stream
	for i in VOICES:
		var voice := AudioStreamPlayer.new()
		voice.bus = B.SFX_BUS
		add_child(voice)
		_voices.append(voice)
	set_volume(volume)


# 2 乗で dB に直す(100 → 0 dB、75 → −5 dB、50 → −12 dB)。0 は play が鳴らさない。
func set_volume(percent: int) -> void:
	volume = clampi(percent, 0, 100)
	var db := linear_to_db(pow(volume / 100.0, 2.0)) if volume > 0 else -80.0
	for voice in _voices:
		voice.volume_db = db


func play(sound_name: String, semitones: int = 0) -> void:
	var frame := Engine.get_process_frames()
	if frame != _frame:
		_frame = frame
		_this_frame.clear()
	if volume <= 0 or not _streams.has(sound_name) or _this_frame.has(sound_name):
		return
	_this_frame[sound_name] = true
	var voice := _voices[_next]
	_next = (_next + 1) % VOICES
	voice.stream = _streams[sound_name]
	var cents := _rng.randf_range(-B.SFX_WOBBLE_CENTS, B.SFX_WOBBLE_CENTS) if sound_name in WOBBLE else 0.0
	voice.pitch_scale = pow(2.0, (semitones + cents / 100.0) / 12.0)
	voice.play()
	played += 1
