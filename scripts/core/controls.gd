class_name Controls
extends RefCounted
## Registers the movement actions at runtime: WASD, arrows, gamepad left stick and d-pad;
## dash: Space, Shift, gamepad shoulders.


const MOVES := {
	"move_left": [KEY_A, KEY_LEFT, JOY_BUTTON_DPAD_LEFT, JOY_AXIS_LEFT_X, -1.0],
	"move_right": [KEY_D, KEY_RIGHT, JOY_BUTTON_DPAD_RIGHT, JOY_AXIS_LEFT_X, 1.0],
	"move_up": [KEY_W, KEY_UP, JOY_BUTTON_DPAD_UP, JOY_AXIS_LEFT_Y, -1.0],
	"move_down": [KEY_S, KEY_DOWN, JOY_BUTTON_DPAD_DOWN, JOY_AXIS_LEFT_Y, 1.0],
}


static func ensure() -> void:
	for action: String in MOVES:
		if InputMap.has_action(action):
			continue
		var m: Array = MOVES[action]
		InputMap.add_action(action, 0.25)
		for keycode: int in [m[0], m[1]]:
			var key := InputEventKey.new()
			key.physical_keycode = keycode
			InputMap.action_add_event(action, key)
		var pad := InputEventJoypadButton.new()
		pad.button_index = m[2]
		InputMap.action_add_event(action, pad)
		var stick := InputEventJoypadMotion.new()
		stick.axis = m[3]
		stick.axis_value = m[4]
		InputMap.action_add_event(action, stick)
	if not InputMap.has_action("dash"):
		InputMap.add_action("dash")
		for keycode: int in [KEY_SPACE, KEY_SHIFT]:
			var key := InputEventKey.new()
			key.physical_keycode = keycode
			InputMap.action_add_event("dash", key)
		for b: int in [JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_LEFT_SHOULDER]:
			var pad := InputEventJoypadButton.new()
			pad.button_index = b
			InputMap.action_add_event("dash", pad)
