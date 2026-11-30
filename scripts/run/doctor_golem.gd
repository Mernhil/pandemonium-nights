class_name DoctorGolem
extends Node
## Necromancy subclass (companion): a big stitched golem fights beside the small minions.
##   L1 revives 10 s after it falls; L3 a fast slam that hits all around it; L5 its kills drop souls
##   it eats to heal; L6 a summoning circle under it ticks damage.

const PART := "necro_doctor"

var combat: Combat
var minions: Minions
var ground_layer: Node2D
var lich: LichKing  # Lich King L3: the golem is a bone colossus whose slam stuns
var _golem: Minions.Minion
var _revive_left := 0.5
var _slam_left := 0.0
var _tick_left := 0.0
var _circle: AnimatedSprite2D


func _m(level: int, key: String) -> Variant:
	return GameData.mech(PART, level)[key]


func _ready() -> void:
	minions.minion_died.connect(_on_died)
	combat.enemies.enemy_killed.connect(_on_killed)
	if GameState.has(PART, 6):
		_circle = combat.sprite("fx_necro_circle", Vector2.ZERO, ground_layer, 0)
		_circle.scale = Vector2.ONE * (float(_m(6, "tune_radius")) / 32.0)
		_circle.visible = false


func _process(delta: float) -> void:
	if _golem == null:
		_revive_left -= delta
		if _revive_left <= 0.0:
			_summon()
		if _circle:
			_circle.visible = false
		return
	if GameState.has(PART, 3):
		_slam_left -= delta
		if _slam_left <= 0.0:
			_slam_left = float(_m(3, "tune_every")) / GameState.spct(PART, "attack_speed")
			if not combat.enemies.query_circle(_golem.pos, float(_m(3, "tune_area"))).is_empty():
				var r := float(_m(3, "tune_area")) * GameState.pct("area_pct")
				_golem.sprite.play("attack")
				combat.area(_golem.pos, r, _golem.damage * float(_m(3, "tune_damage_ratio")), "doctor", "fx_necro_beam_hit", r / 8.0)
				if lich != null and lich.colossus():
					for e in combat.enemies.query_circle(_golem.pos, r):
						e.stun_left = maxf(e.stun_left, float(GameData.mech("lich", 3)["tune_stun"]))
	if _circle:
		_circle.visible = true
		_circle.position = _golem.pos
		_tick_left -= delta
		if _tick_left <= 0.0:
			_tick_left = 0.25
			for e in combat.enemies.query_circle(_golem.pos, float(_m(6, "tune_radius"))):
				combat.hit(e, float(_m(6, "tune_dps")) * GameState.spct(PART, "damage") * 0.25, "doctor", "", false, false)


func _summon() -> void:
	var hp := float(_m(1, "tune_health")) * GameState.spct(PART, "health")
	var dmg := float(_m(1, "tune_damage")) * GameState.spct(PART, "damage")
	var every := float(_m(1, "tune_attack_every")) / GameState.spct(PART, "attack_speed")
	var art: String = _m(1, "art")
	var offset: Variant = _m(1, "ground_offset")
	if lich != null and lich.colossus():
		art = "summon_bone_colossus"
		offset = [0, -34]  # 80x80, feet (40, 74)
		hp *= float(GameData.mech("lich", 3)["tune_health_mult"])
	var def := {"art": art, "ground_offset": offset, "tune_speed": _m(1, "tune_speed"),
		"tune_radius": _m(1, "tune_radius"), "tune_reach": _m(1, "tune_reach")}
	_golem = minions.summon_custom("doctor", def, combat.player.position + Vector2(-24, 0), hp, dmg, every,
		GameState.sstat(PART, "defense"))
	combat.sfx.play("mage_necro_summon", -4.0)


func _on_died(m: Minions.Minion) -> void:
	if m == _golem:
		_golem = null
		_revive_left = float(_m(1, "tune_revive"))


func _on_killed(e: EnemyManager.Enemy) -> void:
	# Souls: what the golem kills heals it.
	if _golem != null and GameState.has(PART, 5) and e.last_source == "doctor":
		minions.heal(_golem, _golem.max_hp * float(_m(5, "tune_heal")))
		combat.fx.play("fx_necro_beam_hit", e.center())
