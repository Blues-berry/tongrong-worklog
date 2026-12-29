import collections
import glob
import os
import zipfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
checks = [
    "assets/bin/Data",
    "assets/src",
    "assets/res",
    "lib/",
    "classes.dex",
    "META-INF/",
    "res/",
    "resources.arsc",
    "assets/index.js",
    "assets/project.json",
    "assets/cocos2d-js-min.js",
    "assets/main.js",
    "assets/game.js",
]

for path in sorted(glob.glob(os.path.join(root, "*.apk"))):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        top = collections.Counter(name.split("/")[0] for name in names)
        signatures = [
            check
            for check in checks
            if any(name == check or name.startswith(check) for name in names)
        ]
        print()
        print(os.path.basename(path), len(names), "top=", dict(top))
        print("sig=", signatures)
        print("sample=", names[:20])
