@echo off
REM Chay tren MAY SERVER: cho phep may khac CUNG MANG LAN ket noi vao cong cua server FAMS.
REM   Nhap chuot phai -^> Run as administrator      mo cong 9999
REM   mo_tuong_lua.bat xoa                          go quy tac sau buoi demo (cung can quyen admin)
REM Chi mo cho may trong cung mang (LocalSubnet), khong mo ra Internet.
set "RULE=FAMS Server (socket TCP 9999)"
net session >nul 2>&1
if errorlevel 1 (
  echo Can quyen quan tri: nhap chuot phai vao tep nay, chon "Run as administrator".
  pause & exit /b 1
)
netsh advfirewall firewall delete rule name="%RULE%" >nul 2>&1
if /i "%~1"=="xoa" (
  echo Da go quy tac tuong lua cua FAMS.
  pause & exit /b 0
)
netsh advfirewall firewall add rule name="%RULE%" dir=in action=allow protocol=TCP localport=9999 remoteip=LocalSubnet profile=any
if errorlevel 1 ( echo Khong them duoc quy tac. & pause & exit /b 1 )
echo.
echo Da mo cong 9999 cho cac may cung mang LAN.
echo Sau buoi demo, go lai bang:  mo_tuong_lua.bat xoa
pause
