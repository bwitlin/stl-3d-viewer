# Extras some projects need

The template covers the common case. These are ways to extend the built page.

| Need | How |
|---|---|
| Switch between design variants | Build each variant once and cache it. Guard the switch with a request token (`if (id !== wanted) return`) so a slow big load cannot replace a newer small one. |
| Variant chips that show a number | Chip label plus the metric; put the detail in the tooltip. |
| Many repeated parts placed by a rule | Indexed mesh files (uint32 vertex count, uint32 triangle count, float32 positions, uint32 indices), base64 text. |
| Mirror, metal or see-through parts, glowing light | RoomEnvironment with PMREMGenerator as the environment map; MeshPhysicalMaterial with transmission; set `renderOrder` and `depthWrite: false` on see-through parts. |
| Bought parts drawn in code | CylinderGeometry, or TubeGeometry along a path. Mark them reference. |
| Screw or assembly motion with a Play button | Turn = 2π · travel / lead. Respect reduced motion. Key the geometry cache by file name. |
| Gears, a flap or any parts that turn together | Built in: the config `motion` key (see `scripts/build_viewer.py`) adds a slider plus Play that turns each joint's parts by its ratio about its axis line; Play is off under reduced motion. Take axes, ratio and end stops from the project's measured sources. Mark the outer parts `ghost` so the See-through slider shows them working. |
| Review sheet around the viewer | Colors from CSS tokens that follow light and dark mode; a color legend over the canvas; a pull-apart slider. |
