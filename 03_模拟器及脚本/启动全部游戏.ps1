$ErrorActionPreference = 'Stop'
$adb = 'C:\Users\Bluesky\AppData\Local\Android\Sdk\platform-tools\adb.exe'
$targets = @(
  @{ Serial='emulator-5554'; Packages=@('com.hainanyyqj.fkzyz','com.hndk.jyxns','com.hnscsj.yydny') },
  @{ Serial='emulator-5556'; Packages=@('com.hnsy.hgyz','com.hnyf.jlzy','com.hainanykgs.zxdfd') },
  @{ Serial='emulator-5558'; Packages=@('com.hnly.hhl','com.hndk.mhsg','com.hnscsj.zyzy') }
)
foreach ($target in $targets) {
  foreach ($package in $target.Packages) {
    & $adb -s $target.Serial shell monkey -p $package -c android.intent.category.LAUNCHER 1 | Out-Null
  }
}
& $adb devices
