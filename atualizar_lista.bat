@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo Atualizando lista de filmes do IMDb...
".venv\Scripts\python.exe" atualizar_imdb.py
echo.
pause
