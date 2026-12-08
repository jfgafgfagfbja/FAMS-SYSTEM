@echo off
REM Dong goi client thanh FAMS_Client.zip de chep sang may khac (USB, Zalo, Drive...).
REM May nhan chi can giai nen va chay fams_client.exe, khong phai cai gi them.
cd /d "%~dp0"
set "SRC=client\build\windows\x64\runner\Release"
if not exist "%SRC%\fams_client.exe" (
  echo Chua co ban client. Xem docs\nhom\KICH_BAN_DEMO_LAN.md, muc "Build lai client".
  pause & exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $t=Join-Path $env:TEMP ('fams_'+[guid]::NewGuid()); $d=Join-Path $t 'FAMS_Client'; New-Item -ItemType Directory $d | Out-Null; Copy-Item '%SRC%\*' $d -Recurse; Compress-Archive -Path $d -DestinationPath 'FAMS_Client.zip' -Force; Remove-Item $t -Recurse -Force; 'Da tao FAMS_Client.zip ({0:N1} MB)' -f ((Get-Item 'FAMS_Client.zip').Length/1MB)"
if errorlevel 1 echo Dong goi LOI.
pause
