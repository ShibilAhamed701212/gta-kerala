"""Write full resolution pairs. Supply one or more building reference directories."""

from pathlib import Path
import sys
from PIL import Image

base = Path(__file__).resolve().parent
dest = base / "comparisons"
dest.mkdir(exist_ok=True)
for p in sorted((base / "renders").glob("*.png")):
    photo = next(
        Path(d) / (p.stem + ".jpg")
        for d in sys.argv[1:]
        if (Path(d) / (p.stem + ".jpg")).exists()
    )
    a, b = Image.open(photo), Image.open(p)
    assert a.size == b.size
    pair = Image.new("RGB", (2 * a.width, a.height))
    pair.paste(a)
    pair.paste(b, (a.width, 0))
    pair.save(dest / photo.name, quality=93)
