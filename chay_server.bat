@echo off
REM Nhap dup de chay SERVER FAMS (socket TCP). Can Docker Desktop de chay co so du lieu PostgreSQL.
REM Doi cong:  chay_server.bat --port 6000
cd /d "%~dp0"
if not exist server\venv\Scripts\python.exe (
  echo Chua cai server. Xem docs\nhom\CHUYEN_SANG_SOCKET.md, muc "Cai dat lan dau".
  pause & exit /b 1
)
docker info >nul 2>&1
if errorlevel 1 (
  echo Docker Desktop chua chay. Hay mo Docker Desktop, doi bieu tuong xanh roi chay lai.
  pause & exit /b 1
)
echo [1/3] Bat co so du lieu...
docker compose up -d --wait db
if errorlevel 1 ( pause & exit /b 1 )
cd server
echo [2/3] Cap nhat cau truc bang...
venv\Scripts\python -m alembic upgrade head
if errorlevel 1 ( pause & exit /b 1 )
echo [3/3] Mo cua so server...
venv\Scripts\python -W ignore socket_main.py %*
if errorlevel 1 pause
