#!/usr/bin/env python3
"""Build a lit three.js 3D viewer page from STL files, ready to publish as a claude.ai Artifact.

Usage:
  build_viewer.py <config.json> <out_dir>

config.json (all paths absolute; units mm; CAD files Z-up, all parts in one shared assembly frame):
{
  "title": "Charger dock v5.2 3D",           # page <title> and heading
  "subtitle": "body v5.2 (Dec 10) · hatch v5.1",  # version line under the heading: say what build this is
  "parts": [
    {"name": "Dock body", "file": "/abs/Dock_Body.stl", "color": "#ecebe6"},
    {"name": "Hatch", "file": "/abs/Charger_Hatch.stl", "color": "#ecebe6", "explode": [0, 0, -40]},
    {"name": "USB-C cables", "file": "/abs/view-only/cables.stl", "color": "#2b2e33",
     "explode": [0, 60, 215], "reference": true}
  ],
  "notes": "optional one line shown under the controls",
  "motion": {                                 # optional: one slider (plus Play) that turns linked parts
    "label": "Dial", "min": -12, "max": 79.2, "start": 0, "center": 33.6,
    "stops": [[-12, "Left hose"], [33.6, "Both open"], [79.2, "Right hose"]],
    "joints": [{"parts": ["Dial"], "point": [0, 0, 48], "axis": [0, 1, 0], "ratio": 1},
               {"parts": ["Flap"], "point": [0, 0, 0], "axis": [0, 1, 0], "ratio": -1.666666667}]
  }
}
Part keys: name (unique), file (required); color (hex, default white PETG #ecebe6); explode ([x,y,z] mm, CAD
frame, moved by the Explode slider; the camera pulls back to keep every exploded part on screen); visible (shown at start, default true; a part not shown at start
loads only when the viewer turns it on, so big view-only files cost nothing until asked for); reference (bought or
view-only geometry, labeled "ref"); ghost (an outer part the See-through slider fades so the parts inside
stay visible; the slider appears when any part has it); hides (names of parts this part already contains: they are covered
while it is shown; only for a part that cannot be split, since a merged part cannot explode).

Writes <out_dir>/index.html and <out_dir>/parts/<nn>-<slug>.stl.b64.txt (the Artifact host serves text, not
.stl, so each STL ships as base64 text and the page decodes it). Measures every STL so the page frames the
whole assembly from the start. motion: the slider value is the input angle in degrees from the exported pose
(start); each joint turns its parts by ratio x value about the line through point (CAD frame, mm) along axis,
right-handed. Take every number (axes, ratio, end stops) from the project's own measured sources, never from
memory. Prints one line per part (triangles, size, sha256) and the Artifact publish
arguments. Fails loudly on a bad config, a missing or unreadable STL, or files over the host limits.
"""
import base64, hashlib, html, json, math, os, re, struct, sys

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "viewer-template.html")
TEXT_FILE_LIMIT = 16 * 1024 * 1024      # Artifact host: 16 MB per text file
TOTAL_LIMIT = 64 * 1024 * 1024          # Artifact host: 64 MB per publish
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
NUM = rb"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"


def fail(msg):
    sys.exit("build_viewer: " + msg)


def read_stl(data, path):
    """Return (triangle count, (min xyz, max xyz)); fail if the bytes are not a readable, finite STL."""
    pts = None
    if len(data) >= 84:
        n = struct.unpack("<I", data[80:84])[0]
        if n > 0 and len(data) == 84 + 50 * n:
            pts = [struct.unpack_from("<9f", data, 84 + 50 * i + 12) for i in range(n)]
            pts = [t[j:j + 3] for t in pts for j in (0, 3, 6)]
    if pts is None:
        if not data[:512].lstrip().lower().startswith(b"solid"):
            fail(f"{path}: not a binary STL (size does not match its triangle count) and not ASCII")
        facets = re.findall(rb"facet\s.*?endfacet", data, re.S | re.I)
        if not facets:
            fail(f"{path}: ASCII STL with no complete facets")
        pts = []
        for fct in facets:
            v = re.findall(rb"vertex\s+(" + NUM + rb")\s+(" + NUM + rb")\s+(" + NUM + rb")", fct, re.I)
            if len(v) != 3:
                fail(f"{path}: an ASCII facet has {len(v)} vertices, not 3")
            pts += [tuple(float(c) for c in vv) for vv in v]
        n = len(facets)
    if not all(math.isfinite(c) for pt in pts for c in pt):
        fail(f"{path}: has non-finite (NaN or infinite) coordinates; re-export it")
    lo = tuple(min(pt[k] for pt in pts) for k in range(3))
    hi = tuple(max(pt[k] for pt in pts) for k in range(3))
    if lo == hi:
        fail(f"{path}: all vertices are one point; the part is empty")
    return n, (lo, hi)


def check_config(cfg):
    if not isinstance(cfg.get("title"), str) or not cfg["title"].strip():
        fail("config needs a non-empty title")
    parts = cfg.get("parts")
    if not isinstance(parts, list) or not parts:
        fail("config needs at least one part")
    names = [p.get("name") for p in parts]
    if any(not isinstance(nm, str) or not nm.strip() for nm in names) or len(set(names)) != len(names):
        fail("every part needs a unique, non-empty name (hides finds parts by name)")
    for p in parts:
        nm = p["name"]
        if "color" in p and not HEX.match(str(p["color"])):
            fail(f"part {nm!r}: color must look like #ecebe6")
        e = p.get("explode")
        if e is not None and not (isinstance(e, list) and len(e) == 3 and all(isinstance(c, (int, float)) and not isinstance(c, bool) and math.isfinite(c) for c in e)):
            fail(f"part {nm!r}: explode must be three numbers [x, y, z] in mm")
        h = p.get("hides", [])
        if not isinstance(h, list) or any(x not in names or x == nm for x in h):
            fail(f"part {nm!r}: hides must list names of other parts")
        if not all(isinstance(p.get(k, False), bool) for k in ("visible", "reference", "ghost")):
            fail(f"part {nm!r}: visible, reference and ghost must be true or false")
    m = cfg.get("motion")
    if m is not None:
        num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
        vec = lambda v: isinstance(v, list) and len(v) == 3 and all(num(c) for c in v)
        if not isinstance(m, dict) or not isinstance(m.get("label"), str) or not m["label"].strip():
            fail("motion needs a label")
        if not all(num(m.get(k)) for k in ("min", "max", "start")) or not m["min"] <= m["start"] <= m["max"] or m["min"] >= m["max"]:
            fail("motion needs numbers min < max with min <= start <= max")
        if "center" in m and not (num(m["center"]) and m["min"] <= m["center"] <= m["max"]):
            fail("motion center must be a number between min and max")
        st = m.get("stops", [])
        if not isinstance(st, list) or any(not (isinstance(x, list) and len(x) == 2 and num(x[0]) and isinstance(x[1], str)) for x in st):
            fail("motion stops must be [[angle, \"name\"], ...]")
        js, seen = m.get("joints"), set()
        if not isinstance(js, list) or not js:
            fail("motion needs at least one joint")
        for j in js:
            if not isinstance(j, dict) or not vec(j.get("point")) or not vec(j.get("axis")) or not num(j.get("ratio")) or not any(j["axis"]):
                fail("each motion joint needs point [x,y,z], a non-zero axis [x,y,z] and a ratio")
            if not isinstance(j.get("parts"), list) or not j["parts"] or any(x not in names or x in seen for x in j["parts"]):
                fail("each motion joint lists part names, each part in one joint only")
            seen.update(j["parts"])


def main():
    if len(sys.argv) != 3:
        fail("usage: build_viewer.py <config.json> <out_dir>")
    cfg = json.load(open(sys.argv[1]))
    check_config(cfg)
    out = os.path.abspath(sys.argv[2])
    os.makedirs(os.path.join(out, "parts"), exist_ok=True)

    page_parts, total, lo, hi = [], 0, [math.inf] * 3, [-math.inf] * 3
    plo_all, phi_all = [math.inf] * 3, [-math.inf] * 3   # printed parts only: the size shown on the page
    elo, ehi = [math.inf] * 3, [-math.inf] * 3           # whole scene with every part fully exploded: camera framing
    for i, p in enumerate(cfg["parts"], 1):
        f = p.get("file")
        if not isinstance(f, str) or not os.path.isabs(f) or not os.path.isfile(f):
            fail(f"part {p['name']!r}: file must be an absolute path to an existing STL, got {f!r}")
        data = open(f, "rb").read()
        tris, (plo, phi) = read_stl(data, f)
        lo = [min(a, b) for a, b in zip(lo, plo)]
        hi = [max(a, b) for a, b in zip(hi, phi)]
        e = p.get("explode") or [0, 0, 0]
        elo = [min(a, b + c) for a, b, c in zip(elo, plo, e)]
        ehi = [max(a, b + c) for a, b, c in zip(ehi, phi, e)]
        if not p.get("reference", False):
            plo_all = [min(a, b) for a, b in zip(plo_all, plo)]
            phi_all = [max(a, b) for a, b in zip(phi_all, phi)]
        b64 = base64.b64encode(data)
        if len(b64) > TEXT_FILE_LIMIT:
            fail(f"{f}: {len(b64)/1e6:.1f} MB as base64, over the 16 MB per-file limit; export a coarser mesh "
                 "and label the viewer as a preview mesh (see SKILL.md)")
        # Lowercase plus a part number: no two parts can share a file, even on a case-insensitive disk.
        rel = f"parts/{i:02d}-{(re.sub(r'[^a-z0-9]+', '-', p['name'].lower()).strip('-') or 'part')}.stl.b64.txt"
        open(os.path.join(out, rel), "wb").write(b64)
        total += len(b64)
        sha = hashlib.sha256(data).hexdigest()
        page_parts.append({
            "name": p["name"], "url": rel, "bytes": len(b64), "color": p.get("color", "#ecebe6"),
            "explode": p.get("explode"), "visible": p.get("visible", True),
            "reference": p.get("reference", False), "ghost": p.get("ghost", False), "hides": p.get("hides", []), "sha": sha[:12],
        })
        print(f"  {p['name']}: {tris} triangles, {len(b64)/1e6:.2f} MB base64, sha256 {sha[:12]}  ({f})")

    page_cfg = {"title": cfg["title"], "subtitle": cfg.get("subtitle", ""), "notes": cfg.get("notes", ""),
                "bounds": {"min": lo, "max": hi}, "explodeBounds": {"min": elo, "max": ehi},
                "size": [round(b - a, 1) for a, b in zip(plo_all, phi_all)] if math.isfinite(plo_all[0]) else None,
                "parts": page_parts, "motion": cfg.get("motion")}
    tpl = open(TEMPLATE, encoding="utf-8").read()
    for key in ("/*__CONFIG__*/", "__TITLE__"):
        if tpl.count(key) != 1:
            fail(f"template must hold the {key} marker exactly once")
    # Title first, config second, so text inside the config is never touched. Escaping every "<" keeps the
    # JSON from closing or confusing the script block.
    tpl = tpl.replace("__TITLE__", html.escape(cfg["title"]))
    cfg_js = json.dumps(page_cfg, ensure_ascii=False).replace("<", "\\u003c")
    tpl = tpl.replace("/*__CONFIG__*/", "const CONFIG = " + cfg_js + ";")
    page = tpl.encode("utf-8")
    if total + len(page) > TOTAL_LIMIT:
        fail(f"total {(total + len(page))/1e6:.1f} MB is over the 64 MB publish limit; drop parts or use coarser meshes")
    open(os.path.join(out, "index.html"), "wb").write(page)

    files = {pp["url"]: {"from": os.path.join(out, pp["url"]), "contentType": "text/plain"} for pp in page_parts}
    print(f"\nprinted parts {page_cfg['size']} mm, whole scene {[round(b - a, 1) for a, b in zip(lo, hi)]} mm (CAD x, y, z)")
    print(f"wrote {out}/index.html and {len(page_parts)} part files, {(total + len(page))/1e6:.1f} MB total")
    print("Artifact publish arguments:")
    print(json.dumps({"file_path": os.path.join(out, "index.html"), "files": files, "icon": "cube"}, indent=1))


if __name__ == "__main__":
    main()
