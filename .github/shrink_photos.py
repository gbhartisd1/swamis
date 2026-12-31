"""Make uploaded photos web-sized and remove hidden data such as GPS location."""
import sys
from pathlib import Path
from PIL import Image, ImageOps

LONGEST_SIDE = 2000
METADATA = ("exif", "xmp", "XML:com.adobe.xmp", "photoshop", "comment")

for path in sorted(Path(sys.argv[1]).rglob("*")):
    if path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
        continue
    with Image.open(path) as original:
        if max(original.size) <= LONGEST_SIDE and not any(k in original.info for k in METADATA):
            continue
        kind = original.format
        color_profile = original.info.get("icc_profile")
        photo = ImageOps.exif_transpose(original)
        photo.load()
    photo.thumbnail((LONGEST_SIDE, LONGEST_SIDE), Image.Resampling.LANCZOS)
    photo.info = {}
    options = {"icc_profile": color_profile} if color_profile else {}
    if kind in ("JPEG", "WEBP"):
        options["quality"] = 85
    photo.save(path, kind, **options)
    print("resized", path)
