class_name BastionSubclasses
extends Node2D
## The Bastion subclasses in one node (they share the hero and the Saint's links):
##   Guardian (companion): a spectral knight fights beside you. L3 taunts; L5 its bash stuns;
##            L6 it explodes in light when it falls and comes back.
##   Aegis (zone): an aura: you take less damage and nearby enemies burn. L3 slows; L6 kills heal you.
##   Judgment (barrage): pillars of light strike random enemies. L5 struck enemies are vulnerable;
##            L6 a pillar that kills calls another on the nearest enemy.
##   Saint (final) L5: the guardian deals 30% more; L6: Judgment strikes what touched you in the last 3 s.

var combat: Combat
var minions: Minions
var ground_layer: Node2D
var _guardian: Minions.Minion
var _guardian_left := 0.5
var _aura: AnimatedSprite2D
var _aura_tick := 0.0
var _pillar_left := 1.5
var _saint_left := 2.0


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func _ready() -> void:
	if GameState.has("bastion_guardian"):
		minions.minion_died.connect(_on_minion_died)
	if GameState.has("bastion_aura"):
		_aura = combat.sprite("fx_aegis_aura", combat.player.position, ground_layer, 0)
		var red := _m("bastion_aura", 1, "tune_reduction") - GameState.sstat("bastion_aura", "reduction")
		GameState.add_mods({"damage_taken_pct": red})
	combat.enemies.enemy_killed.connect(_on_killed)


func _process(delta: float) -> void:
	if GameState.has("bastion_guardian"):
		_tick_guardian(delta)
	if _aura:
		_tick_aura(delta)
	if GameState.has("bastion_judgment"):
		_pillar_left -= delta
		if _pillar_left <= 0.0:
			_pillar_left = _m("bastion_judgment", 1, "tune_every") * GameState.spct("bastion_judgment", "cooldown") * GameState.pct("cooldown_pct")
			var near := combat.enemies.in_range(combat.player.position, _m("bastion_judgment", 1, "tune_range"))
			near.shuffle()
			for i in mini(int(_m("bastion_judgment", 1, "tune_count")) + int(GameState.sstat("bastion_judgment", "count")), near.size()):
				_pillar(near[i])
	if GameState.has("bastion_final", 6):
		_tick_saint(delta)


# --- Guardian -------------------------------------------------------------------------------

func _tick_guardian(delta: float) -> void:
	if _guardian == null:
		_guardian_left -= delta
		if _guardian_left <= 0.0:
			_summon()
		return
	if GameState.has("bastion_guardian", 5) and _guardian.sprite.animation == "attack" and _guardian.sprite.frame == 1 and _guardian.target:
		_guardian.target.stun_left = maxf(_guardian.target.stun_left, _m("bastion_guardian", 5, "tune_stun"))


func _summon() -> void:
	var p := "bastion_guardian"
	var def := {"art": "summon_guardian", "ground_offset": [0, -17], "tune_speed": _m(p, 1, "tune_speed"),
		"tune_radius": _m(p, 1, "tune_radius"), "tune_reach": _m(p, 1, "tune_reach")}
	var dmg := _m(p, 1, "tune_damage") * GameState.spct(p, "damage")
	if GameState.has("bastion_final", 5):
		dmg *= 1.0 + _m("bastion_final", 5, "tune_bonus")
	_guardian = minions.summon_custom("guardian", def, combat.player.position + Vector2(24, 0), _m(p, 1, "tune_health") * GameState.spct(p, "health"),
		dmg, _m(p, 1, "tune_attack_every") / GameState.spct(p, "attack_speed"), GameState.sstat(p, "defense"))
	if GameState.has(p, 3):
		combat.enemies.taunts.append({"node": _guardian.sprite, "radius": _m(p, 3, "tune_taunt")})


func _on_minion_died(m: Minions.Minion) -> void:
	if m != _guardian:
		return
	for i in range(combat.enemies.taunts.size() - 1, -1, -1):
		if combat.enemies.taunts[i]["node"] == m.sprite:
			combat.enemies.taunts.remove_at(i)
	if GameState.has("bastion_guardian", 6):
		var r := _m("bastion_guardian", 6, "tune_radius")
		combat.area(m.pos, r, _m("bastion_guardian", 6, "tune_damage"), "guardian", "fx_holy_burst", combat.fx.fit("fx_holy_burst", r))
	_guardian = null
	_guardian_left = _m("bastion_guardian", 1, "tune_revive")


# --- Aegis ----------------------------------------------------------------------------------

func _tick_aura(delta: float) -> void:
	var r := _m("bastion_aura", 1, "tune_radius") * GameState.spct("bastion_aura", "size") * GameState.pct("area_pct")
	_aura.position = combat.player.position
	var frames := GameData.sprite_frames(GameData.sized("fx_aegis_aura", r / 34.0))  # drawn at that size
	if _aura.sprite_frames != frames:
		_aura.sprite_frames = frames
		_aura.play("default")
	_aura_tick -= delta
	if _aura_tick > 0.0:
		return
	_aura_tick = 0.25
	for e in combat.enemies.query_circle(combat.player.position, r):
		combat.hit(e, _m("bastion_aura", 1, "tune_dps") * GameState.spct("bastion_aura", "damage") * 0.25, "aura", "", false, false)
		if GameState.has("bastion_aura", 3):
			e.apply_slow(_m("bastion_aura", 3, "tune_slow"), 0.4)


# --- Judgment -------------------------------------------------------------------------------

func _pillar(e: EnemyManager.Enemy, chain := true) -> void:
	if e == null or e.dying:
		return
	var p := "bastion_judgment"
	combat.fx.play("fx_judgment_strike", e.pos + Vector2(0, -8))
	var s := combat.sprite("fx_light_pillar", e.pos, get_parent(), 3)
	s.offset = Vector2(0, -32)  # 40x80, ground (20, 72)
	s.animation_finished.connect(s.queue_free)
	var r := _m(p, 1, "tune_radius") * GameState.spct(p, "size")
	for t in combat.enemies.query_circle(e.pos, r):
		var killed := combat.hit(t, _m(p, 1, "tune_damage") * GameState.spct(p, "damage"), "judgment")
		if GameState.has(p, 5) and not killed:
			t.apply_vuln(_m(p, 5, "tune_vuln"), _m(p, 5, "tune_time"))
		if killed and chain and GameState.has(p, 6):
			_pillar.call_deferred(combat.enemies.nearest(t.pos, _m(p, 6, "tune_range"), [t]), false)


func _tick_saint(delta: float) -> void:
	var contacts := combat.enemies.recent_contacts
	for e: EnemyManager.Enemy in contacts.keys():
		contacts[e] = float(contacts[e]) + delta
		if float(contacts[e]) > _m("bastion_final", 6, "tune_window") or e.dying:
			contacts.erase(e)
	_saint_left -= delta
	if _saint_left > 0.0:
		return
	_saint_left = _m("bastion_final", 6, "tune_every")
	for e: EnemyManager.Enemy in contacts.keys():
		_pillar(e, false)
	contacts.clear()


func _on_killed(e: EnemyManager.Enemy) -> void:
	if _aura and GameState.has("bastion_aura", 6) and e.pos.distance_to(combat.player.position) <= _m("bastion_aura", 1, "tune_radius") * GameState.pct("area_pct"):
		combat.player.heal(combat.player.max_health * _m("bastion_aura", 6, "tune_heal"))
