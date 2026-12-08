# Tao lien ket plugin cho ban build Windows khi may CHUA bat Developer Mode.
# Flutter can symlink (doi quyen dac biet); junction cua Windows lam dung viec do ma khong can quyen.
#   powershell -ExecutionPolicy Bypass -File tool\chuan_bi_build_windows.ps1
#   flutter build windows --release --no-pub
Set-Location (Split-Path $PSScriptRoot)
$plugins = (Get-Content .flutter-plugins-dependencies -Raw | ConvertFrom-Json).plugins.windows
$dir = "windows\flutter\ephemeral\.plugin_symlinks"
New-Item -ItemType Directory -Force $dir | Out-Null
foreach ($p in $plugins) {
    $link = Join-Path $dir $p.name
    if (-not (Test-Path $link)) { New-Item -ItemType Junction -Path $link -Target $p.path.TrimEnd('\') | Out-Null }
}
Write-Host "Da lien ket $($plugins.Count) plugin"
