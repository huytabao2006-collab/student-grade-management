@echo off
chcp 65001 >nul
set PYTHONUTF8=1
set "GOC=%LOCALAPPDATA%\QLDiem"
if defined QLD_THU_MUC set "GOC=%QLD_THU_MUC%"
if not exist "%GOC%\cau_hinh.json" (
  echo Chua cai dat. Hay chay cai_dat.bat truoc.
  pause
  exit /b 1
)
"%GOC%\venv\Scripts\python.exe" "%~dp0kiem_thu\test_he_thong.py"
if not defined QLD_KHONG_CHO pause
