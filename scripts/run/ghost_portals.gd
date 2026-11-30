class_name GhostPortals
extends Node2D
## Necromancy subclass (swarm): every few seconds ghost portals open on top of random enemies; ghosts
## pour down through the enemy into the ground like a beam, ticking damage where it lands.
##   L2/L4 more portals; L3 longer and stronger; L5 opens more often;
##   L6 a beam that kills moves on to the nearest enemy until it runs out (and lasts much longer).

const PART := "necro_ghost"
const PORTAL_HEIGHT := Vector2(0, -46)

var combat: Combat
var passive := true  # opens portals by itself (the Ghosts subclass)
var _left := 1.5
var _beams: Array[Dictionary] = []  # {target, serial, at, left, portal, ghost_left}
var _tick_left := 0.0


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _ready() -> void:
	z_index = 8


func _process(delta: float) -> void:
	_left -= delta
	if passive and _left <= 0.0:
		_left = _m(1, "tune_every") * GameState.spct(PART, "cooldown") * GameState.pct("cooldown_pct")
		_open()
	_tick_left -= delta
	var tick := _tick_left <= 0.0
	if tick:
		_tick_left = 0.2
	var r := _m(1, "tune_radius") * GameState.pct("area_pct")
	var dps := _m(1, "tune_dps") * GameState.spct(PART, "damage")
	for i in range(_beams.size() - 1, -1, -1):
		var b := _beams[i]
		b["left"] = float(b["left"]) - delta
		var target: EnemyManager.Enemy = b["target"]
		if target != null and (target.dying or target.serial != int(b["serial"])):
			target = null
			b["target"] = null
			if GameState.has(PART, 6):
				var next := combat.enemies.nearest(b["at"], _m(6, "tune_range"))
				if next != null:
					b["target"] = next
					b["serial"] = next.serial
					target = next
		if target != null:
			b["at"] = (b["at"] as Vector2).move_toward(target.pos, 220.0 * delta)
		(b["portal"] as Node2D).position = (b["at"] as Vector2) + PORTAL_HEIGHT
		b["ghost_left"] = float(b["ghost_left"]) - delta
		if float(b["ghost_left"]) <= 0.0:
			b["ghost_left"] = 0.12
			_ghost(b["at"])
		if tick:
			for e in combat.enemies.query_circle((b["at"] as Vector2) + Vector2(0, -8), r):
				combat.hit(e, dps * 0.2, "ghost", "", false, false)
		if float(b["left"]) <= 0.0:
			var portal: Node2D = b["portal"]
			var t := create_tween()
			t.tween_property(portal, "modulate:a", 0.0, 0.3)
			t.tween_callback(portal.queue_free)
			_beams.remove_at(i)


func _open() -> void:
	var near := combat.enemies.in_range(combat.player.position, _m(1, "tune_range"))
	if near.is_empty():
		return
	near.shuffle()
	var n := int(_m(1, "tune_beams")) + int(GameState.sstat(PART, "beams"))
	for k in mini(n, near.size()):
		var e: EnemyManager.Enemy = near[k]
		var portal := combat.sprite("fx_ghost_portal", e.pos + PORTAL_HEIGHT, self, 0)
		_beams.append({"target": e, "serial": e.serial, "at": e.pos, "portal": portal, "ghost_left": 0.0,
			"left": _m(1, "tune_duration") * GameState.spct(PART, "duration")})
	combat.sfx.play("mage_ghost_wail", -10.0)


## A portal at a spot (Lich King L5: where a circle popped), on the nearest enemy there.
func open_at(at: Vector2) -> void:
	var e := combat.enemies.nearest(at, 60.0)
	if e == null:
		return
	var portal := combat.sprite("fx_ghost_portal", e.pos + PORTAL_HEIGHT, self, 0)
	_beams.append({"target": e, "serial": e.serial, "at": e.pos, "portal": portal, "ghost_left": 0.0,
		"left": _m(1, "tune_duration") * GameState.spct(PART, "duration")})


## One ghost streaming from the portal down through the target into the ground.
func _ghost(at: Vector2) -> void:
	var g := combat.sprite("fx_ghost", at + PORTAL_HEIGHT + Vector2(randf_range(-5, 5), 4), self, -1)
	g.modulate.a = 0.85
	var t := create_tween()
	t.set_parallel(true)
	t.tween_property(g, "position:y", at.y + 4.0, 0.45)
	t.tween_property(g, "modulate:a", 0.0, 0.45).set_delay(0.2)
	t.chain().tween_callback(g.queue_free)
