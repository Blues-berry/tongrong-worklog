# 优先复用已通过校验的 APK。显式传 -Force 才从原地址重新下载核验。
[CmdletBinding(SupportsShouldProcess)]
param([switch]$Force)
& (Join-Path $PSScriptRoot '下载九个游戏.ps1') -UseSavedUrls -Force:$Force -WhatIf:$WhatIfPreference
