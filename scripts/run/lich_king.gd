class_name LichKing
extends Node2D
## Necromancy final class. A phylactery stands where the run starts; beam damage drains life into it.
## When the hero would die they become a ghost for a few seconds: if the army kills enough enemies
## in time the hero revives at the phylactery with the stored life (at least 30%), else the run ends.
##   L3 the Doctor's golem is a bone colossus whose slam stuns (DoctorGolem asks colossus())
##   L5 every circle that pops opens a ghost portal (NecroBeam -> circle_popped)
##   L6 two revives; in ghost form minions deal 40% more damage

signal ghost_changed(active: bool)

const PART := "lich"

var combat: Combat
var minions: Minions
var ghosts: GhostPortals
var stored := 0.0
var ghost := false
var _phylactery: AnimatedSprite2D
var _revives_left := 1
var _ghost_left := 0.0
var _ghost_kills := 0
var _hero_frames: SpriteFrames
var _drain_glow := 0.0


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _ready() -> void:
	z_index = 0
	var player := combat.player
	_phylactery = AnimatedSprite2D.new()
	_phylactery.sprite_frames = GameData.sprite_frames("prop_phylactery")
	_phylactery.offset = Vector2(0, -14)  # 24x32, ground (12, 30)
	_phylactery.position = player.position + Vector2(-30, 0)
	_phylactery.play("idle")
	get_parent().get("world").add_child(_phylactery)
	_revives_left = int(_m(6, "tune_revives")) if GameState.has(PART, 6) else int(_m(1, "tune_revives"))
	player.death_guard = _on_hero_would_die
	combat.enemies.enemy_damaged.connect(_on_damaged)
	combat.enemies.enemy_killed.connect(_on_killed)


func colossus() -> bool:
	return GameState.has(PART, 3)


func stored_ratio() -> float:
	return clampf(stored / combat.player.max_health, 0.0, 1.0)


func _on_damaged(e: EnemyManager.Enemy, amount: float) -> void:
	if e.last_source == "beam" and not ghost:
		stored = minf(combat.player.max_health, stored + amount * _m(1, "tune_drain_ratio"))
		_drain_glow = 0.3


func _on_killed(e: EnemyManager.Enemy) -> void:
	if ghost and (e.last_source == "minion" or e.last_source == "doctor" or e.last_source == "beam" or e.last_source == "eaten"):
		_ghost_kills += 1


## Called by the hero instead of dying. True = the death is handled (ghost form).
func _on_hero_would_die() -> bool:
	if ghost or _revives_left <= 0:
		return false
	_revives_left -= 1
	ghost = true
	_ghost_kills = 0
	_ghost_left = _m(1, "tune_ghost_time")
	var player := combat.player
	_hero_frames = player.sprite.sprite_frames
	player.sprite.sprite_frames = GameData.sprite_frames("mage_lich_ghost")
	player.sprite.play("idle")
	player.ghost = true
	if GameState.has(PART, 6):
		GameState.add_mods({"minion_ghost_bonus": _m(6, "tune_ghost_minion_damage")})
	combat.sfx.play("mage_ghost_wail", -4.0)
	ghost_changed.emit(true)
	return true


func ghost_text() -> String:
	return "GHOST: %d / %d kills  %d s" % [_ghost_kills, int(_m(1, "tune_kills_needed")), ceili(_ghost_left)]


func _process(delta: float) -> void:
	if _drain_glow > 0.0:
		_drain_glow -= delta
		if _phylactery.animation != "drain" and _phylactery.animation != "revive":
			_phylactery.play("drain")
	elif _phylactery.animation == "drain":
		_phylactery.play("idle")
	if not ghost:
		return
	_ghost_left -= delta
	if _ghost_kills >= int(_m(1, "tune_kills_needed")):
		_revive()
	elif _ghost_left <= 0.0:
		_end_ghost()
		combat.player.die_now()


func _revive() -> void:
	var player := combat.player
	_end_ghost()
	player.position = _phylactery.position
	player.health = maxf(stored, player.max_health * _m(1, "tune_min_revive"))
	player.health_changed.emit(player.health, player.max_health)
	stored = 0.0
	_phylactery.play("revive")
	_phylactery.animation_finished.connect(func() -> void: _phylactery.play("idle"), CONNECT_ONE_SHOT)
	combat.sfx.play("rank_up", -6.0)


func _end_ghost() -> void:
	ghost = false
	var player := combat.player
	player.ghost = false
	player.sprite.sprite_frames = _hero_frames
	player.sprite.play("idle")
	if GameState.has(PART, 6):
		GameState.remove_mods({"minion_ghost_bonus": _m(6, "tune_ghost_minion_damage")})
	ghost_changed.emit(false)


## L5: a ghost portal where a circle popped.
func on_circle_popped(at: Vector2) -> void:
	if GameState.has(PART, 5) and ghosts != null:
		ghosts.open_at(at)
