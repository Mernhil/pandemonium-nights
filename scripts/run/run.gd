class_name Run
extends Node2D
## One run in a district (data/districts.json): builds the world, counts time and kills, opens boon
## slots, closes the arena for the district's boss when the timer ends, and ends the run.
##
## Test keys (debug builds only): F1 skip to the boss, F2 open a boon slot, F3 god mode on/off,
## F4 +60 seconds, F5 back to the hub.

const HUB_SCENE := "res://scenes/hub.tscn"

var player: Player
var enemies: EnemyManager
var pickups: Pickups
var decor: Decor
var director: HordeDirector
var hud: Hud
var picker: BoonPicker
var slot: BoonSlotProp  # the boon slot waiting on the field, if any
var boss: Boss
var events: EventDirector
var world_map: WorldMap
var living_sun: LivingSun
var lich_king: LichKing
var fx: FxPool
var combat: Combat
var sfx: SfxPlayer
var world: Node2D
var ground_layer: Node2D
var _length: float
var _ended := false
var _boss_started := false
var _boss_beaten := false
var _smoke_report_every := 60.0
var _smoke_next_report := 60.0
var _frame_usec := 0
var _worst_ms := 0.0
var _sum_ms := 0.0
var _frames := 0
var _shot_times: Array[float] = [4.0, 75.0, 200.0, 400.0]
var district: Dictionary  # data/districts.json entry of the district being played
var boss_id: String


func _ready() -> void:
	Controls.ensure()
	GameState.start_run(GameState.hero_id)
	_length = float(GameData.progression()["run"]["length_seconds"])
	if OS.get_cmdline_user_args().has("--smoke-short"):
		_length = 120.0
		_shot_times = [4.0, 75.0, 125.0, 150.0]

	district = GameData.district_def()
	boss_id = String(district["boss"])
	var tint: Array = GameData.file("difficulty")["tiers"][GameState.difficulty]["tint"]
	var shade := Color(tint[0], tint[1], tint[2])
	if district.get("night", false):
		var n: Array = GameData.file("world")["tune_night"]
		shade *= Color(n[0], n[1], n[2])
		Night.add_glow_rule(self)
	if shade != Color.WHITE:
		var night := CanvasModulate.new()
		night.color = shade
		add_child(night)
	ground_layer = Node2D.new()
	ground_layer.z_index = -2  # telegraphs and fire patches: on the grass, under everything else
	add_child(ground_layer)

	world_map = CityMap.new() if district["map"] == "city" else WorldMap.new()
	add_child(world_map)
	world = Node2D.new()
	world.y_sort_enabled = true
	add_child(world)
	world_map.props_parent = world
	world_map.generate(randi())

	player = Player.new()
	player.setup(GameState.hero_id)
	world.add_child(player)
	var camera := Camera2D.new()
	var b := world_map.bounds
	camera.limit_left = int(b.position.x)
	camera.limit_top = int(b.position.y)
	camera.limit_right = int(b.end.x)
	camera.limit_bottom = int(b.end.y)
	player.add_child(camera)
	player.world_map = world_map
	if world_map is CityMap:
		(world_map as CityMap).hero = player
	if district.get("night", false):
		Night.add_hero_light(player)

	decor = Decor.new()
	decor.parent_for_props = world  # no random scatter any more: the world map places the props
	add_child(decor)

	enemies = EnemyManager.new()
	enemies.player = player
	player.enemies = enemies
	enemies.world_map = world_map
	enemies.ground_layer = ground_layer
	world.add_child(enemies)

	fx = FxPool.new()
	add_child(fx)
	var numbers := DamageNumbers.new()
	add_child(numbers)
	sfx = SfxPlayer.new()
	add_child(sfx)

	pickups = Pickups.new()
	pickups.player = player
	pickups.world_map = world_map
	pickups.sfx = sfx
	enemies.sfx = sfx
	enemies.fx = fx
	add_child(pickups)

	combat = Combat.new()
	combat.enemies = enemies
	combat.fx = fx
	combat.numbers = numbers
	combat.sfx = sfx
	combat.player = player
	add_child(combat)
	_add_weapons()

	director = HordeDirector.new()
	director.enemies = enemies
	director.player = player
	add_child(director)
	director.setup()

	sfx.process_mode = Node.PROCESS_MODE_ALWAYS  # slot and picker sounds play while the run is paused
	hud = Hud.new()
	hud.player = player
	add_child(hud)
	picker = BoonPicker.new()
	picker.sfx = sfx
	add_child(picker)
	picker.picked.connect(_on_boon_picked)

	events = EventDirector.new()
	events.run = self
	events.player = player
	events.enemies = enemies
	events.director = director
	events.decor = decor
	events.pickups = pickups
	events.sfx = sfx
	events.world = world
	events.ground_layer = ground_layer
	events.world_map = world_map
	add_child(events)
	events.setup()
	events.banner.connect(hud.show_banner)
	var arrows := PoiArrows.new()
	arrows.events = events
	arrows.player = player
	hud.add_child(arrows)

	var pause := PauseMenu.new()
	pause.run = self
	add_child(pause)
	pause.quit_requested.connect(func(restart: bool) -> void: _end_run(false, restart))

	player.health_changed.connect(hud.set_health)
	hud.set_health(player.health, player.max_health)
	player.died.connect(_end_run.bind(false))
	enemies.enemy_killed.connect(_on_enemy_killed)


func _process(delta: float) -> void:
	if _ended:
		return
	GameState.time += delta
	if GameState.autopilot:
		_smoke_report()
	if Shots.enabled() and not _shot_times.is_empty() and GameState.time >= _shot_times[0]:
		Shots.take(self, "run_%03d" % int(_shot_times.pop_front()))
	if not _boss_started and GameState.time >= _length:
		_start_boss()


## The weapon of the active line, then the subclasses of its family.
func _add_weapons() -> void:
	match player.def["weapon"]:
		"holy_cleave":
			_add_paladin()
			return
		"hellfire_pool":
			_add_butler()
			return
	var line: String = Upgrades.part(GameState.hero_id, GameState.weapon_part).get("line", "arcane")
	match line:
		"necromancy":
			var minions := Minions.new()
			minions.combat = combat
			world.add_child(minions)
			var beam := NecroBeam.new()
			beam.combat = combat
			beam.player = player
			beam.enemies = enemies
			beam.minions = minions
			beam.ground_layer = ground_layer
			add_child(beam)
			beam.setup(player.def["weapon"])
			NecroSubclasses.add_all(self, combat, minions, ground_layer, beam)
		"fire":
			var f := Fireball.new()
			f.combat = combat
			f.player = player
			f.enemies = enemies
			add_child(f)
			f.setup(player.def["weapon"])
			FireSubclasses.add_all(self, combat, ground_layer, f)
		_:
			var weapon := RuneBolt.new()
			weapon.combat = combat
			weapon.player = player
			weapon.enemies = enemies
			add_child(weapon)
			weapon.setup(player.def["weapon"])


## The Demon Butler: hellfire pools on the Hellfire trunk, imp servants on Service, the pocket watch on Timekeeping.
func _add_butler() -> void:
	var line: String = Upgrades.part(GameState.hero_id, GameState.weapon_part).get("line", "hellfire")
	var pools := HellfirePool.new()
	pools.combat = combat
	pools.player = player
	pools.enemies = enemies
	pools.ground_layer = ground_layer
	pools.auto_cast = line == "hellfire"
	add_child(pools)
	pools.setup("hellfire_pool")
	match line:
		"service":
			var minions := Minions.new()
			minions.combat = combat
			world.add_child(minions)
			var staff := ServiceStaff.new()
			staff.combat = combat
			staff.minions = minions
			staff.pools = pools
			staff.ground_layer = ground_layer
			add_child(staff)
		"timekeeping":
			var watch := PocketWatch.new()
			watch.combat = combat
			watch.player = player
			watch.enemies = enemies
			watch.ground_layer = ground_layer
			add_child(watch)
			watch.setup("hellfire_pool")


## The Paladin: Holy Cleave on the Radiance trunk, hammer slams on Crusader, orbiting shields on Bastion.
func _add_paladin() -> void:
	var line: String = Upgrades.part(GameState.hero_id, GameState.weapon_part).get("line", "radiance")
	match line:
		"crusader":
			var slam := HammerSlam.new()
			slam.combat = combat
			slam.player = player
			slam.enemies = enemies
			slam.ground_layer = ground_layer
			add_child(slam)
			slam.setup("holy_cleave")
			var banner := WarBanner.new()
			banner.combat = combat
			add_child(banner)
			var hammers := HolyHammers.new()
			hammers.combat = combat
			hammers.ground_layer = ground_layer
			add_child(hammers)
			slam.banner = banner
			if GameState.has("crusader_charge"):
				var charge := HolyCharge.new()
				charge.combat = combat
				charge.ground_layer = ground_layer
				charge.on_end = slam.charge_slam
				add_child(charge)
		"bastion":
			var shields := OrbitShields.new()
			shields.combat = combat
			shields.player = player
			shields.enemies = enemies
			shields.ground_layer = ground_layer
			add_child(shields)
			shields.setup("holy_cleave")
			var minions := Minions.new()
			minions.combat = combat
			world.add_child(minions)
			var subs := BastionSubclasses.new()
			subs.combat = combat
			subs.minions = minions
			subs.ground_layer = ground_layer
			add_child(subs)
		_:
			var c := HolyCleave.new()
			c.combat = combat
			c.player = player
			c.enemies = enemies
			add_child(c)
			c.setup("holy_cleave")


func _unhandled_input(event: InputEvent) -> void:
	if not OS.is_debug_build() or not event is InputEventKey or not event.pressed or event.echo:
		return
	match (event as InputEventKey).keycode:
		KEY_F1:
			if not _boss_started:
				GameState.time = _length
		KEY_F2:
			_drop_slot()
		KEY_F3:
			GameState.god_mode = not GameState.god_mode
			print("god mode ", GameState.god_mode)
		KEY_F4:
			GameState.time += 60.0
		KEY_F5:
			_end_run(false)


func _start_boss() -> void:
	_boss_started = true
	if GameState.autopilot:
		print("smoke boss_start t=%d" % int(GameState.time))
	director.set_process(false)
	events.stop()
	var def := GameData.boss(boss_id)
	var radius := float(def["tune_arena_radius"])
	var center := player.position
	if world_map is CityMap:
		# The arena closes on the nearest open landmark (parking lot or burnt plaza), cleared of cars
		# and roofs, so it never sits on a building; the hero is pulled in if outside it.
		var city := world_map as CityMap
		center = city.arena_spot(player.position)
		city.clear_arena(center, radius + 24.0)
		if player.position.distance_to(center) > radius - 30.0:
			fx.play("fx_arena_warp", player.position, 0.6)
			player.position = center + Vector2(0, radius * 0.4)
			fx.play("fx_arena_warp", player.position, 0.6)
	# The arena closes: a ring of stones, nothing outside it, the hero stays inside.
	var ring: Array = GameData.decor()["arena_ring"]
	var stones := 26
	for i in stones:
		var feet := center + Vector2.from_angle(TAU * i / stones) * radius
		decor.place(ring[i % ring.size()], feet.round())
	enemies.clear_outside(center, radius)
	player.arena_center = center
	player.arena_radius = radius - 10.0
	boss = DoormanBoss.new() if boss_id == "doorman" else Boss.new()
	boss.enemies = enemies
	boss.player = player
	boss.fx = fx
	boss.sfx = sfx
	boss.ground_layer = ground_layer
	add_child(boss)
	boss.health_changed.connect(hud.set_boss_health)
	boss.defeated.connect(_on_boss_defeated)
	hud.show_boss(def["name"])
	boss.setup(boss_id, center + Vector2(0, -radius + 40))


func _on_boss_defeated(at: Vector2) -> void:
	_boss_beaten = true
	if GameState.autopilot:
		print("smoke boss_end t=%d" % int(GameState.time))
	var def := GameData.boss(boss_id)
	pickups.spawn("xp", float(def["tune_rank_xp"]), at)
	pickups.spawn("coin", float(def["tune_coins"]), at + Vector2(8, 4))
	for i in int(def["tune_materials"]):
		pickups.spawn("material", 1.0, at + Vector2(randf_range(-16, 16), randf_range(-8, 8)))
	pickups.spawn("boss_coin", 1.0, at + Vector2(-8, 4))
	# Let the loot fly in, then back to the hub.
	await get_tree().create_timer(1.5, false).timeout
	pickups.collect_all()
	await get_tree().create_timer(2.0, false).timeout
	_end_run(true)


func _on_enemy_killed(e: EnemyManager.Enemy) -> void:
	if e.controlled:
		return  # the boss drops its own loot when its death animation ends
	GameState.register_kill()
	pickups.drop_for_enemy(e.def, e.pos)
	sfx.play(String(e.def.get("sfx_death", "enemy_death")), -18.0)
	if GameState.has_jackpot("blood_price"):
		player.heal(float(GameData.file("boons")["tune_jackpots"]["blood_price"]["heal_per_kill"]))
	if GameState.boon_slot_due() and slot == null:
		GameState.open_boon_slot()
		_drop_slot.call_deferred()


func _drop_slot() -> void:
	if slot != null:
		return
	slot = BoonSlotProp.new()
	slot.player = player
	slot.sfx = sfx
	var at := player.position + Vector2.from_angle(randf() * TAU) * 56.0
	if player.arena_radius > 0.0:
		at = player.arena_center + (at - player.arena_center).limit_length(player.arena_radius - 16.0)
	slot.position = at.round()
	world.add_child(slot)
	slot.activated.connect(picker.open)


func _on_boon_picked(jackpot: bool) -> void:
	_frame_usec = 0  # the paused picker is not a slow frame
	if slot:
		slot.show_result(jackpot)
		var used := slot
		slot = null
		get_tree().create_timer(0.8 if jackpot else 0.0, false).timeout.connect(used.finish)
	if GameState.boon_slot_due():
		GameState.open_boon_slot()
		_drop_slot()


func _end_run(won: bool, restart := false) -> void:
	if _ended:
		return
	_ended = true
	var keep := 1.0 if won else float(GameData.progression()["run"]["coins_kept_on_death"])
	var gained := SaveData.add_run_result({
		"hero": GameState.hero_id, "level": String(district["level"]) if GameState.difficulty == "normal" else String(district["level"]) + "_" + GameState.difficulty, "won": won,
		"rank_xp": GameState.rank_xp, "coins": int(GameState.coins * keep),
		"materials": int(GameState.materials), "boss_coins": GameState.boss_coins,
		"field_slots": GameState.field_slots,
	})
	GameState.last_result = {
		"won": won, "time": GameState.time, "kills": GameState.kills,
		"boons": GameState.boon_stacks.duplicate(), "jackpots": GameState.jackpots.duplicate(),
		"gained": gained,
	}
	get_tree().paused = false
	get_tree().change_scene_to_file.call_deferred("res://scenes/run.tscn" if restart else HUB_SCENE)


func _smoke_report() -> void:
	## Smoke test: real time between frames (headless runs as fast as it can), one line per minute.
	var now := Time.get_ticks_usec()
	if _frame_usec > 0:
		var ms := (now - _frame_usec) / 1000.0
		_worst_ms = maxf(_worst_ms, ms)
		_sum_ms += ms
		_frames += 1
	_frame_usec = now
	if GameState.time < _smoke_next_report:
		return
	_smoke_next_report += _smoke_report_every
	# Walkers standing inside a building or blocker (should stay 0), and the boss on a roof.
	var inside := 0
	for e in enemies.active:
		if not e.flying and not e.dying and not e.controlled and world_map.is_blocked(e.pos):
			inside += 1
	if boss and boss.e and world_map.is_blocked(boss.e.pos):
		inside += 1000
	var lights := 0
	if world_map is CityMap:
		lights = (world_map as CityMap).lights_in(Rect2(player.position - Vector2(320, 180), Vector2(640, 360)))
	print("smoke inside=%d lights_on_screen=%d" % [inside, lights])
	print("smoke t=%ds alive=%d kills=%d hp=%d/%d xp=%d coins=%d boons=%s jackpots=%s slots=%d cursed=%s boss=%s dashes=%d frame_ms avg=%.2f worst=%.2f" % [
		GameState.time, enemies.alive_count(), GameState.kills, player.health, player.max_health,
		GameState.rank_xp, GameState.coins, GameState.boon_stacks, GameState.jackpots,
		GameState.field_slots, GameState.cursed, ("%d/%d" % [boss.e.hp, boss.e.max_hp]) if boss and boss.e else "-",
		player.dash_count, _sum_ms / maxi(_frames, 1), _worst_ms])
	_worst_ms = 0.0
	_sum_ms = 0.0
	_frames = 0
