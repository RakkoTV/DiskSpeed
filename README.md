# Test de Velocidad de Disco Pro v2.0

Programa profesional para medir velocidad de discos, estilo CrystalDiskMark.

## 🆕 Mejoras en v2.0

- ✅ **Motor win32file** - Usa APIs de Windows de bajo nivel
- ✅ **FILE_FLAG_WRITE_THROUGH** - Escritura directa al disco físico
- ✅ **FILE_FLAG_NO_BUFFERING** - Lectura sin caché del sistema
- ✅ **Múltiples pasadas** (1, 3, 5, 9) con promedio real
- ✅ **Descarta valores extremos** (min/max) como CrystalDiskMark
- ✅ **Flush de caché** entre pasadas para mayor precisión
- ✅ **Dos modos**: Secuencial (1MB) y Aleatorio 4K
- ✅ **Tamaños**: 100 MB, 500 MB, 1 GB, 2 GB, 4 GB, 8 GB

## Diferencias con CrystalDiskMark

| Característica | CrystalDiskMark | DiskSpeedTestPro v2.0 |
|----------------|-----------------|----------------------|
| API | Windows DeviceIoControl | Python win32file + flags |
| Tamaños | 1GB, 4GB, etc. | Mismos tamaños |
| Pasadas | 5 por defecto | Configurable 1-9 |
| Promedio | Descarta extremos | ✅ Sí, igual |
| Resultados | MB/s | ✅ MB/s estándar |
| Modos | Seq, Rnd4K | ✅ Seq, Rnd4K |

## Mejoras de Precisión

La versión 2.0 implementa:

1. **win32file.CreateFile** con flags especiales:
   - `GENERIC_WRITE` / `GENERIC_READ` - Acceso directo
   - `FILE_FLAG_WRITE_THROUGH` - Escritura física sin caché
   - `FILE_FLAG_NO_BUFFERING` - Lectura directa del disco

2. **Patrón de datos aleatorio** - `os.urandom()` para evitar compresión

3. **Alineación óptima** - Chunks de 1MB para secuencial, 4KB para aleatorio

4. **Promedio estadístico** - Descarta min/max como CrystalDiskMark

## Recomendaciones

Para resultados comparables con CrystalDiskMark:

1. **Usa 1 GB o más** de tamaño de prueba
2. **Usa 5 pasadas** para promedio preciso
3. **Usa modo Secuencial** para pruebas estándar
4. **Cierra todos los programas** antes de testear
5. **No muevas el mouse** durante la prueba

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

## Uso

1. Ejecuta `dist/DiskSpeedTestPro.exe`
2. Selecciona **tamaño de prueba** (1 GB recomendado)
3. Selecciona **número de pasadas** (5 recomendado)
4. Selecciona **método** (Secuencial o Aleatorio)
5. Clic en **INICIAR TEST COMPLETO**
6. Espera a que se analicen todos los discos

## Archivo Ejecutable

```
D:\Proyectos\Velocidad Disco\dist\DiskSpeedTestPro.exe
```

## Requerimientos

- Windows 10/11
- pywin32 (incluido en el ejecutable)
- Al menos 1.3x el espacio del tamaño de prueba

## Notas Importantes

Este programa usa **win32file con flags especiales** para acceder al disco de forma más directa. Los resultados deberían estar mucho más cerca de CrystalDiskMark que la versión anterior.

Aunque CrystalDiskMark usa DeviceIoControl directamente en C++, esta versión Python se aproxima mucho usando las APIs de Windows disponibles.
