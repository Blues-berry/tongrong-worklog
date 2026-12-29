import hashlib
import html
import json
import os

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "02_游戏APK", "game-apks-2026-12-21"))
items = [
    ("解压小能手", "jieya_xiaonengshou.apk"),
    ("美好食光", "meihao_shiguang.apk"),
    ("胡胡乐", "huhule.apk"),
    ("救了只鸭", "jiule_zhiya.apk"),
    ("疯狂找一找", "fengkuang_zhaoyizhao.apk"),
    ("抓一只羊", "zhuayiyang.apk"),
    ("爷爷的农院", "yeyede_nongyuan.apk"),
    ("真香大饭店", "zhenxiang_dafandian.apk"),
    ("合个鸭子", "hege_yazi.apk"),
]

rows = []
for name, filename in items:
    path = os.path.join(root, filename)
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    size_mb = os.path.getsize(path) / 1024 / 1024
    rows.append(
        f"<tr><td>{html.escape(name)}</td>"
        f"<td>{size_mb:.1f} MB</td>"
        f"<td><a href='{html.escape(filename)}'>下载 APK</a></td>"
        f"<td><code>{digest.hexdigest()[:16]}</code></td></tr>"
    )

page = """<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>九个小游戏 APK</title>
<style>
body{font-family:system-ui,-apple-system,"Microsoft YaHei",sans-serif;margin:24px;line-height:1.5}
table{border-collapse:collapse;width:100%;max-width:900px}
th,td{border:1px solid #ddd;padding:8px;text-align:left}
code{font-size:12px}
</style>
<h1>九个小游戏 APK</h1>
<p>来源为投放后台 2026-12-21 生成的覆盖更新 URL。下载前请确认手机允许安装未知来源应用。</p>
<table><thead><tr><th>游戏</th><th>大小</th><th>文件</th><th>SHA-256 前 16 位</th></tr></thead>
<tbody>""" + "".join(rows) + "</tbody></table></html>"

with open(os.path.join(root, "index.html"), "w", encoding="utf-8") as handle:
    handle.write(page)
with open(os.path.join(root, "mobile-download-manifest.json"), "w", encoding="utf-8") as handle:
    json.dump(
        [
            {
                "name": name,
                "file": filename,
                "sha256": hashlib.sha256(open(os.path.join(root, filename), "rb").read()).hexdigest(),
            }
            for name, filename in items
        ],
        handle,
        ensure_ascii=False,
        indent=2,
    )
print(os.path.join(root, "index.html"))
