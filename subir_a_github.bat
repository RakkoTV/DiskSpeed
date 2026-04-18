@echo off
echo ========================================
echo  Subir a GitHub - Disk Speed Test Pro
echo ========================================
echo.
echo Usuario: RakkoTV
echo Repositorio: velocidad-disco
echo.

REM Verificar si gh CLI está instalado
where gh >nul 2>&1
if %errorlevel% equ 0 (
    echo [1/3] Creando repositorio en GitHub con gh CLI...
    gh repo create velocidad-disco --public --source=. --remote=origin --push
    if errorlevel 1 (
        echo Error creando repositorio con gh CLI
        goto MANUAL
    )
    echo.
    echo ¡Repositorio creado y subido exitosamente!
    echo.
    echo URL: https://github.com/RakkoTV/velocidad-disco
    goto END
)

:MANUAL
echo.
echo ========================================
echo  INSTRUCCIONES MANUALES
echo ========================================
echo.
echo [1/3] Crear repositorio en GitHub:
echo    1. Ve a: https://github.com/new
echo    2. Nombre: velocidad-disco
echo    3. Descripcion: Test de Velocidad de Disco Pro - Herramienta profesional para medir velocidad de discos estilo CrystalDiskMark
echo    4. Selecciona PUBLIC
echo    5. NO marques "Add a README file" (ya tienes uno)
echo    6. Click en "Create repository"
echo.
echo [2/3] Ejecuta estos comandos:
echo    cd "D:\Proyectos\Velocidad Disco"
echo    git remote add origin https://github.com/RakkoTV/velocidad-disco.git
echo    git push -u origin main
echo.

:END
pause
