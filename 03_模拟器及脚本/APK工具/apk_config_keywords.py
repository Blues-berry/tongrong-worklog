import glob
import json
import os
import zipfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
keywords = (
    "game",
    "match",
    "puzzle",
    "cash",
    "task",
    "farm",
    "sheep",
    "duck",
    "wood",
    "tower",
    "food",
    "hotpot",
    "kxplay",
    "find",
    "reward",
    "video",
    "vip",
)

for path in sorted(glob.glob(os.path.join(root, "*.apk"))):
    hits = []
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.endswith("/config.json"):
                continue
            try:
                config = json.loads(archive.read(name))
            except Exception:
                continue
            for value in config.get("paths", {}).values():
                if not value:
                    continue
                text = str(value[0])
                if any(keyword in text.lower() for keyword in keywords):
                    hits.append(text)
    print("\n" + os.path.basename(path))
    for hit in sorted(set(hits))[:80]:
        print(hit)
