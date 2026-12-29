import glob
import os
import zipfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
for path in sorted(glob.glob(os.path.join(root, "*.apk"))):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        print("\n" + os.path.basename(path))
        for prefix in ("assets/src/", "assets/"):
            subset = [name for name in names if name.startswith(prefix)]
            print(prefix, "count", len(subset), "first", subset[:25])
            if prefix == "assets/src/":
                break
