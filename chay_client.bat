@echo off
REM Nhap dup de chay CLIENT FAMS tren Windows. Dia chi server nhap o man hinh dang nhap.
cd /d "%~dp0client\build\windows\x64\runner\Release" 2>nul
if not exist fams_client.exe (
  echo Chua co ban client. Build bang cac lenh sau trong thu muc client:
  echo   flutter pub get
  echo   powershell -ExecutionPolicy Bypass -File tool\chuan_bi_build_windows.ps1
  echo   flutter build windows --release --no-pub
  pause & exit /b 1
)
start "" fams_client.exe
