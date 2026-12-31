"""Writes catalog.json, the list the reader shows. With --check, validates everything instead."""
import json, pathlib, re, struct, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO, PLUGIN = "mf348/lights-out.crosspoint-plugin", "lights-out"
IMAGES = [("shelf-cat", "Shelf Cat", "A black cat asleep among the books"), ("moon", "Moon", "A cratered moon"),
          ("night-sea", "Night Sea", "A sailboat in moonlight"), ("mist", "Mist", "Mountains fading into fog"),
          ("last-train", "Last Train", "One more chapter, one more page, good night"), ("date-due", "Date Due", "A library slip, stamped tomorrow"),
          ("cassette", "Cassette", "Side B, played to the end"), ("front-page", "Front Page", "READER ASLEEP"),
          ("contours", "Contours", "A topographic map"), ("good-night", "Good Night", "A poster in large type")]
plugin = ROOT / f"{PLUGIN}.crosspoint-plugin"
version = json.loads((plugin / "manifest.json").read_text())["version"]
base = f"https://raw.githubusercontent.com/{REPO}/v{version}/"  # pinned to the release tag
SETS = [("images", "", "", (480, 800)), ("images-x3", "-x3", " (X3)", (528, 792))]  # folder, id suffix, title suffix, size
rows = [{"id": i + x, "title": t + label, "description": d, "url": f"{base}{folder}/lights-out-{i}{x}.bmp"}
        for folder, x, label, _ in SETS for i, t, d in IMAGES]
text = json.dumps({"images": rows}, indent=2) + "\n"
if "--check" not in sys.argv:
    (ROOT / "catalog.json").write_text(text)
    sys.exit(print(f"catalog.json: {len(rows)} images at v{version}"))
bad = []
def need(ok, what): ok or bad.append(what)
need((ROOT / "catalog.json").read_text() == text, "catalog.json is out of date: run python3 tools/catalog.py")
p = json.loads((plugin / "manifest.json").read_text())
need(p["name"] == PLUGIN and re.fullmatch(r"\d+\.\d+\.\d+", p["version"]), "plugin name or version")
need(json.loads((plugin / "device.json").read_text())["version"] == version, "device.json version differs")
need(sorted(p["files"]) == sorted(f.name for f in plugin.iterdir()), "plugin files list differs from the folder")
need((plugin / "README.md").read_text().isascii(), "the on-reader README must be plain ASCII")
for folder, x, _, size in SETS:
    need(sorted(f"lights-out-{i}{x}.bmp" for i, _, _ in IMAGES) == sorted(f.name for f in (ROOT / folder).iterdir()), f"{folder}/ differs from the list")
    for f in (ROOT / folder).glob("*.bmp"):
        b = f.read_bytes()
        need(b[:2] == b"BM" and struct.unpack("<ii", b[18:26]) == size and struct.unpack("<HI", b[28:34]) == (1, 0), f"{f.name}: not a {size[0]}x{size[1]} 1-bit BMP")
sys.exit("\n".join(bad) if bad else print(f"ok: {len(rows)} images, v{version}"))
