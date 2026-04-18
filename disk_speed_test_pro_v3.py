#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DiskSpeedTest v3.0 - Con exportación CSV, información de disco y gráficos
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import psutil
import os
import time
import threading
import tempfile
import json
import csv
from datetime import datetime
import math

# Importar win32file para acceso directo al disco
try:
    import win32file
    import win32con
    import winerror
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False

# Importar WMI para información de disco
try:
    import wmi
    HAS_WMI = True
except ImportError:
    HAS_WMI = False

# Constants
FILE_FLAG_NO_BUFFERING = 0x20000000
FILE_FLAG_WRITE_THROUGH = 0x80000000
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 1
FILE_SHARE_WRITE = 2


class DiskInfo:
    """Clase para obtener información detallada del disco"""

    def __init__(self):
        self.disk_info = {}
        if HAS_WMI:
            try:
                self.wmi = wmi.WMI()
            except:
                self.wmi = None
        else:
            self.wmi = None

    def get_disk_info(self, mount_point):
        """Obtiene información detallada del disco"""
        info = {
            'model': 'Desconocido',
            'firmware': 'N/A',
            'serial': 'N/A',
            'size_gb': 0,
            'interface': 'SATA',
            'type': 'Unknown'
        }

        try:
            # Obtener letra de unidad
            drive = os.path.splitdrive(mount_point)[0]

            # Información básica con psutil
            usage = psutil.disk_usage(mount_point)
            info['size_gb'] = usage.total / (1024**3)

            # Información detallada con WMI
            if self.wmi:
                try:
                    # Buscar partición
                    for partition in self.wmi.Win32_LogicalDisk(DeviceID=drive):
                        info['size_gb'] = float(partition.Size) / (1024**3)
                        info['type'] = partition.VolumeName or 'Local Disk'

                    # Buscar disco físico
                    for disk in self.wmi.Win32_DiskDrive():
                        # Buscar si este disco contiene la partición
                        for partition in disk.associators('Win32_DiskDriveToDiskPartition'):
                            for logical_disk in partition.associators('Win32_LogicalDiskToPartition'):
                                if logical_disk.DeviceID == drive:
                                    info['model'] = disk.Model or 'Desconocido'
                                    info['firmware'] = disk.FirmwareRevision or 'N/A'
                                    info['serial'] = disk.SerialNumber or 'N/A'
                                    info['size_gb'] = float(disk.Size) / (1024**3)

                                    # Detectar interfaz
                                    if 'NVMe' in disk.Model or 'NVMe' in str(disk.InterfaceType):
                                        info['interface'] = 'NVMe'
                                    elif 'USB' in str(disk.InterfaceType):
                                        info['interface'] = 'USB'
                                    elif 'RAID' in disk.Model:
                                        info['interface'] = 'RAID'
                                    break
                except Exception as e:
                    pass

        except Exception as e:
            pass

        return info


class DiskSpeedTestPro:
    """Versión profesional v3.0 con exportación, info y gráficos"""

    def __init__(self, root):
        self.root = root
        self.root.title("DiskSpeedTest v3.0 - Professional")
        self.root.geometry("1100x850")
        self.root.resizable(False, False)

        # Variables
        self.test_running = False
        self.results = []  # Lista de resultados para exportar/gráficos
        self.file_size_mb = tk.IntVar(value=1000)
        self.test_count = tk.IntVar(value=5)
        self.test_method = tk.StringVar(value="seq")

        # Información de discos detectados
        self.disk_info_cache = {}
        self.disk_info_obj = DiskInfo()

        # Crear UI
        self.setup_ui()
        self.refresh_disks()

    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg="#0d47a1", height=70)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="💾 DiskSpeedTest Pro v3.0 💾",
            font=("Segoe UI", 16, "bold"),
            bg="#0d47a1", fg="white"
        ).pack(pady=(12, 3))

        tk.Label(
            header_frame,
            text="CSV Export • Disk Info • Visual Charts",
            font=("Segoe UI", 8),
            bg="#0d47a1", fg="#90caf9"
        ).pack()

        # Notebook (pestañas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        # Pestaña 1: Test
        self.test_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.test_tab, text="🧪 Speed Test")
        self.setup_test_tab()

        # Pestaña 2: Disk Info
        self.info_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.info_tab, text="ℹ️ Disk Info")
        self.setup_info_tab()

        # Pestaña 3: Charts
        self.chart_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.chart_tab, text="📊 Charts")
        self.setup_chart_tab()

        # Footer
        footer = tk.Frame(self.root, bg="#f5f5f5", height=30)
        footer.pack(fill="x")
        footer.pack_propagate(False)

        tk.Label(
            footer,
            text="DiskSpeedTest Pro v3.0 | MIT License | github.com/RakkoTV/DiskSpeed",
            font=("Segoe UI", 8),
            bg="#f5f5f5", fg="#666"
        ).pack(pady=5)

    def setup_test_tab(self):
        # Panel de configuración
        config_frame = tk.Frame(self.test_tab, bg="#e3f2fd", relief="ridge", bd=2)
        config_frame.pack(pady=8, padx=10, fill="x")

        # Tamaño de prueba
        row1 = tk.Frame(config_frame, bg="#e3f2fd")
        row1.pack(pady=8, padx=10, fill="x")

        tk.Label(
            row1, text="Test Size:",
            font=("Segoe UI", 9, "bold"), bg="#e3f2fd"
        ).pack(side="left", padx=(0, 10))

        sizes = [("100MB", 100), ("500MB", 500), ("1GB", 1024),
                 ("2GB", 2048), ("4GB", 4096), ("8GB", 8192)]

        for text, value in sizes:
            rb = tk.Radiobutton(
                row1, text=text, variable=self.file_size_mb, value=value,
                font=("Segoe UI", 8), bg="#e3f2fd", selectcolor="#bbdefb"
            )
            rb.pack(side="left", padx=2)

        # Número de pasadas
        row2 = tk.Frame(config_frame, bg="#e3f2fd")
        row2.pack(pady=5, padx=10, fill="x")

        tk.Label(
            row2, text="Passes:",
            font=("Segoe UI", 9, "bold"), bg="#e3f2fd"
        ).pack(side="left", padx=(0, 10))

        for passes in [1, 3, 5, 9]:
            rb = tk.Radiobutton(
                row2, text=str(passes), variable=self.test_count,
                value=passes, font=("Segoe UI", 8, "bold"),
                bg="#e3f2fd", width=3, selectcolor="#bbdefb"
            )
            rb.pack(side="left", padx=2)

        # Método de prueba
        row3 = tk.Frame(config_frame, bg="#e3f2fd")
        row3.pack(pady=5, padx=10, fill="x")

        tk.Label(
            row3, text="Method:",
            font=("Segoe UI", 9, "bold"), bg="#e3f2fd"
        ).pack(side="left", padx=(0, 10))

        tk.Radiobutton(
            row3, text="Sequential (1MB)", variable=self.test_method,
            value="seq", font=("Segoe UI", 8), bg="#e3f2fd",
            selectcolor="#bbdefb"
        ).pack(side="left", padx=5)

        tk.Radiobutton(
            row3, text="Random 4K", variable=self.test_method,
            value="rnd", font=("Segoe UI", 8), bg="#e3f2fd",
            selectcolor="#bbdefb"
        ).pack(side="left", padx=5)

        # Discos detectados
        self.disks_label = tk.Label(
            self.test_tab, text="Detecting disks...",
            font=("Segoe UI", 9), fg="#666"
        )
        self.disks_label.pack(pady=5)

        # Botones
        btn_frame = tk.Frame(self.test_tab)
        btn_frame.pack(pady=8)

        self.start_btn = tk.Button(
            btn_frame,
            text="🚀 START TEST",
            command=self.start_test,
            font=("Segoe UI", 12, "bold"),
            bg="#2e7d32", fg="white",
            width=18, height=2,
            cursor="hand2"
        )
        self.start_btn.pack(side="left", padx=5)

        self.export_btn = tk.Button(
            btn_frame,
            text="📥 Export CSV",
            command=self.export_csv,
            font=("Segoe UI", 10, "bold"),
            bg="#1565c0", fg="white",
            width=12, cursor="hand2",
            state="disabled"
        )
        self.export_btn.pack(side="left", padx=5)

        # Barra de progreso
        progress_frame = tk.Frame(self.test_tab)
        progress_frame.pack(pady=8, padx=20, fill="x")

        self.status_label = tk.Label(
            progress_frame, text="Ready to start",
            font=("Segoe UI", 10, "bold"), fg="#1565c0"
        )
        self.status_label.pack()

        self.progress = ttk.Progressbar(
            progress_frame, orient="horizontal",
            length=900, mode="determinate"
        )
        self.progress.pack(pady=5)

        self.progress_detail = tk.Label(
            progress_frame, text="",
            font=("Consolas", 9), fg="#666"
        )
        self.progress_detail.pack()

        # Tabla de resultados
        results_frame = tk.Frame(self.test_tab)
        results_frame.pack(pady=8, padx=10, fill="both", expand=True)

        tk.Label(
            results_frame,
            text="📊 TEST RESULTS",
            font=("Segoe UI", 11, "bold"), fg="#1565c0"
        ).pack(pady=(0, 8))

        # Treeview con scrollbar
        table_container = tk.Frame(results_frame)
        table_container.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(table_container, orient="vertical")
        hsb = ttk.Scrollbar(table_container, orient="horizontal")

        columns = ("disk", "write", "read", "type")
        self.tree = ttk.Treeview(
            table_container, columns=columns, show="headings",
            yscrollcommand=vsb.set, xscrollcommand=hsb.set, height=8
        )

        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        self.tree.heading("disk", text="Disk")
        self.tree.heading("write", text="Write ▼")
        self.tree.heading("read", text="Read ▲")
        self.tree.heading("type", text="Type")

        self.tree.column("disk", width=200, anchor="w")
        self.tree.column("write", width=150, anchor="center")
        self.tree.column("read", width=150, anchor="center")
        self.tree.column("type", width=200, anchor="center")

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        # Estilos de filas
        self.tree.tag_configure("nvme", background="#a5d6a7")
        self.tree.tag_configure("ssd_fast", background="#c8e6c9")
        self.tree.tag_configure("ssd", background="#e8f5e9")
        self.tree.tag_configure("hdd", background="#fff9c4")
        self.tree.tag_configure("slow", background="#ffcdd2")

    def setup_info_tab(self):
        """Pestaña de información de discos"""

        # Panel superior con tabla
        top_frame = tk.Frame(self.info_tab, bg="white")
        top_frame.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(
            top_frame,
            text="💾 DETECTED DISKS INFORMATION",
            font=("Segoe UI", 12, "bold"), fg="#1565c0"
        ).pack(pady=(0, 10))

        # Tabla de información
        info_container = tk.Frame(top_frame)
        info_container.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(info_container, orient="vertical")
        hsb = ttk.Scrollbar(info_container, orient="horizontal")

        columns = ("drive", "model", "size", "interface", "firmware", "serial")
        self.info_tree = ttk.Treeview(
            info_container, columns=columns, show="headings",
            yscrollcommand=vsb.set, xscrollcommand=hsb.set, height=10
        )

        vsb.config(command=self.info_tree.yview)
        hsb.config(command=self.info_tree.xview)

        self.info_tree.heading("drive", text="Drive")
        self.info_tree.heading("model", text="Model")
        self.info_tree.heading("size", text="Size (GB)")
        self.info_tree.heading("interface", text="Interface")
        self.info_tree.heading("firmware", text="Firmware")
        self.info_tree.heading("serial", text="Serial Number")

        self.info_tree.column("drive", width=80, anchor="center")
        self.info_tree.column("model", width=250, anchor="w")
        self.info_tree.column("size", width=100, anchor="center")
        self.info_tree.column("interface", width=100, anchor="center")
        self.info_tree.column("firmware", width=120, anchor="center")
        self.info_tree.column("serial", width=150, anchor="center")

        self.info_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        info_container.grid_rowconfigure(0, weight=1)
        info_container.grid_columnconfigure(0, weight=1)

        # Botón de refresh
        btn_frame = tk.Frame(self.info_tab)
        btn_frame.pack(pady=5)

        tk.Button(
            btn_frame,
            text="🔄 Refresh Info",
            command=self.refresh_disk_info,
            font=("Segoe UI", 9, "bold"),
            bg="#ff9800", fg="white",
            cursor="hand2"
        ).pack()

    def setup_chart_tab(self):
        """Pestaña de gráficos"""

        # Canvas para gráficos
        self.chart_canvas = tk.Canvas(
            self.chart_tab, bg="white",
            width=1000, height=600
        )
        self.chart_canvas.pack(padx=20, pady=20, fill="both", expand=True)

        # Botones
        btn_frame = tk.Frame(self.chart_tab)
        btn_frame.pack(pady=5)

        tk.Button(
            btn_frame, text="📊 Generate Charts",
            command=self.generate_charts,
            font=("Segoe UI", 10, "bold"),
            bg="#9c27b0", fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame, text="🔄 Refresh",
            command=lambda: [self.generate_charts()],
            font=("Segoe UI", 10),
            bg="#ff9800", fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5)

        # Mensaje inicial
        self.chart_canvas.create_text(
            500, 300,
            text="Run a speed test first to generate charts",
            font=("Segoe UI", 14),
            fill="#999"
        )

    def refresh_disks(self):
        """Detecta discos y actualiza UI"""
        self.disks = self.detect_disks()

        if self.disks:
            disk_list = " | ".join([f"{d['label']}" for d in self.disks])
            self.disks_label.config(text=f"Detected: {disk_list}")
            self.refresh_disk_info()
        else:
            self.disks_label.config(text="❌ No disks detected")

    def detect_disks(self):
        """Detecta discos disponibles"""
        disks = []
        try:
            partitions = psutil.disk_partitions(all=False)
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    if usage.total >= 1024 * 1024 * 1024:
                        temp_path = self.get_temp_path_for_disk(partition.mountpoint)

                        disks.append({
                            'path': temp_path,
                            'label': partition.mountpoint,
                            'free_bytes': usage.free,
                            'total_bytes': usage.total
                        })

                        # Cache info del disco
                        self.disk_info_cache[partition.mountpoint] = \
                            self.disk_info_obj.get_disk_info(partition.mountpoint)

                except (PermissionError, OSError):
                    continue
        except Exception as e:
            print(f"Error: {e}")

        disks.sort(key=lambda x: x['label'])
        return disks

    def refresh_disk_info(self):
        """Actualiza la tabla de información de discos"""
        # Limpiar tabla
        for item in self.info_tree.get_children():
            self.info_tree.delete(item)

        # Agregar información
        for mount_point, info in self.disk_info_cache.items():
            self.info_tree.insert("", "end", values=(
                mount_point,
                info['model'][:30] if len(info['model']) > 30 else info['model'],
                f"{info['size_gb']:.1f}",
                info['interface'],
                info['firmware'],
                info['serial']
            ))

    def get_temp_path_for_disk(self, disk_path):
        """Obtiene ruta temporal segura para el disco"""
        try:
            disk_path = os.path.abspath(disk_path)
            drive_letter = os.path.splitdrive(disk_path)[0].upper()

            if drive_letter == os.path.splitdrive(os.environ.get('SYSTEMDRIVE', 'C:'))[0]:
                temp_dir = tempfile.gettempdir()
                if os.path.splitdrive(temp_dir)[0].upper() == drive_letter:
                    return temp_dir

            temp_dir = os.path.join(disk_path, '.temp_speed_test')
            try:
                os.makedirs(temp_dir, exist_ok=True)
                return temp_dir
            except:
                pass

            return disk_path
        except Exception:
            return disk_path

    def format_speed(self, bytes_per_second):
        """Formatea velocidad a MB/s"""
        mb_per_second = bytes_per_second / 1_000_000
        return f"{mb_per_second:.2f} MB/s"

    def get_disk_type(self, write_mb, read_mb):
        """Clasifica el tipo de disco"""
        avg = (write_mb + read_mb) / 2

        if avg > 5000:
            return "NVMe Gen5", "nvme"
        elif avg > 2000:
            return "NVMe Gen4", "nvme"
        elif avg > 1000:
            return "NVMe Gen3/RAID", "ssd_fast"
        elif avg > 300:
            return "SSD SATA Fast", "ssd_fast"
        elif avg > 150:
            return "SSD SATA", "ssd"
        elif avg > 80:
            return "HDD 7200", "hdd"
        else:
            return "HDD/Low", "slow"

    def flush_os_cache(self, path):
        """Limpia caché del sistema"""
        try:
            temp_file = os.path.join(path, "._cache_flush_")
            with open(temp_file, 'wb') as f:
                f.write(b'x' * 1024 * 1024)
                f.flush()
                os.fsync(f.fileno())
            os.remove(temp_file)
            time.sleep(0.15)
        except:
            pass

    def test_with_standard_io(self, path, file_size_bytes, chunk_size, num_passes):
        """Test estándar de I/O"""
        write_speeds = []
        read_speeds = []

        for pass_num in range(num_passes):
            self.flush_os_cache(path)

            temp_fd, temp_file = tempfile.mkstemp(
                suffix=f'.std_test_{pass_num}_{int(time.time())}',
                dir=path, prefix='.disktest_'
            )
            os.close(temp_fd)

            try:
                # Escritura
                self.update_progress_status(
                    f"Pass {pass_num + 1}/{num_passes} - Writing..."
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
                    f"Pass {pass_num + 1}/{num_passes} - Reading..."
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
                except:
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
        """Actualiza estado del progreso"""
        self.root.after(0, lambda: self.status_label.config(text=message))

    def run_tests(self):
        """Ejecuta tests en todos los discos"""
        file_size_mb = self.file_size_mb.get()
        num_passes = self.test_count.get()
        test_method = self.test_method.get()

        file_size_bytes = file_size_mb * 1024 * 1024

        if test_method == "seq":
            chunk_size = 1024 * 1024
        else:
            chunk_size = 4 * 1024

        self.results = []  # Limpiar resultados anteriores

        for disk in self.disks:
            required_bytes = file_size_bytes * 1.3

            if disk['free_bytes'] < required_bytes:
                result = {
                    'disk': disk['label'],
                    'write': 0, 'read': 0,
                    'type': "Insufficient Space", 'tag': "slow"
                }
                self.root.after(0, lambda r=result: self.add_result(r))
                continue

            self.root.after(0, lambda d=disk: self.progress_detail.config(
                text=f"Testing: {d['label']}"
            ))

            write_speed, read_speed = self.test_with_standard_io(
                disk['path'], file_size_bytes, chunk_size, num_passes
            )

            write_mb = write_speed / 1_000_000
            read_mb = read_speed / 1_000_000
            disk_type, tag = self.get_disk_type(write_mb, read_mb)

            # Guardar resultado
            result = {
                'disk': disk['label'],
                'write': write_speed,
                'read': read_speed,
                'write_mb': write_mb,
                'read_mb': read_mb,
                'type': disk_type,
                'tag': tag,
                'timestamp': datetime.now().isoformat(),
                'test_size_mb': file_size_mb,
                'passes': num_passes,
                'method': test_method
            }

            self.results.append(result)

            # Agregar a tabla
            self.root.after(0, lambda: self.add_result(result))

        self.root.after(0, self.test_completed)

    def add_result(self, result):
        """Agrega resultado a la tabla"""
        self.tree.insert("", "end", values=(
            result['disk'],
            self.format_speed(result['write']) if isinstance(result['write'], (int, float)) else "N/A",
            self.format_speed(result['read']) if isinstance(result['read'], (int, float)) else "N/A",
            result['type']
        ), tags=(result['tag'],))

    def test_completed(self):
        """Maneja completion del test"""
        self.test_running = False
        self.status_label.config(text="✅ TEST COMPLETED")
        self.progress_detail.config(text="")
        self.start_btn.config(state="normal", bg="#2e7d32", text="🔄 NEW TEST")
        self.export_btn.config(state="normal")

        # Actualizar gráficos si estamos en esa pestaña
        if self.notebook.index(self.notebook.select()) == 2:
            self.generate_charts()

    def start_test(self):
        """Inicia el test"""
        if self.test_running:
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.test_running = True
        self.start_btn.config(state="disabled", bg="#757575", text="⏳ TESTING...")
        self.progress['value'] = 0

        thread = threading.Thread(target=self.run_tests, daemon=True)
        thread.start()

    def export_csv(self):
        """Exporta resultados a CSV"""
        if not self.results:
            messagebox.showwarning("Warning", "No results to export")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"disk_speed_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )

        if not filename:
            return

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)

                # Header
                writer.writerow([
                    'Timestamp', 'Disk', 'Write Speed (MB/s)',
                    'Read Speed (MB/s)', 'Type',
                    'Test Size (MB)', 'Passes', 'Method'
                ])

                # Data
                for result in self.results:
                    writer.writerow([
                        result['timestamp'],
                        result['disk'],
                        f"{result['write_mb']:.2f}",
                        f"{result['read_mb']:.2f}",
                        result['type'],
                        result['test_size_mb'],
                        result['passes'],
                        result['method']
                    ])

            messagebox.showinfo("Success", f"Results exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export:\n{e}")

    def generate_charts(self):
        """Genera gráficos visuales"""
        self.chart_canvas.delete("all")

        if not self.results:
            self.chart_canvas.create_text(
                500, 300,
                text="No test results available.\nRun a speed test first.",
                font=("Segoe UI", 14),
                fill="#999"
            )
            return

        # Configuración
        canvas_width = 1000
        canvas_height = 600
        margin_left = 150
        margin_bottom = 100
        chart_width = canvas_width - margin_left - 50
        chart_height = canvas_height - margin_bottom - 80

        # Encontrar velocidad máxima para escala
        max_speed = max([
            max(r['write_mb'], r['read_mb'])
            for r in self.results if r['write'] > 0
        ])
        max_speed = max(max_speed * 1.1, 100)  # 10% extra

        # Dibujar título
        self.chart_canvas.create_text(
            canvas_width // 2, 30,
            text="📊 Disk Speed Comparison",
            font=("Segoe UI", 16, "bold"),
            fill="#1565c0"
        )

        # Dibujar ejes
        axis_y = 80
        axis_x_start = margin_left
        axis_x_end = canvas_width - 50
        axis_y_end = canvas_height - margin_bottom

        # Eje Y
        self.chart_canvas.create_line(
            axis_x_start, axis_y,
            axis_x_start, axis_y_end,
            width=2, fill="#333"
        )

        # Eje X
        self.chart_canvas.create_line(
            axis_x_start, axis_y_end,
            axis_x_end, axis_y_end,
            width=2, fill="#333"
        )

        # Escala Y (velocidades)
        for i in range(6):
            y = axis_y_end - (i * chart_height / 5)
            speed = (i * max_speed / 5)

            # Línea de grid
            self.chart_canvas.create_line(
                axis_x_start, y, axis_x_end, y,
                fill="#e0e0e0", dash=(2, 2)
            )

            # Texto de escala
            self.chart_canvas.create_text(
                axis_x_start - 10, y,
                text=f"{speed:.0f}",
                font=("Segoe UI", 9),
                fill="#666", anchor="e"
            )

        # Etiqueta Y
        self.chart_canvas.create_text(
            50, (axis_y + axis_y_end) // 2,
            text="Speed (MB/s)",
            font=("Segoe UI", 10, "bold"),
            fill="#333", angle=90
        )

        # Dibujar barras para cada disco
        bar_width = 40
        spacing = 80
        x_pos = axis_x_start + 30

        colors_write = "#1976d2"
        colors_read = "#4caf50"

        for i, result in enumerate(self.results):
            if result['write'] == 0:
                continue

            # Altura de barras
            write_height = (result['write_mb'] / max_speed) * chart_height
            read_height = (result['read_mb'] / max_speed) * chart_height

            # Barra de escritura
            write_y = axis_y_end - write_height
            self.chart_canvas.create_rectangle(
                x_pos, write_y,
                x_pos + bar_width, axis_y_end,
                fill=colors_write, outline="#0d47a1"
            )

            # Valor de escritura
            self.chart_canvas.create_text(
                x_pos + bar_width // 2, write_y - 10,
                text=f"{result['write_mb']:.0f}",
                font=("Segoe UI", 8, "bold"),
                fill="#1976d2"
            )

            # Barra de lectura
            read_y = axis_y_end - read_height
            self.chart_canvas.create_rectangle(
                x_pos + bar_width + 5, read_y,
                x_pos + bar_width * 2 + 5, axis_y_end,
                fill=colors_read, outline="#2e7d32"
            )

            # Valor de lectura
            self.chart_canvas.create_text(
                x_pos + bar_width + 5 + bar_width // 2, read_y - 10,
                text=f"{result['read_mb']:.0f}",
                font=("Segoe UI", 8, "bold"),
                fill="#4caf50"
            )

            # Etiqueta de disco
            self.chart_canvas.create_text(
                x_pos + bar_width, axis_y_end + 20,
                text=result['disk'],
                font=("Segoe UI", 9, "bold"),
                fill="#333", anchor="n"
            )

            # Tipo de disco
            self.chart_canvas.create_text(
                x_pos + bar_width, axis_y_end + 40,
                text=result['type'],
                font=("Segoe UI", 7),
                fill="#666", anchor="n"
            )

            x_pos += bar_width * 2 + spacing

        # Leyenda
        legend_y = axis_y_end + 60
        self.chart_canvas.create_rectangle(
            canvas_width - 250, legend_y - 10,
            canvas_width - 230, legend_y + 10,
            fill=colors_write
        )
        self.chart_canvas.create_text(
            canvas_width - 220, legend_y,
            text="Write",
            font=("Segoe UI", 9),
            fill="#333", anchor="w"
        )

        self.chart_canvas.create_rectangle(
            canvas_width - 130, legend_y - 10,
            canvas_width - 110, legend_y + 10,
            fill=colors_read
        )
        self.chart_canvas.create_text(
            canvas_width - 100, legend_y,
            text="Read",
            font=("Segoe UI", 9),
            fill="#333", anchor="w"
        )


def main():
    root = tk.Tk()
    app = DiskSpeedTestPro(root)

    # Centrar ventana
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() - width) // 2
    y = (root.winfo_screenheight() - height) // 2
    root.geometry(f'{width}x{height}+{x}+{y}')

    root.mainloop()


if __name__ == "__main__":
    main()
