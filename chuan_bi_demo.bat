@echo off
REM Chuan bi buoi demo: tao lop DEMO.SOCKET co lich hoc ngay bay gio, va gan khuon mat cho sv01.
REM   Nhap dup                              chup khuon mat bang webcam
REM   chuan_bi_demo.bat --anh D:\mat.jpg    lay khuon mat tu tep anh
cd /d "%~dp0server"
if "%~1"=="" (
  venv\Scripts\python -W ignore tools\chuan_bi_demo.py --camera
) else (
  venv\Scripts\python -W ignore tools\chuan_bi_demo.py %*
)
pause
