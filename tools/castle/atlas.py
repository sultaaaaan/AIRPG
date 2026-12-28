"""One atlas out of the castle textures, for new buildings in the same style.

python tools/castle/atlas.py
writes assets/castle/atlas/atlas.png (colour, alpha = hollows) and atlas_n.png
(relief, alpha = roughness). Godot imports both as arrays of LAYERS, so every
cell still tiles. A mesh keeps the number of its look (KINDS) in UV2.x.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CELL, COLUMNS = 1024, 4
LAYERS = ("ashlar", "flags", "grain", "wood", "bark", "cloth", "rock", "swirl")
# Order of CastleAtlas.KINDS in scripts/world/castle_atlas.gd.
KINDS = ("ashlar", "flags", "trim", "cloth_stone", "grain", "rock", "swirl", "wood", "bark", "cloth", "clod", "dark", "lamp")


def main():
    from PIL import Image
    for tail in ("", "_n"):
        sheet = Image.new("RGBA", (CELL * COLUMNS, CELL * (len(LAYERS) // COLUMNS)))
        for i, name in enumerate(LAYERS):
            cell = Image.open(ROOT / f"assets/castle/textures/{name}{tail}.png").convert("RGBA")
            # Channel by channel: alpha is data here and must not weigh the colour.
            cell = Image.merge("RGBA", [c.resize((CELL, CELL), Image.BOX) for c in cell.split()])
            sheet.paste(cell, (i % COLUMNS * CELL, i // COLUMNS * CELL))
        out = ROOT / f"assets/castle/atlas/atlas{tail}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out)
        print("saved", out.name, sheet.size, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
