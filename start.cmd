@echo off
chcp 65001 >nul
where node >nul 2>nul
if errorlevel 1 (
  echo Не найден Node.js. Установите Node.js 22.13 или новее: https://nodejs.org/
  pause
  exit /b 1
)
node server\server.mjs
pause
