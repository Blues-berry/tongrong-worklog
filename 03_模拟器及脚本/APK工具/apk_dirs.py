import glob
import os
import zipfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
for path in sorted(glob.glob(os.path.join(root, "*.apk"))):
    dirs = set()
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if name.startswith("assets/assets/"):
                parts = name.split("/")
                if len(parts) >= 4:
                    dirs.add("/".join(parts[:4]))
    print("\n" + os.path.basename(path))
    print("\n".join(sorted(dirs)[:100]))
