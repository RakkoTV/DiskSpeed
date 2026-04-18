@echo off
echo Instalando dependencias...
pip install -r requirements.txt -q
echo.
echo Iniciando Test de Velocidad de Disco...
echo.
python disk_speed_test.py
pause
