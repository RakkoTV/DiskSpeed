#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test de Velocidad de Disco Pro - Versión Mejorada con win32file
 Usa APIs de Windows de bajo nivel para resultados más precisos como CrystalDiskMark
"""

import tkinter as tk
from tkinter import ttk, messagebox
import psutil
import os
import time
import threading
import tempfile
import struct
import sys

# Importar win32file para acceso directo al disco
try:
    import win32file
    import win32con
    import winerror
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    print("ADVERTENCIA: win32file no disponible. Usando método estándar.")

# Importar ctypes para verificar administrador
try:
    import ctypes
    from ctypes import wintypes
    HAS_CTYPES = True
except ImportError:
    HAS_CTYPES = False

# Constants
FILE_FLAG_NO_BUFFERING = 0x20000000
FILE_FLAG_WRITE_THROUGH = 0x80000000
OPEN_EXISTING = 3
CREATE_ALWAYS = 2
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 1
FILE_SHARE_WRITE = 2


class DiskSpeedTestPro:
    """Versión profesional del test de velocidad de disco"""

    def __init__(self, root):
        self.root = root
        self.root.title("Test de Velocidad de Disco Pro v2.0 - CrystalDiskMark Style")
        self.root.geometry("900x750")
        self.root.resizable(False, False)

        # Variables
        self.test_running = False
        self.results = []
        self.file_size_mb = tk.IntVar(value=1000)  # 1 GB por defecto
        self.test_count = tk.IntVar(value=5)  # 5 pasadas como CrystalDiskMark
        self.test_method = tk.StringVar(value="seq")  # seq o rnd

        self.setup_ui()
        self.refresh_disks()

    def setup_ui(self):
        # Header con gradiente de color
        header_frame = tk.Frame(self.root, bg="#1a237e", height=80)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="⚡ TEST DE VELOCIDAD DE DISCO PRO ⚡",
            font=("Segoe UI", 18, "bold"),
            bg="#1a237e", fg="white"
        ).pack(pady=(15, 5))

        tk.Label(
            header_frame,
            text="Motor de prueba optimizado estilo CrystalDiskMark",
            font=("Segoe UI", 9),
            bg="#1a237e", fg="#b3e5fc"
        ).pack()

        # Panel de configuración
        config_frame = tk.Frame(self.root, bg="#e8eaf6", relief="ridge", bd=2)
        config_frame.pack(pady=10, padx=20, fill="x")

        # Tamaño de prueba
        size_frame = tk.Frame(config_frame, bg="#e8eaf6")
        size_frame.pack(pady=10, padx=15, fill="x")

        tk.Label(
            size_frame, text="Tamaño de archivo:",
            font=("Segoe UI", 10, "bold"), bg="#e8eaf6"
        ).pack(side="left", padx=(0, 15))

        sizes = [
            ("100 MB", 100, "#ffcdd2"),
            ("500 MB", 500, "#ffe0b2"),
            ("1 GB", 1024, "#fff9c4"),
            ("2 GB", 2048, "#c8e6c9"),
            ("4 GB", 4096, "#b2dfdb"),
            ("8 GB", 8192, "#bbdefb")
        ]

        for text, value, color in sizes:
            rb = tk.Radiobutton(
                size_frame, text=text, variable=self.file_size_mb, value=value,
                font=("Segoe UI", 9), bg="#e8eaf6", selectcolor=color,
                activebackground="#c5cae9"
            )
            rb.pack(side="left", padx=3)

        # Número de pasadas
        passes_frame = tk.Frame(config_frame, bg="#e8eaf6")
        passes_frame.pack(pady=8, padx=15, fill="x")

        tk.Label(
            passes_frame, text="Número de pasadas:",
            font=("Segoe UI", 10, "bold"), bg="#e8eaf6"
        ).pack(side="left", padx=(0, 15))

        for passes in [1, 3, 5, 9]:
            rb = tk.Radiobutton(
                passes_frame, text=str(passes), variable=self.test_count,
                value=passes, font=("Segoe UI", 9, "bold"), bg="#e8eaf6",
                width=4, selectcolor="#81c784"
            )
            rb.pack(side="left", padx=2)

        tk.Label(
            passes_frame,
            text="(5 pasadas = estándar CrystalDiskMark)",
            font=("Segoe UI", 8, "italic"), fg="#555", bg="#e8eaf6"
        ).pack(side="left", padx=15)

        # Tipo de prueba
        type_frame = tk.Frame(config_frame, bg="#e8eaf6")
        type_frame.pack(pady=5, padx=15, fill="x")

        tk.Label(
            type_frame, text="Método de prueba:",
            font=("Segoe UI", 10, "bold"), bg="#e8eaf6"
        ).pack(side="left", padx=(0, 15))

        tk.Radiobutton(
            type_frame, text="Secuencial (1MB)", variable=self.test_method,
            value="seq", font=("Segoe UI", 9), bg="#e8eaf6", selectcolor="#64b5f6"
        ).pack(side="left", padx=5)

        tk.Radiobutton(
            type_frame, text="Aleatorio 4K", variable=self.test_method,
            value="rnd", font=("Segoe UI", 9), bg="#e8eaf6", selectcolor="#64b5f6"
        ).pack(side="left", padx=5)

        # Discos detectados
        self.disks_frame = tk.Frame(self.root, bg="#f5f5f5", relief="solid", bd=1)
        self.disks_frame.pack(pady=5, padx=20, fill="x")

        tk.Label(
            self.disks_frame, text="💾 Discos Detectados:",
            font=("Segoe UI", 9, "bold"), bg="#f5f5f5"
        ).pack(side="left", padx=10, pady=5)

        self.disks_label = tk.Label(
            self.disks_frame, text="Escaneando...",
            font=("Segoe UI", 9), fg="#555", bg="#f5f5f5"
        )
        self.disks_label.pack(side="left", padx=5)

        tk.Button(
            self.disks_frame, text="🔄 Actualizar",
            command=self.refresh_disks, font=("Segoe UI", 8),
            bg="#e0e0e0", cursor="hand2"
        ).pack(side="right", padx=10)

        # Botón de inicio grande
        self.start_btn = tk.Button(
            self.root,
            text="🚀 INICIAR TEST COMPLETO 🚀",
            command=self.start_test,
            font=("Segoe UI", 14, "bold"),
            bg="#2e7d32", fg="white",
            width=30, height=2,
            cursor="hand2",
            relief="raised", bd=3
        )
        self.start_btn.pack(pady=12)

        # Barra de progreso
        progress_frame = tk.Frame(self.root)
        progress_frame.pack(pady=10, padx=30, fill="x")

        self.status_label = tk.Label(
            progress_frame, text="Listo para iniciar prueba",
            font=("Segoe UI", 11, "bold"), fg="#1565c0"
        )
        self.status_label.pack()

        self.progress = ttk.Progressbar(
            progress_frame, orient="horizontal",
            length=750, mode="determinate",
            style="Custom.Horizontal.TProgressbar"
        )
        self.progress.pack(pady=8)

        self.progress_detail = tk.Label(
            progress_frame, text="",
            font=("Consolas", 9), fg="#666"
        )
        self.progress_detail.pack()

        # Estilo personalizado para progressbar
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            "Custom.Horizontal.TProgressbar",
            troughcolor='#e0e0e0',
            background='#4caf50',
            borderwidth=0,
            lightcolor='#4caf50',
            darkcolor='#4caf50'
        )

        # Tabla de resultados
        results_frame = tk.Frame(self.root)
        results_frame.pack(pady=10, padx=20, fill="both", expand=True)

        tk.Label(
            results_frame,
            text="📊 RESULTADOS DEL TEST (Promedio de N pasadas)",
            font=("Segoe UI", 12, "bold"), fg="#1565c0"
        ).pack(pady=(0, 10))

        # Crear tabla con Treeview
        table_container = tk.Frame(results_frame)
        table_container.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(table_container, orient="vertical")
        hsb = ttk.Scrollbar(table_container, orient="horizontal")

        columns = ("disco", "escritura", "lectura", "tipo")
        self.tree = ttk.Treeview(
            table_container, columns=columns, show="headings",
            yscrollcommand=vsb.set, xscrollcommand=hsb.set, height=9
        )

        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        # Encabezados
        self.tree.heading("disco", text="Disco / Unidad")
        self.tree.heading("escritura", text="Escritura ▼")
        self.tree.heading("lectura", text="Lectura ▲")
        self.tree.heading("tipo", text="Tipo Detectado")

        # Ancho de columnas
        self.tree.column("disco", width=150, anchor="center")
        self.tree.column("escritura", width=200, anchor="center")
        self.tree.column("lectura", width=200, anchor="center")
        self.tree.column("tipo", width=220, anchor="center")

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        # Estilos de filas por tipo de disco
        self.tree.tag_configure("nvme_gen5",
            background="#a5d6a7", foreground="#1b5e20")
        self.tree.tag_configure("nvme_gen4",
            background="#c8e6c9", foreground="#2e7d32")
        self.tree.tag_configure("ssd_fast",
            background="#e8f5e9", foreground="#388e3c")
        self.tree.tag_configure("ssd",
            background="#f1f8e9", foreground="#558b2f")
        self.tree.tag_configure("hdd",
            background="#fff9c4", foreground="#f57f17")
        self.tree.tag_configure("slow",
            background="#ffcdd2", foreground="#c62828")
        self.tree.tag_configure("error",
            background="#ffccbc", foreground="#bf360c")

        # Footer con información
        footer_frame = tk.Frame(self.root, bg="#f5f5f5")
        footer_frame.pack(fill="x", side="bottom")

        info_text = (
            "💡 Consejo: Para resultados comparables con CrystalDiskMark, "
            "usa 1GB y 5 pasadas. Cierra todos los programas antes de testear."
        )
        tk.Label(
            footer_frame, text=info_text,
            font=("Segoe UI", 8), fg="#666", bg="#f5f5f5", pady=5
        ).pack()

    def refresh_disks(self):
        """Detecta y muestra los discos disponibles"""
        disks = self.detect_disks()
        if disks:
            disk_list = " | ".join([f"{d['label']} ({self.format_size(d['free_bytes'])} libre)"
                                   for d in disks])
            self.disks_label.config(text=disk_list)
        else:
            self.disks_label.config(text="❌ No se detectaron discos")

    def format_size(self, bytes_val):
        """Formatea bytes a formato legible"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_val < 1024:
                return f"{bytes_val:.1f} {unit}"
            bytes_val /= 1024
        return f"{bytes_val:.1f} PB"

    def get_temp_path_for_disk(self, disk_path):
        """
        Obtiene una ruta temporal válida para el disco.
        Para el disco del sistema (usualmente C:), usa el directorio temporal del usuario.
        """
        try:
            # Convertir a ruta absoluta
            disk_path = os.path.abspath(disk_path)

            # Obtener la letra de la unidad
            drive_letter = os.path.splitdrive(disk_path)[0].upper()

            # Para el disco del sistema, usar el directorio temporal del usuario
            # que está en el mismo disco pero tiene permisos de escritura
            if drive_letter == os.path.splitdrive(os.environ.get('SYSTEMDRIVE', 'C:'))[0]:
                # Es el disco del sistema, usar TEMP del usuario
                temp_dir = tempfile.gettempdir()
                if os.path.splitdrive(temp_dir)[0].upper() == drive_letter:
                    return temp_dir

            # Para otros discos, intentar crear un directorio temporal
            temp_dirs = [
                os.path.join(disk_path, 'Temp'),
                os.path.join(disk_path, '$Recycle.Bin'),
                os.path.join(disk_path, 'System Volume Information'),
            ]

            # Buscar un directorio existente con permisos
            for temp_dir in temp_dirs:
                if os.path.exists(temp_dir):
                    try:
                        test_file = os.path.join(temp_dir, '._test_write_')
                        with open(test_file, 'wb') as f:
                            f.write(b'test')
                        os.remove(test_file)
                        return temp_dir
                    except:
                        continue

            # Si todo falla, intentar crear un directorio .temp en la raíz
            temp_dir = os.path.join(disk_path, '.temp_speed_test')
            try:
                os.makedirs(temp_dir, exist_ok=True)
                return temp_dir
            except:
                pass

            # Último recurso: retornar la ruta original
            return disk_path

        except Exception as e:
            print(f"Error obteniendo ruta temporal: {e}")
            return disk_path

    def detect_disks(self):
        """Detecta todos los discos disponibles"""
        disks = []
        try:
            partitions = psutil.disk_partitions(all=False)
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    if usage.total >= 1024 * 1024 * 1024:  # Al menos 1 GB
                        # Obtener una ruta temporal válida para este disco
                        temp_path = self.get_temp_path_for_disk(partition.mountpoint)

                        disks.append({
                            'path': temp_path,
                            'label': partition.mountpoint,
                            'free_bytes': usage.free,
                            'total_bytes': usage.total
                        })
                except (PermissionError, OSError):
                    continue
        except Exception as e:
            print(f"Error detectando discos: {e}")

        disks.sort(key=lambda x: x['label'])
        return disks

    def format_speed(self, bytes_per_second):
        """Formatea velocidad - usa MB/s como CrystalDiskMark (10^6)"""
        mb_per_second = bytes_per_second / 1_000_000
        return f"{mb_per_second:.2f} MB/s"

    def get_disk_type(self, write_mb, read_mb):
        """Clasifica el tipo de disco basado en velocidades"""
        avg = (write_mb + read_mb) / 2

        if avg > 5000:
            return "NVMe Gen5", "nvme_gen5"
        elif avg > 3000:
            return "NVMe Gen5", "nvme_gen5"
        elif avg > 2000:
            return "NVMe Gen4 Rápido", "nvme_gen4"
        elif avg > 1500:
            return "NVMe Gen4", "nvme_gen4"
        elif avg > 1000:
            return "NVMe Gen3 Rápido / SSD RAID", "ssd_fast"
        elif avg > 500:
            return "NVMe Gen3 / SSD SATA Rápido", "ssd_fast"
        elif avg > 300:
            return "SSD SATA Rápido", "ssd_fast"
        elif avg > 150:
            return "SSD SATA Estándar", "ssd"
        elif avg > 80:
            return "HDD 7200 RPM", "hdd"
        else:
            return "HDD 5400 RPM / Lento", "slow"

    def flush_os_cache(self, path):
        """Intenta limpiar el caché del sistema operativo"""
        try:
            # Crear archivo temporal para forzar flush
            temp_file = os.path.join(path, "._cache_flush_")
            with open(temp_file, 'wb') as f:
                f.write(b'x' * 1024 * 1024)
                f.flush()
                os.fsync(f.fileno())
            os.remove(temp_file)
            time.sleep(0.15)
        except Exception:
            pass

    def test_with_win32api(self, path, file_size_bytes, chunk_size, num_passes):
        """
        Test usando win32file con flags de bajo nivel
        Similar a como lo hace CrystalDiskMark
        """
        write_speeds = []
        read_speeds = []

        for pass_num in range(num_passes):
            # Limpiar caché entre pasadas
            self.flush_os_cache(path)

            # Usar tempfile para crear archivos únicos y seguros
            temp_fd, temp_name = tempfile.mkstemp(
                suffix=f'.speed_test_{pass_num}_{int(time.time())}',
                dir=path,
                prefix='.disktest_'
            )
            os.close(temp_fd)  # Cerrar el file descriptor, lo reabriremos después

            try:
                # === TEST DE ESCRITURA ===
                self.update_progress_status(
                    f"Pasada {pass_num + 1}/{num_passes} - Escribiendo en {path}..."
                )

                # Crear archivo con flags especiales
                if HAS_WIN32:
                    try:
                        handle = win32file.CreateFile(
                            temp_name,
                            GENERIC_WRITE,
                            FILE_SHARE_READ | FILE_SHARE_WRITE,
                            None,
                            CREATE_ALWAYS,
                            FILE_FLAG_WRITE_THROUGH,  # Escritura directa
                            None
                        )
                    except Exception as e:
                        # Fallback a método estándar si falla win32file
                        if "Acceso denegado" in str(e) or "Access Denied" in str(e):
                            raise  # Re-raise para usar método estándar
                        raise
                else:
                    handle = open(temp_name, 'wb')

                # Datos para escribir (patrón aleatorio para evitar compresión)
                data = os.urandom(min(chunk_size, 1024 * 1024))

                start_time = time.time()
                written = 0

                while written < file_size_bytes:
                    to_write = min(len(data), file_size_bytes - written)
                    if HAS_WIN32:
                        win32file.WriteFile(handle, data[:to_write])
                    else:
                        handle.write(data[:to_write])
                    written += to_write

                    # Actualizar progreso
                    progress = ((pass_num * 2) + (written / file_size_bytes)) / (num_passes * 2) * 100
                    self.root.after(0, lambda p=progress: self.progress.configure(value=p))

                    speed = written / ((time.time() - start_time) + 0.001)
                    self.root.after(0, lambda s=speed: self.progress_detail.config(
                        text=f"Escritura: {self.format_speed(s)}"
                    ))

                # Cerrar handle
                if HAS_WIN32 and isinstance(handle, int):
                    win32file.CloseHandle(handle)
                else:
                    handle.close()

                elapsed_write = time.time() - start_time
                write_speeds.append(file_size_bytes / elapsed_write)

                # Pausa entre pruebas
                time.sleep(0.2)

                # === TEST DE LECTURA ===
                self.update_progress_status(
                    f"Pasada {pass_num + 1}/{num_passes} - Leyendo de {path}..."
                )

                if HAS_WIN32:
                    handle = win32file.CreateFile(
                        temp_name,
                        GENERIC_READ,
                        FILE_SHARE_READ | FILE_SHARE_WRITE,
                        None,
                        OPEN_EXISTING,
                        FILE_FLAG_NO_BUFFERING,  # Lectura sin caché
                        None
                    )
                else:
                    handle = open(temp_name, 'rb')

                start_time = time.time()
                read_total = 0

                while read_total < file_size_bytes:
                    if HAS_WIN32:
                        _, data = win32file.ReadFile(handle, min(chunk_size, 1024 * 1024))
                    else:
                        data = handle.read(min(chunk_size, 1024 * 1024))

                    if not data:
                        break
                    read_total += len(data)

                    # Actualizar progreso
                    progress = ((pass_num * 2) + 1 + (read_total / file_size_bytes)) / (num_passes * 2) * 100
                    self.root.after(0, lambda p=progress: self.progress.configure(value=p))

                    speed = read_total / ((time.time() - start_time) + 0.001)
                    self.root.after(0, lambda s=speed: self.progress_detail.config(
                        text=f"Lectura: {self.format_speed(s)}"
                    ))

                if HAS_WIN32 and isinstance(handle, int):
                    win32file.CloseHandle(handle)
                else:
                    handle.close()

                elapsed_read = time.time() - start_time
                read_speeds.append(file_size_bytes / elapsed_read)

            except Exception as e:
                print(f"Error en test: {e}")
                return 0, 0

            finally:
                # Eliminar archivo temporal
                try:
                    if os.path.exists(temp_name):
                        os.remove(temp_name)
                except Exception:
                    pass

        # Calcular promedios descartando extremos (como CrystalDiskMark)
        if write_speeds:
            if len(write_speeds) >= 3:
                write_speeds = sorted(write_speeds)[1:-1]
            avg_write = sum(write_speeds) / len(write_speeds)
        else:
            avg_write = 0

        if read_speeds:
            if len(read_speeds) >= 3:
                read_speeds = sorted(read_speeds)[1:-1]
            avg_read = sum(read_speeds) / len(read_speeds)
        else:
            avg_read = 0

        return avg_write, avg_read

    def test_with_standard_io(self, path, file_size_bytes, chunk_size, num_passes):
        """Método estándar de I/O como fallback"""
        write_speeds = []
        read_speeds = []

        for pass_num in range(num_passes):
            self.flush_os_cache(path)

            # Usar tempfile para crear archivo único y seguro
            temp_fd, temp_file = tempfile.mkstemp(
                suffix=f'.std_test_{pass_num}_{int(time.time())}',
                dir=path,
                prefix='.disktest_'
            )
            os.close(temp_fd)  # Cerrar el file descriptor, lo reabriremos después

            try:
                # Escritura
                self.update_progress_status(
                    f"Pasada {pass_num + 1}/{num_passes} - Escribiendo..."
                )

                start_time = time.time()
                written = 0

                with open(temp_file, 'wb', buffering=8*1024*1024) as f:
                    data = os.urandom(min(chunk_size, 1024*1024))
                    while written < file_size_bytes:
                        to_write = min(len(data), file_size_bytes - written)
                        f.write(data[:to_write])
                        written += to_write

                        progress = ((pass_num * 2) + (written / file_size_bytes)) / (num_passes * 2) * 100
                        self.root.after(0, lambda p=progress: self.progress.configure(value=p))

                f.flush()
                os.fsync(f.fileno())

                elapsed_write = time.time() - start_time
                write_speeds.append(file_size_bytes / elapsed_write)

                time.sleep(0.2)

                # Lectura
                self.update_progress_status(
                    f"Pasada {pass_num + 1}/{num_passes} - Leyendo..."
                )

                start_time = time.time()
                read_total = 0

                with open(temp_file, 'rb', buffering=8*1024*1024) as f:
                    while read_total < file_size_bytes:
                        data = f.read(min(chunk_size, 1024*1024))
                        if not data:
                            break
                        read_total += len(data)

                        progress = ((pass_num * 2) + 1 + (read_total / file_size_bytes)) / (num_passes * 2) * 100
                        self.root.after(0, lambda p=progress: self.progress.configure(value=p))

                elapsed_read = time.time() - start_time
                read_speeds.append(file_size_bytes / elapsed_read)

            except Exception as e:
                print(f"Error: {e}")
                return 0, 0

            finally:
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                except Exception:
                    pass

        # Promedios
        if write_speeds:
            if len(write_speeds) >= 3:
                write_speeds = sorted(write_speeds)[1:-1]
            avg_write = sum(write_speeds) / len(write_speeds)
        else:
            avg_write = 0

        if read_speeds:
            if len(read_speeds) >= 3:
                read_speeds = sorted(read_speeds)[1:-1]
            avg_read = sum(read_speeds) / len(read_speeds)
        else:
            avg_read = 0

        return avg_write, avg_read

    def update_progress_status(self, message):
        """Actualiza el estado del progreso"""
        self.root.after(0, lambda: self.status_label.config(text=message))

    def run_tests(self):
        """Ejecuta los tests en todos los discos"""
        file_size_mb = self.file_size_mb.get()
        num_passes = self.test_count.get()
        test_method = self.test_method.get()

        file_size_bytes = file_size_mb * 1024 * 1024

        # Determinar chunk size según método
        if test_method == "seq":
            chunk_size = 1024 * 1024  # 1 MB para secuencial
        else:
            chunk_size = 4 * 1024  # 4 KB para aleatorio

        disks = self.detect_disks()
        total_disks = len(disks)

        for idx, disk in enumerate(disks):
            required_bytes = file_size_bytes * 1.3

            if disk['free_bytes'] < required_bytes:
                result = {
                    'disk': disk['label'],
                    'write': "N/A", 'read': "N/A",
                    'type': "Espacio insuficiente", 'tag': "error"
                }
                self.root.after(0, lambda r=result: self.add_result(r))
                continue

            # Ejecutar test con fallback automático
            write_speed = read_speed = 0
            use_win32 = HAS_WIN32

            if use_win32:
                try:
                    write_speed, read_speed = self.test_with_win32api(
                        disk['path'], file_size_bytes, chunk_size, num_passes
                    )
                except Exception as e:
                    # Fallback a método estándar si falla win32file
                    print(f"win32file falló: {e}, usando método estándar")
                    use_win32 = False

            if not use_win32 or write_speed == 0:
                write_speed, read_speed = self.test_with_standard_io(
                    disk['path'], file_size_bytes, chunk_size, num_passes
                )

            # Calcular tipo de disco
            write_mb = write_speed / 1_000_000
            read_mb = read_speed / 1_000_000
            disk_type, tag = self.get_disk_type(write_mb, read_mb)

            result = {
                'disk': disk['label'],
                'write': self.format_speed(write_speed),
                'read': self.format_speed(read_speed),
                'type': disk_type,
                'tag': tag
            }

            self.root.after(0, lambda r=result: self.add_result(r))

        self.root.after(0, self.test_completed)

    def add_result(self, result):
        """Agrega un resultado a la tabla"""
        self.tree.insert("", "end", values=(
            result['disk'], result['write'], result['read'], result['type']
        ), tags=(result['tag'],))

    def test_completed(self):
        """Maneja la completion del test"""
        self.test_running = False
        self.status_label.config(text="✅ TEST COMPLETADO")
        self.progress_detail.config(text="")
        self.start_btn.config(state="normal", bg="#2e7d32", text="🔄 NUEVO TEST")

    def start_test(self):
        """Inicia el test"""
        if self.test_running:
            return

        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.test_running = True
        self.start_btn.config(state="disabled", bg="#757575", text="⏳ TESTEANDO...")
        self.progress['value'] = 0

        # Ejecutar en thread separado
        thread = threading.Thread(target=self.run_tests, daemon=True)
        thread.start()


def main():
    root = tk.Tk()

    # Centrar ventana
    app = DiskSpeedTestPro(root)
    root.update_idletasks()

    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() - width) // 2
    y = (root.winfo_screenheight() - height) // 2
    root.geometry(f'{width}x{height}+{x}+{y}')

    root.mainloop()


if __name__ == "__main__":
    main()
