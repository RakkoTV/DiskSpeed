@echo off
echo ========================================
echo  Creando ejecutable de Test de Disco v2.0
echo ========================================
echo.

REM Instalar dependencias
echo [1/3] Instalando dependencias...
pip install -r requirements.txt -q 2>nul
if errorlevel 1 (
    echo Advertencia: Algunas dependencias fallaron, continuando...
)

echo [2/3] Compilando ejecutable...
echo.

REM Crear ejecutable con PyInstaller - versión PRO
pyinstaller --onefile --windowed --name "DiskSpeedTestPro" --clean --add-data "disk_speed_test_pro.py;." disk_speed_test_pro.py

if errorlevel 1 (
    echo Error en la compilacion
    pause
    exit /b 1
)

echo [3/3] Ejecutable creado exitosamente!
echo.
echo ========================================
echo  Ubicacion: dist\DiskSpeedTestPro.exe
echo ========================================
echo.
echo Caracteristicas:
echo  - Motor win32file para acceso directo al disco
echo  - Compatibilidad mejorada con CrystalDiskMark
echo  - Soporte para pruebas Secuenciales y Aleatorias
echo  - Descarte de valores extremos (min/max)
echo  - Tamaños de prueba: 100MB a 8GB
echo  - 1, 3, 5 o 9 pasadas
echo.
pause
