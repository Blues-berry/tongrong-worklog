import glob
import io
import os
import zipfile
from collections import Counter
from PIL import Image

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
extensions = (".png", ".jpg", ".jpeg", ".webp")
for path in sorted(glob.glob(os.path.join(root, "*.apk"))):
    sizes = Counter()
    readable = 0
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.lower().endswith(extensions):
                continue
            try:
                image = Image.open(io.BytesIO(archive.read(name)))
                sizes[(image.width, image.height)] += 1
                readable += 1
            except Exception:
                pass
    print(os.path.basename(path), "images", readable, "top_sizes", sizes.most_common(12))
