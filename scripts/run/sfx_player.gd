class_name SfxPlayer
extends Node
## Plays art/sfx/*.wav through a small pool of players. The same sound cannot restart faster than MIN_GAP.

const VOICES := 8
const MIN_GAP := 0.05

var _players: Array[AudioStreamPlayer] = []
var _streams: Dictionary = {}
var _last: Dictionary = {}
var _next := 0


func _ready() -> void:
	for i in VOICES:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_players.append(p)


## Plays a sound at its volume from data/audio.json (balanced by loudness, plus master_db).
## volume_db is only used for a sound the file does not list.
func play(sound: String, volume_db: float = -6.0) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(_last.get(sound, -1.0)) < MIN_GAP:
		return
	_last[sound] = now
	if not _streams.has(sound):
		_streams[sound] = load("res://art/sfx/%s.wav" % sound)
	var p := _players[_next]
	_next = (_next + 1) % VOICES
	p.stream = _streams[sound]
	var audio := GameData.file("audio")
	var entry: Dictionary = audio["sounds"].get(sound, {})
	var setting := SaveData.volume(String(entry.get("category", "combat")))
	if setting <= 0.001:
		return  # muted in Settings
	p.volume_db = float(entry.get("volume_db", volume_db)) + float(audio.get("master_db", 0.0)) + linear_to_db(setting * setting)  # squared: sliders follow how loud it sounds
	p.play()
