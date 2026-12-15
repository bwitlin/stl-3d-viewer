---
name: stl-3d-viewer
description: >-
  Build a lit, interactive 3D web viewer page from STL files to review or share a part or assembly: turn, zoom,
  explode, cut and toggle parts. Use when asked to "see it in 3D", "make a viewer", or when a CAD round ends
  with new print files.
---

# STL 3D viewer

A lit 3D page you can turn, cut and share, instead of grey renders. One script turns STL files into that
page. Publish it as a claude.ai Artifact or host the folder anywhere static.

## Steps

1. **Pick the exact files.** The STLs of the current print version, never a scratch export. Bought parts,
   cables and fasteners go in as separate `"reference": true` parts, exported from the project's assembly
   script (a merged assembly STL cannot explode). No assembly script: export them from the CAD model, or
   draw simple stand-ins in their installed positions and call them approximate in the subtitle. Each
   connector belongs to exactly one group, and a cable's group holds both its end plugs, so it pulls free of
   both parts it joins. Give each group its own color and an explode offset that clears its neighbors.
2. **Write the config** (keys are documented at the top of `scripts/build_viewer.py`). The subtitle names
   each part's version and date.
   Outer shells that hide moving parts get `"ghost": true` (adds a See-through slider). Parts that turn
   together (gears, a flap) go in `motion` with axes and ratio from the project's measured sources.
3. **Build:** `python3 ~/.claude/skills/stl-3d-viewer/scripts/build_viewer.py <config.json> <out_dir>`.
   It checks every STL, prints triangles, size and sha256 per part, and prints the publish arguments.
4. **Look at it first.** Serve the folder (`python3 -m http.server -d <out_dir>`) and check: no console
   errors; every part toggle; explode at 100% with every part on (every part visible, none inside another,
   all on screen); all three cut directions; desktop and phone window sizes (on a phone the model stays framed above the bottom sheet, and the sheet folds away
   and back with its handle). With ghost parts: See-through at 100% with explode and a cut. With motion: every
   named stop, both directions, and Play.
5. **Publish** with the Artifact tool using the printed `file_path` and `files`. Artifacts start private.
6. **Hand over** the link, a screenshot and the STL paths.

## Rules

- Printed parts are the same bytes as the print files (the sha256 lines prove it). The one exception is a part
  too big for the host: a coarser export is allowed only if the subtitle says "preview mesh" for that part.
- Never publish a viewer of someone else's product or design as if it were yours.

## Extras

Variant switching, metal or mirror parts, parts drawn in code, assembly animation or a review sheet around
the viewer: read `references/extras.md`.
