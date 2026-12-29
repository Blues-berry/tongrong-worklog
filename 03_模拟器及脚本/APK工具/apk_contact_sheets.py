import glob
import io
import os
import zipfile
from PIL import Image, ImageDraw, ImageFont

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
out = os.path.join(os.path.dirname(root), "game-apk-previews")
os.makedirs(out, exist_ok=True)
extensions = (".png", ".jpg", ".jpeg", ".webp")
font = ImageFont.load_default()

for path in sorted(glob.glob(os.path.join(root, "*.apk"))):
    candidates = []
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.lower().endswith(extensions):
                continue
            try:
                image = Image.open(io.BytesIO(archive.read(name))).convert("RGB")
                score = image.width * image.height
                if score >= 120000:
                    candidates.append((score, name, image.copy()))
            except Exception:
                continue
    candidates.sort(reverse=True, key=lambda item: item[0])
    selected = candidates[:12]
    cell_w, cell_h = 240, 190
    sheet = Image.new("RGB", (cell_w * 4, cell_h * 3), "white")
    draw = ImageDraw.Draw(sheet)
    for index, (_, name, image) in enumerate(selected):
        thumb = image.copy()
        thumb.thumbnail((cell_w - 10, cell_h - 32))
        x = (index % 4) * cell_w + (cell_w - thumb.width) // 2
        y = (index // 4) * cell_h + 4
        sheet.paste(thumb, (x, y))
        label = os.path.basename(name)[:32]
        draw.text(((index % 4) * cell_w + 4, cell_h * (index // 4) + cell_h - 24), label, fill="black", font=font)
    output = os.path.join(out, os.path.splitext(os.path.basename(path))[0] + ".jpg")
    sheet.save(output, quality=90)
    print(output)
