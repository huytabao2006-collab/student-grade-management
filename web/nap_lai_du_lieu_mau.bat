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
echo Du lieu hien tai se duoc sao luu roi thay bang du lieu mau ban dau.
if not defined QLD_KHONG_CHO pause
"%GOC%\venv\Scripts\python.exe" "%~dp0cong_cu.py" nap-lai
if not defined QLD_KHONG_CHO pause
