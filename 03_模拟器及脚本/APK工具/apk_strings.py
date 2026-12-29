import glob
import os
import re
import zipfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
for path in sorted(glob.glob(os.path.join(root, "*.apk"))):
    with zipfile.ZipFile(path) as archive:
        candidates = [
            name
            for name in archive.namelist()
            if name.endswith(("main.js", "game.js", ".jsc"))
        ]
        print("\n" + os.path.basename(path), "candidates", len(candidates))
        for name in candidates[:5]:
            data = archive.read(name)
            text = data.decode("utf-8", "ignore")
            strings = re.findall(r"[ -~]{6,}", text)
            matches = [
                value
                for value in strings
                if any(
                    key in value.lower()
                    for key in (
                        "http",
                        "level",
                        "score",
                        "coin",
                        "reward",
                        "ad",
                        "cocos",
                        "share",
                        "wx",
                        "task",
                    )
                )
            ]
            print(name, len(data), matches[:20])
