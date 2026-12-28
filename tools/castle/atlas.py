"""Packs the textures of the gothic style into one atlas for all new models.

python tools/castle/atlas.py
reads  assets/castle/atlas/atlas.json, the only list of layers and looks,
writes atlas.png (colour, alpha = hollows) and atlas_n.png (relief, alpha = roughness).
Godot imports both as arrays of layers, so every cell still tiles. A mesh keeps
the number of its look (KINDS) in UV2.x.

To extend: add a texture to textures.py and run it, append its name to "layers"
and a look to "kinds", run this file. Only append: models remember the numbers.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CELL = 1024
SHEET = json.loads((ROOT / "assets/castle/atlas/atlas.json").read_text(encoding="utf-8"))
COLUMNS, LAYERS = SHEET["columns"], SHEET["layers"]
KINDS = [look["name"] for look in SHEET["kinds"]]


def main():
    from PIL import Image
    rows = -(-len(LAYERS) // COLUMNS)
    for look in SHEET["kinds"]:
        assert look["layer"] in LAYERS, look
    for tail in ("", "_n"):
        sheet = Image.new("RGBA", (CELL * COLUMNS, CELL * rows))
        for i, name in enumerate(LAYERS):
            cell = Image.open(ROOT / f"assets/castle/textures/{name}{tail}.png").convert("RGBA")
            # Channel by channel: alpha is data here and must not weigh the colour.
            cell = Image.merge("RGBA", [c.resize((CELL, CELL), Image.BOX) for c in cell.split()])
            sheet.paste(cell, (i % COLUMNS * CELL, i // COLUMNS * CELL))
        out = ROOT / f"assets/castle/atlas/atlas{tail}.png"
        sheet.save(out)
        # Godot has to cut the sheet into as many rows as there are now.
        settings = out.with_name(out.name + ".import")
        text = settings.read_text(encoding="utf-8")
        settings.write_text(re.sub(r"slices/vertical=\d+", f"slices/vertical={rows}", text), encoding="utf-8", newline="\n")
        print("saved", out.name, sheet.size, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
