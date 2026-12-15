# stl-3d-viewer

A Claude Code skill that turns STL files into a lit, interactive 3D web page:
turn it, explode it, cut through it and toggle parts, on a desktop or a phone.
Outer parts can be shown with transparency, and parts that move together, like gears, turn with a slider.

## How I use it

I use this skill with Claude Code to check my models and assemblies before I commit a change or print a part. Seeing the parts turned, exploded and cut through is much easier than reading measurements.

![The viewer on a desktop: controls on the left, the AP2 coupler see-through on the right with the dial turned to the right-hose stop](images/viewer-desktop.jpg)

On a phone the controls fold into a bottom sheet that keeps the Explode, See-through and Dial sliders in reach. Tap the handle to open it.

| ![Phone, controls folded](images/viewer-phone-folded.jpg) | ![Phone, controls open](images/viewer-phone-open.jpg) |
|---|---|
| Controls folded | Controls open |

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

### Charger dock

![The finished charger dock with four power banks standing in it, from its assembly guide](images/dock-finished.jpg)

My desk dock that stands Anker Prime power banks upright with their screens visible and hides the Anker Prime
charger that charges them. The banks, charger, cables and screws are stand-ins. Not made by or affiliated with Anker.

[Open the 3D viewer](https://claude.ai/artifact/CGiXSRqknSKXFs5Tiqca6L)

| ![Charger dock, assembled](images/dock-assembled.jpg) | ![Charger dock, exploded](images/dock-exploded.jpg) |
|---|---|
| Assembled | Exploded |

### AP2 coupler

![The finished AP2 coupler mounted on the fume extractor with both hoses attached, from its assembly guide](images/ap2-finished.jpg)

My two-machine diverter for the xTool SafetyPro AP2 Max fume extractor: a dial turns a geared flap that picks which
hose is live, with a center "both open" position. All eleven printed parts and the
magnets are shown, seen from the back, exploded along the dial axis in assembly order. The Dial slider turns the dial,
both gears and the flap at the real 5:3 ratio. Not made by or affiliated with xTool.

[Open the 3D viewer](https://claude.ai/artifact/PaU7zEx8tYSfZPDG6L18dM)

| ![AP2 coupler, assembled](images/ap2-assembled.jpg) | ![AP2 coupler, exploded](images/ap2-exploded.jpg) |
|---|---|
| Assembled | Exploded |

## License

MIT for the skill and its code. The example images show designs that are not licensed for reuse.
