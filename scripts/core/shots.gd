class_name Shots
extends RefCounted
## Smoke test screenshots (-- --smoke --shots): saves the viewport to user://shots/<name>.png.


static func enabled() -> bool:
	return OS.get_cmdline_user_args().has("--shots")


static func take(node: Node, name: String) -> void:
	await RenderingServer.frame_post_draw
	var dir := "user://shots"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	var path := ProjectSettings.globalize_path("%s/%s.png" % [dir, name])
	node.get_viewport().get_texture().get_image().save_png(path)
	print("shot ", path)
