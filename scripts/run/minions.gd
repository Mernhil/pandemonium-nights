class_name Minions
extends Node2D
## The hero's undead allies: skeletons, brutes and the Doctor's golem. They walk to the nearest enemy,
## hit it, and lose health while enemies touch them. Skeletons and brutes crumble after a while;
## a cap keeps the screen readable. Pooled like enemies; no physics bodies.

signal minion_died(m: Minion)
signal minion_hit(m: Minion, e: EnemyManager.Enemy)  # after a minion lands a melee hit

const RETARGET := 0.3
const FOLLOW_DISTANCE := 50.0


class Minion:
	extends RefCounted
	var kind: String
	var def: Dictionary
	var sprite: AnimatedSprite2D
	var pos := Vector2.ZERO
	var hp := 0.0
	var max_hp := 0.0
	var damage := 0.0
	var attack_every := 1.0
	var attack_left := 0.0
	var speed := 0.0
	var radius := 0.0
	var reach := 0.0
	var defense := 0.0
	var life_left := -1.0  # < 0: stays until killed
	var target: EnemyManager.Enemy
	var target_serial := 0
	var retarget_left := 0.0
	var hurt_left := 0.0
	var dying := false
	var source := "minion"


var combat: Combat
var active: Array[Minion] = []
var _free: Dictionary = {}


func _ready() -> void:
	y_sort_enabled = true


func cap() -> int:
	return int(GameData.file("mechanics")["minions"]["tune_cap"]) + GameState.weapon_add("minion_cap")


func count(kind := "") -> int:
	var n := 0
	for m in active:
		if not m.dying and (kind == "" or m.kind == kind):
			n += 1
	return n


## A skeleton or brute from data/mechanics.json "minions", with the tree's minion stats.
func summon(kind: String, at: Vector2, health_mult := 1.0) -> Minion:
	if count() - count("doctor") >= cap():
		return null
	var def: Dictionary = GameData.file("mechanics")["minions"][kind]
	var m := _take(kind, def)
	m.max_hp = float(def["tune_health"]) * GameState.weapon_pct("minion_health") * health_mult
	m.damage = float(def["tune_damage"]) * GameState.weapon_pct("minion_damage")
	m.attack_every = float(def["tune_attack_every"]) / GameState.weapon_pct("minion_attack_speed")
	m.defense = float(GameState.weapon_add("minion_defense"))
	m.life_left = float(def["tune_life"])
	_place(m, at)
	combat.sfx.play("mage_necro_summon", -16.0)
	return m


## A unit with its own numbers (the Doctor's golem).
func summon_custom(kind: String, def: Dictionary, at: Vector2, hp: float, damage: float, attack_every: float, defense: float) -> Minion:
	var m := _take(kind, def)
	m.max_hp = hp
	m.damage = damage
	m.attack_every = attack_every
	m.defense = defense
	m.life_left = -1.0
	m.source = kind
	_place(m, at)
	return m


func _take(kind: String, def: Dictionary) -> Minion:
	var list: Array = _free.get(kind, [])
	var m: Minion
	if list.is_empty():
		m = Minion.new()
		m.kind = kind
		m.sprite = AnimatedSprite2D.new()
		m.sprite.sprite_frames = GameData.sprite_frames(def["art"])
		m.sprite.offset = GameData.vec2(def["ground_offset"])
		add_child(m.sprite)
	else:
		m = list.pop_back()
	m.def = def
	m.speed = float(def["tune_speed"])
	m.radius = float(def["tune_radius"])
	m.reach = float(def["tune_reach"])
	m.source = "minion"
	return m


func _place(m: Minion, at: Vector2) -> void:
	m.hp = m.max_hp
	m.pos = at
	m.dying = false
	m.target = null
	m.attack_left = randf() * m.attack_every
	m.hurt_left = 0.0
	m.sprite.position = at
	m.sprite.visible = true
	m.sprite.modulate = Color.WHITE
	m.sprite.play("walk")
	active.append(m)


func heal(m: Minion, amount: float) -> void:
	if not m.dying:
		m.hp = minf(m.max_hp, m.hp + amount)


func _process(delta: float) -> void:
	var enemies := combat.enemies
	var player := combat.player
	for i in range(active.size() - 1, -1, -1):
		var m := active[i]
		if m.dying:
			if not m.sprite.is_playing():
				active.remove_at(i)
				m.sprite.visible = false
				if not _free.has(m.kind):
					_free[m.kind] = []
				_free[m.kind].append(m)
			continue
		if m.life_left > 0.0:
			m.life_left -= delta
			if m.life_left <= 0.0:
				_die(m)
				continue
		m.retarget_left -= delta
		if m.target == null or m.target.dying or m.target.serial != m.target_serial or m.retarget_left <= 0.0:
			m.retarget_left = RETARGET
			m.target = enemies.nearest(m.pos + Vector2(0, -10), 170.0)
			m.target_serial = m.target.serial if m.target else 0
		var goal := player.position
		if m.target != null:
			goal = m.target.pos
		var to := goal - m.pos
		var dist := to.length()
		var near_goal := (m.target != null and dist <= m.reach) or (m.target == null and dist <= FOLLOW_DISTANCE)
		if not near_goal:
			m.pos += to / dist * m.speed * delta
			if absf(to.x) > 1.0:
				m.sprite.flip_h = to.x < 0.0
			if m.sprite.animation == "idle":
				m.sprite.play("walk")
		elif m.sprite.animation == "walk" and m.sprite.sprite_frames.has_animation("idle"):
			m.sprite.play("idle")
		m.attack_left -= delta
		if m.target != null and dist <= m.reach and m.attack_left <= 0.0:
			m.attack_left = m.attack_every
			m.sprite.play("attack")
			combat.hit(m.target, m.damage * (1.0 + GameState.mod("minion_ghost_bonus")), m.source, "", false, m.kind == "doctor")
			minion_hit.emit(m, m.target)
		elif m.sprite.animation == "attack" and not m.sprite.is_playing():
			m.sprite.play("idle" if near_goal and m.sprite.sprite_frames.has_animation("idle") else "walk")
		# Enemies touching a minion wear it down.
		m.hurt_left -= delta
		if m.hurt_left <= 0.0:
			for e in enemies.query_circle(m.pos + Vector2(0, -8), m.radius):
				m.hurt_left = 0.5
				m.hp -= maxf(1.0, e.damage * (1.0 - e.weak) - m.defense)
				m.sprite.modulate = Color(1.6, 0.7, 0.7)
				create_tween().tween_property(m.sprite, "modulate", Color.WHITE, 0.15)
				break
			if m.hp <= 0.0:
				_die(m)
				continue
		m.sprite.position = m.pos


func _die(m: Minion) -> void:
	m.dying = true
	m.sprite.play("death")
	minion_died.emit(m)
