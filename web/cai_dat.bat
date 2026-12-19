@echo off
chcp 65001 >nul
set PYTHONUTF8=1
set "GOC=%LOCALAPPDATA%\QLDiem"
if defined QLD_THU_MUC set "GOC=%QLD_THU_MUC%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0cai_dat.ps1"
if not defined QLD_KHONG_CHO pause
