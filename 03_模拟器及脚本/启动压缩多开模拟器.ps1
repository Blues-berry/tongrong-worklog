$ErrorActionPreference = 'Stop'
$env:ANDROID_SDK_ROOT = 'C:\Users\Bluesky\AppData\Local\Android\Sdk'
$env:ANDROID_AVD_HOME = 'C:\Temp\gameavd-runtime'
$emu = Join-Path $env:ANDROID_SDK_ROOT 'emulator\emulator.exe'
$instances = @(
  @{ Avd = 'GameAVD1'; Port = 5554; Data = 'C:\Temp\compact-userdata\full-userdata1.qcow2'; Memory = 2048 },
  @{ Avd = 'GameAVD2'; Port = 5556; Data = 'C:\Temp\compact-userdata\full-userdata2.qcow2'; Memory = 1536 },
  @{ Avd = 'GameAVD3'; Port = 5558; Data = 'C:\Temp\compact-userdata\full-userdata3.qcow2'; Memory = 2048 }
)
foreach ($i in $instances) {
  Start-Process $emu -WorkingDirectory $env:ANDROID_AVD_HOME -ArgumentList @(
    '-avd', $i.Avd, '-port', $i.Port, '-data', $i.Data,
    '-memory', $i.Memory, '-no-boot-anim', '-gpu', 'swiftshader_indirect', '-no-snapshot'
  )
}
$adb = Join-Path $env:ANDROID_SDK_ROOT 'platform-tools\adb.exe'
& $adb start-server | Out-Null
Write-Host 'Compressed multi-instance emulators are starting.'
& $adb devices
