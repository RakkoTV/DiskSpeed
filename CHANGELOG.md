# Changelog - Test de Velocidad de Disco

## v2.0 - 18/04/2026

### Mejoras Principales

- **Motor win32file**: Ahora usa pywin32 para acceso directo al disco
- **FILE_FLAG_WRITE_THROUGH**: Escritura física sin caché del sistema
- **FILE_FLAG_NO_BUFFERING**: Lectura directa del disco, sin caché
- **Datos aleatorios**: Usa os.urandom() para evitar compresión

### Nuevas Características

- Modo Secuencial (1MB chunks) - para test estándar
- Modo Aleatorio 4K - para test de IOPS
- 9 pasadas como opción máxima
- UI mejorada con colores y mejor presentación
- Detección automática de tipo de disco (NVMe Gen5/4/3, SSD, HDD)

### Archivos

- `disk_speed_test_pro.py` - Nueva versión principal
- `DiskSpeedTestPro.exe` - Nuevo ejecutable
- `LANZAR_PRO.bat` - Launcher para v2.0

## v1.0 - Versión Original

### Características

- Detección automática de discos
- Múltiples pasadas (1, 3, 5, 10)
- Tamaños de prueba (100MB a 8GB)
- Promedio con descarte de extremos
- UI básica con tkinter

### Archivos

- `disk_speed_test.py` - Versión original
- `DiskSpeedTest.exe` - Ejecutable original
- `LANZAR.bat` - Launcher para v1.0

### Limitaciones

- Usaba file I/O estándar de Python
- Resultados diferían de CrystalDiskMark
- Sin acceso directo al hardware

## Comparación v1.0 vs v2.0

| Aspecto | v1.0 | v2.0 |
|---------|------|------|
| API | open() | win32file.CreateFile() |
| Flags | Ninguno | WRITE_THROUGH, NO_BUFFERING |
| Datos | Patrón fijo 'x' | os.urandom() aleatorio |
| Modos | Solo secuencial | Seq + Aleatorio 4K |
| Pasadas | 1, 3, 5, 10 | 1, 3, 5, 9 |
| Precisión | Baja | Alta (cercano a CDM) |

## Roadmap

### v2.1 (Planeado)
- [ ] Integración con fio para resultados exactos
- [ ] Export de resultados a CSV
- [ ] Gráficos de rendimiento histórico
- [ ] Test de IOPS completo

### v3.0 (Futuro)
- [ ] Interfaz con pestañas
- [ ] Comparación entre discos
- [ ] Test de latencia
- [ ] Reportes PDF
