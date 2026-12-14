# stl-3d-viewer

A [Claude Code](https://claude.com/claude-code) skill that turns STL files into a lit, interactive 3D web page:
turn it, explode it, cut through it and toggle parts, on a desktop or a phone.

## Install

```bash
git clone https://github.com/bwitlin/stl-3d-viewer ~/.claude/skills/stl-3d-viewer
```

Then ask Claude Code to "make a 3D viewer" of your print files, or type `/stl-3d-viewer`.

## Without Claude

```bash
python3 scripts/build_viewer.py config.json out
python3 -m http.server -d out
```

The config format is documented at the top of `scripts/build_viewer.py`. The page loads three.js from a CDN.

## Examples

### Pyramid light stand

The stand is my design. The pyramid on it is a plain stand-in shape for the "Impossible Pyramid" by RJ Design,
and the plate, light and cable are approximate stand-ins.

| ![Pyramid light stand, assembled](images/pyramid-assembled.jpg) | ![Pyramid light stand, exploded](images/pyramid-exploded.jpg) |
|---|---|
| Assembled | Exploded |

### Charger dock

My own dock for an Anker Prime charger and power banks, with stand-ins for the bought parts.
Not an Anker product and not affiliated with Anker.

| ![Charger dock, assembled](images/dock-assembled.jpg) | ![Charger dock, exploded](images/dock-exploded.jpg) |
|---|---|
| Assembled | Exploded |

### AP2 coupler housing

My own accessory design for AirPods Pro 2, showing four housing parts. Not affiliated with Apple.

| ![AP2 coupler housing, assembled](images/ap2-assembled.jpg) | ![AP2 coupler housing, exploded](images/ap2-exploded.jpg) |
|---|---|
| Assembled | Exploded |

## License

MIT for the skill and its code. The example images show designs that are not licensed for reuse.
