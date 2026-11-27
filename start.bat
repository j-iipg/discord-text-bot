@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Text Bot

where python >nul 2>nul
if errorlevel 1 (
  echo Python не найден. Установи с python.org и отметь галочку Add to PATH
  pause
  exit /b
)

if not exist venv (
  echo Создаю окружение...
  python -m venv venv
)
call venv\Scripts\activate.bat
pip install -q -r requirements.txt

:loop
python bot.py
echo Бот остановился, перезапуск через 5 сек... Закрой окно, чтобы выйти.
timeout /t 5 >nul
goto loop
