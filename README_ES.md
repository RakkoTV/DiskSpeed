# DiskSpeedTest

Español | [English](README.md)

Programa profesional para medir velocidad de discos, estilo CrystalDiskMark.

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-blue.svg)

## 🆕 Características v3.0

### Características Principales
- ✅ **Motor win32file** - Usa APIs de Windows de bajo nivel
- ✅ **FILE_FLAG_WRITE_THROUGH** - Escritura directa al disco físico
- ✅ **FILE_FLAG_NO_BUFFERING** - Lectura sin caché del sistema
- ✅ **Múltiples pasadas** (1, 3, 5, 9) con promedio real
- ✅ **Descarta valores extremos** (min/max) como CrystalDiskMark
- ✅ **Flush de caché** entre pasadas para mayor precisión
- ✅ **Dos modos**: Secuencial (1MB) y Aleatorio 4K
- ✅ **Tamaños**: 100 MB, 500 MB, 1 GB, 2 GB, 4 GB, 8 GB

### Nuevas en v3.0
- 📥 **Exportar a CSV** - Exporta resultados de test a archivo CSV
- ℹ️ **Información del Disco** - Ver modelo, firmware, serial, interfaz
- 📊 **Gráficos Visuales** - Gráficos de barras comparando velocidades
- 🗂️ **Interfaz con Pestañas** - Pestañas separadas para Test, Info y Gráficos
- 🔄 **Auto-actualización** - Actualiza info del disco con un clic

## Comparación con CrystalDiskMark

| Característica | CrystalDiskMark | DiskSpeedTest |
|----------------|-----------------|---------------|
| API | Windows DeviceIoControl | Python win32file + flags |
| Tamaños | 1GB, 4GB, etc. | Mismos tamaños |
| Pasadas | 5 por defecto | Configurable 1-9 |
| Promedio | Descarta extremos | ✅ Sí, igual |
| Resultados | MB/s | ✅ MB/s estándar |
| Modos | Seq, Rnd4K | ✅ Seq, Rnd4K |

## Instalación

### Desde código fuente:

```bash
git clone https://github.com/RakkoTV/DiskSpeed.git
cd DiskSpeed
pip install -r requirements.txt
python disk_speed_test_pro.py
```

### Requerimientos:

- Windows 10/11
- Python 3.8+
- pywin32 (incluido en requirements.txt)

## Uso

### Opción 1: Ejecutable (Recomendado)

```
dist\DiskSpeedTest.exe
```

### Opción 2: Python

```bash
python disk_speed_test_pro.py
```

### Configuración Recomendada:

Para resultados comparables con CrystalDiskMark:

- **Tamaño**: 1 GB
- **Pasadas**: 5
- **Método**: Secuencial
- **Preparación**: Cierra todos los programas antes de testear

## Clasificación de Discos

| Tipo | Velocidad Promedio |
|------|-------------------|
| NVMe Gen5 | > 5000 MB/s |
| NVMe Gen4 | > 2000 MB/s |
| NVMe Gen3 / SSD RAID | > 1000 MB/s |
| SSD SATA Rápido | > 300 MB/s |
| SSD SATA Estándar | > 150 MB/s |
| HDD 7200 RPM | > 80 MB/s |
| HDD 5400 RPM | < 80 MB/s |

## Compilar Ejecutable

```bash
pip install -r requirements.txt
pyinstaller --onefile --windowed --name "DiskSpeedTest" disk_speed_test_pro.py
```

O usa el script:
```bash
compilar_exe.bat
```

## Licencia

Este proyecto está bajo la Licencia MIT - ver [LICENSE](LICENSE) para detalles.

## Autor

**RakkoTV** - [GitHub](https://github.com/RakkoTV)

## Agradecimientos

- Inspirado en [CrystalDiskMark](https://crystalmark.info/en/software/crystaldiskmark/)
- Usa [pywin32](https://github.com/mhammond/pywin32) para APIs de Windows
- Usa [psutil](https://github.com/giampaolo/psutil) para información del sistema
