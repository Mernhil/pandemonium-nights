class_name WarBanner
extends Node2D
## Crusader subclass (companion): every few seconds you plant a war banner that strikes nearby enemies
## and pulls them in. L3 it pulses and slows; L5 +1 banner; L6 near a banner you deal 40% more damage.

const PART := "crusader_banner"

var combat: Combat
var _banners: Array[Dictionary] = []  # {pos, left, sprite, attack_left}
var _left := 1.0
var _bonus_on := false


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _process(delta: float) -> void:
	if GameState.has(PART):
		_left -= delta
		if _left <= 0.0:
			_left = _m(1, "tune_every") * GameState.pct("cooldown_pct")
			plant(combat.player.position + Vector2(randf_range(-20, 20), 14))
	var radius := _m(1, "tune_radius") * GameState.spct(PART, "size") * GameState.pct("area_pct")
	var near := false
	for i in range(_banners.size() - 1, -1, -1):
		var b := _banners[i]
		b["left"] = float(b["left"]) - delta
		var s: AnimatedSprite2D = b["sprite"]
		if float(b["left"]) <= 0.0:
			s.queue_free()
			_banners.remove_at(i)
			continue
		s.modulate.a = clampf(float(b["left"]), 0.0, 1.0)
		if combat.player.position.distance_to(b["pos"]) <= radius:
			near = true
		b["attack_left"] = float(b["attack_left"]) - delta
		if float(b["attack_left"]) <= 0.0:
			b["attack_left"] = _m(1, "tune_attack_every") / GameState.spct(PART, "attack_speed")
			for e in combat.enemies.query_circle(b["pos"], radius):
				combat.hit(e, _m(1, "tune_damage") * GameState.spct(PART, "damage"), "banner", "", false, false)
				e.push = ((b["pos"] as Vector2) - e.pos).normalized() * _m(1, "tune_pull")
				if GameState.has(PART, 3):
					e.apply_slow(_m(3, "tune_slow"), 1.1)
	var want := near and GameState.has(PART, 6)
	if want != _bonus_on:
		_bonus_on = want
		if want:
			GameState.add_mods({"damage_pct": _m(6, "tune_bonus")})
		else:
			GameState.remove_mods({"damage_pct": _m(6, "tune_bonus")})


## Plants a banner (also used by Dawnbreaker's slams; from Dawnbreaker L3 every banner is a sun standard).
func plant(at: Vector2) -> void:
	var max_n := 1 + int(GameState.sstat(PART, "count"))
	while _banners.size() >= max_n:
		var old: Dictionary = _banners.pop_front()
		(old["sprite"] as Node).queue_free()
	combat.fx.play("fx_banner_plant", at + Vector2(0, -12))
	var s := AnimatedSprite2D.new()
	s.sprite_frames = GameData.sprite_frames("summon_sun_standard" if GameState.has("crusader_final", 3) else "summon_banner")
	s.offset = Vector2(0, -20)  # 20x44, ground (10, 42)
	s.position = at
	s.play("idle")
	combat.get_parent().get("world").add_child(s)
	_banners.append({"pos": at, "left": _m(1, "tune_life") * GameState.spct(PART, "health"), "sprite": s, "attack_left": 0.3})


## Where the banners stand (Dawnbreaker's sun standards make craters near them flare).
func positions() -> Array[Vector2]:
	var out: Array[Vector2] = []
	for b in _banners:
		out.append(b["pos"])
	return out
