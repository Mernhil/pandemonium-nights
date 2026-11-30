# Making a mock-up in Godot

Use the Godot editor to place tiles and art freely, then tell Claude the file: it reads the positions
and builds zones, layouts or new art from it.

1. In Godot, open `scenes/mockups/mockup_template.tscn` and **Save Scene As** a new name in the same
   folder (for example `ruins_idea.tscn`), so the template stays clean.
2. **Ground:** select the `Ground` node. In the bottom panel open **TileMap**, then the **Terrains** tab,
   pick terrain set 0 and a material (grass_dark, dirt, path, field, stone, water...), choose the
   **Connect** or **Path** tool and paint. Edges and corners are picked automatically.
   Paint plain grass first with the **Tiles** tab (the `terrain_grass_grass_dark` atlas, column 6 =
   grass).
3. **Props:** select the `Props` node, then drag files from the FileSystem dock into the 2D view:
   `art/props/*.png` for static props, `art/<name>/<name>.tres` for animated ones (characters,
   enemies, slots, effects). Move with the mouse; Ctrl+drag snaps.
4. The yellow frame is one game screen (640x360) for scale.
5. Save, then tell Claude the scene name. To show an idea instead of a layout, a screenshot works too.
