class_name Run
extends Node2D
## One run on the haunted meadow: builds the world, counts time and kills, opens boon slots,
## and ends the run (death, or the timer for now: the Scarecrow Lord waits for his art).

const HUB_SCENE := "res://scenes/TEMP_hub.tscn"

var player: Player
var enemies: EnemyManager
var hud: TempHud
var picker: TempBoonPicker
var _length: float
var _ended := false
var _smoke_report_every := 60.0
var _smoke_next_report := 60.0
var _frame_usec := 0
var _worst_ms := 0.0
var _sum_ms := 0.0
var _frames := 0
var _shot_times: Array[float] = [4.0, 75.0, 200.0, 400.0]


func _ready() -> void:
	Controls.ensure()
	GameState.start_run(GameState.hero_id)
	_length = float(GameData.progression()["run"]["length_seconds"])
	if OS.get_cmdline_user_args().has("--smoke-short"):
		_length = 120.0

	var ground := MeadowGround.new()
	add_child(ground)

	var world := Node2D.new()
	world.y_sort_enabled = true
	add_child(world)

	player = Player.new()
	player.setup(GameState.hero_id)
	world.add_child(player)
	var camera := Camera2D.new()
	player.add_child(camera)
	ground.follow = player

	enemies = EnemyManager.new()
	enemies.player = player
	world.add_child(enemies)

	var fx := FxPool.new()
	add_child(fx)
	var numbers := DamageNumbers.new()
	add_child(numbers)
	var sfx := SfxPlayer.new()
	add_child(sfx)

	var weapon := RuneBolt.new()
	weapon.player = player
	weapon.enemies = enemies
	weapon.fx = fx
	weapon.numbers = numbers
	weapon.sfx = sfx
	weapon.setup(player.def["weapon"])
	add_child(weapon)

	var director := HordeDirector.new()
	director.enemies = enemies
	director.player = player
	add_child(director)
	director.setup()

	hud = TempHud.new()
	add_child(hud)
	picker = TempBoonPicker.new()
	picker.sfx = sfx
	add_child(picker)

	player.health_changed.connect(hud.set_health)
	hud.set_health(player.health, player.max_health)
	picker.picked.connect(func() -> void: _frame_usec = 0)  # the paused picker is not a slow frame
	player.died.connect(_end_run.bind(false))
	enemies.enemy_killed.connect(_on_enemy_killed)


func _process(delta: float) -> void:
	if _ended:
		return
	GameState.time += delta
	if GameState.autopilot:
		_measure_frame()
	if GameState.autopilot and GameState.time >= _smoke_next_report:
		_smoke_next_report += _smoke_report_every
		print("smoke t=%ds alive=%d kills=%d hp=%d/%d boons=%s jackpots=%s frame_ms avg=%.2f worst=%.2f" % [
			GameState.time, enemies.alive_count(), GameState.kills, player.health, player.max_health,
			GameState.boon_stacks, GameState.jackpots, _sum_ms / maxi(_frames, 1), _worst_ms])
		_worst_ms = 0.0
		_sum_ms = 0.0
		_frames = 0
	if Shots.enabled() and not _shot_times.is_empty() and GameState.time >= _shot_times[0]:
		Shots.take(self, "run_%03d" % int(_shot_times.pop_front()))
	if GameState.time >= _length:
		_end_run(true)


func _measure_frame() -> void:
	## Smoke test: real time between frames (headless runs as fast as it can).
	var now := Time.get_ticks_usec()
	if _frame_usec > 0:
		var ms := (now - _frame_usec) / 1000.0
		_worst_ms = maxf(_worst_ms, ms)
		_sum_ms += ms
		_frames += 1
	_frame_usec = now


func _on_enemy_killed(e: EnemyManager.Enemy) -> void:
	GameState.register_kill(e.def)
	if GameState.has_jackpot("blood_price"):
		player.heal(float(GameData.file("boons")["tune_jackpots"]["blood_price"]["heal_per_kill"]))
	if GameState.boon_slot_due() and not picker.visible:
		GameState.open_boon_slot()
		picker.open.call_deferred()


func _end_run(survived: bool) -> void:
	if _ended:
		return
	_ended = true
	var keep := 1.0 if survived else float(GameData.progression()["run"]["coins_kept_on_death"])
	var coins := int(GameState.coins * keep)
	var gained := SaveData.add_run_result(GameState.hero_id, GameState.rank_xp, coins)
	GameState.last_result = {
		"survived": survived, "time": GameState.time, "kills": GameState.kills,
		"boons": GameState.boon_stacks.duplicate(), "jackpots": GameState.jackpots.duplicate(),
		"gained": gained,
	}
	get_tree().paused = false
	get_tree().change_scene_to_file.call_deferred(HUB_SCENE)
