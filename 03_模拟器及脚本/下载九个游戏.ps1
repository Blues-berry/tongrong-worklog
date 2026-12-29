# 维护 2026-12-21 的固定包集；手机页和分析工具都使用同一份 APK。
[CmdletBinding(SupportsShouldProcess)]
param([switch]$UseSavedUrls, [switch]$Force)
$ErrorActionPreference = 'Stop'
$base = Join-Path (Split-Path -Parent $PSScriptRoot) '02_游戏APK'
$root = Join-Path $base 'game-apks-2026-12-21'
$items = Get-Content -LiteralPath (Join-Path $base '下载来源_2026-12-21.json') -Encoding UTF8 -Raw | ConvertFrom-Json
$checks = Get-Content -LiteralPath (Join-Path $root 'integrity.json') -Encoding UTF8 -Raw | ConvertFrom-Json
if ($items.Count -ne 9 -or @($items.file | Sort-Object -Unique).Count -ne 9) { throw '下载清单不完整或有重名。' }
foreach ($item in $items) {
    $name = $item.name
    $match = @($checks | Where-Object { $_.file -eq $item.file })
    if ($item.file -notmatch '^[a-z0-9_]+\.apk$' -or $match.Count -ne 1 -or $match[0].sha256 -notmatch '^[0-9a-f]{64}$') { throw "$name 的包名或校验信息不正确。" }
    $sha = $match[0].sha256
    $file = Join-Path $root $item.file
    $exists = Test-Path -LiteralPath $file -PathType Leaf
    if ($exists) {
        if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $sha) { throw "$name 本地文件与清单不符，已保留原件，请先确认版本。" }
        if (!$Force) { [pscustomobject]@{name=$name; file=$file; status='verified'}; continue }
    }
    if (!$PSCmdlet.ShouldProcess($name, '下载并校验 APK')) { continue }
    $url = $item.url
    if (!$UseSavedUrls) {
        $api = curl.exe --noproxy '*' -sS --max-time 30 "http://bp-api.shinet-inc.com/bp/app/walle/oss/replaceUpdate/apkUrlsV2?taskId=$($item.taskId)" | ConvertFrom-Json
        if ($LASTEXITCODE -ne 0 -or $null -eq $api -or $api.code -ne 0) { throw "$name 下载地址获取失败。" }
        $urls = @($api.result | ForEach-Object { $_.url })
        $url = $urls | Where-Object { $_ -match '/ks' } | Select-Object -First 1
        if (!$url) { $url = $urls | Select-Object -First 1 }
    }
    if ($url -notmatch '^https?://') { throw "$name 下载地址无效。" }
    $tmp = "$file.part"
    # 同时只落一个临时包；已有 .part 时不覆盖其他进程的下载。
    [IO.File]::Open($tmp, [IO.FileMode]::CreateNew).Dispose()
    try {
        & curl.exe --noproxy '*' -L --fail --silent --show-error --retry 2 --retry-delay 2 --output $tmp --url $url
        if ($LASTEXITCODE -ne 0) { throw "$name 下载失败。" }
        if ((Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash -ne $sha) { throw "$name 下载内容与指定版本不符，未写入正式目录。" }
        if (!$exists) { [IO.File]::Move($tmp, $file) }
        [pscustomobject]@{name=$name; file=$file; status='downloaded-and-verified'}
    } finally {
        if (Test-Path -LiteralPath $tmp -PathType Leaf) { Remove-Item -LiteralPath $tmp -ErrorAction Stop }
    }
}
