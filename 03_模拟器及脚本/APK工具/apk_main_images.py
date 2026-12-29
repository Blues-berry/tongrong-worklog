import glob
import io
import os
import zipfile
from PIL import Image

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
for path in sorted(glob.glob(os.path.join(root, "*.apk"))):
    rows = []
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.startswith("assets/assets/main/"):
                continue
            if not name.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                continue
            try:
                image = Image.open(io.BytesIO(archive.read(name)))
                area = image.width * image.height
                if area >= 50000:
                    rows.append((area, image.width, image.height, name))
            except Exception:
                pass
    rows.sort(reverse=True)
    print("\n" + os.path.basename(path), len(rows))
    for row in rows[:30]:
        print(row[1], row[2], row[3])
