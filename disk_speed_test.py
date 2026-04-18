import tkinter as tk
from tkinter import ttk
import psutil
import os
import time
import ctypes
from ctypes import wintypes
from threading import Thread
import mmap
import tempfile

# Constants for Windows API
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
CREATE_ALWAYS = 2
FILE_FLAG_NO_BUFFERING = 0x20000000
FILE_FLAG_WRITE_THROUGH = 0x80000000
FILE_ATTRIBUTE_NORMAL = 0x80
INVALID_HANDLE_VALUE = -1

# Windows API functions
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)

CreateFileW = kernel32.CreateFileW
CreateFileW.restype = wintypes.HANDLE
CreateFileW.argtypes = [
    wintypes.LPCWSTR,  # lpFileName
    wintypes.DWORD,    # dwDesiredAccess
    wintypes.DWORD,    # dwShareMode
    wintypes.LPVOID,   # lpSecurityAttributes
    wintypes.DWORD,    # dwCreationDisposition
    wintypes.DWORD,    # dwFlagsAndAttributes
    wintypes.HANDLE    # hTemplateFile
]

WriteFile = kernel32.WriteFile
WriteFile.restype = wintypes.BOOL
WriteFile.argtypes = [
    wintypes.HANDLE,   # hFile
    wintypes.LPVOID,   # lpBuffer
    wintypes.DWORD,    # nNumberOfBytesToWrite
    ctypes.POINTER(wintypes.DWORD),  # lpNumberOfBytesWritten
    wintypes.LPVOID    # lpOverlapped
]

ReadFile = kernel32.ReadFile
ReadFile.restype = wintypes.BOOL
ReadFile.argtypes = [
    wintypes.HANDLE,   # hFile
    wintypes.LPVOID,   # lpBuffer
    wintypes.DWORD,    # nNumberOfBytesToRead
    ctypes.POINTER(wintypes.DWORD),  # lpNumberOfBytesRead
    wintypes.LPVOID    # lpOverlapped
]

CloseHandle = kernel32.CloseHandle
CloseHandle.restype = wintypes.BOOL
CloseHandle.argtypes = [wintypes.HANDLE]

FlushFileBuffers = kernel32.FlushFileBuffers
FlushFileBuffers.restype = wintypes.BOOL
FlushFileBuffers.argtypes = [wintypes.HANDLE]


class DiskSpeedTestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Test de Velocidad de Disco Pro - CrystalDiskMark Style")
        self.root.geometry("850x700")
        self.root.resizable(False, False)

        # Variables
        self.test_running = False
        self.results = []
        self.file_size_mb = tk.IntVar(value=1000)  # Por defecto 1 GB
        self.test_count = tk.IntVar(value=5)  # Número de pasadas

        self.setup_ui()

    def setup_ui(self):
        # Título
        title_label = tk.Label(
            self.root,
            text="⚡ Test de Velocidad de Disco Pro ⚡",
            font=("Arial", 16, "bold"),
            fg="#1976D2"
        )
        title_label.pack(pady=10)

        # Frame de configuración
        config_frame = tk.Frame(self.root, bg="#E3F2FD", relief="ridge", bd=2)
        config_frame.pack(pady=5, padx=15, fill="x")

        # Primera fila de configuración
        row1 = tk.Frame(config_frame, bg="#E3F2FD")
        row1.pack(pady=8, padx=10)

        tk.Label(
            row1,
            text="Tamaño de prueba:",
            font=("Arial", 10, "bold"),
            bg="#E3F2FD"
        ).pack(side="left", padx=(0, 10))

        sizes = [("100 MB", 100), ("500 MB", 500), ("1 GB", 1024),
                 ("2 GB", 2048), ("4 GB", 4096), ("8 GB", 8192)]

        for text, value in sizes:
            rb = tk.Radiobutton(
                row1, text=text, variable=self.file_size_mb, value=value,
                font=("Arial", 9), bg="#E3F2FD"
            )
            rb.pack(side="left", padx=2)

        # Segunda fila - número de pruebas
        row2 = tk.Frame(config_frame, bg="#E3F2FD")
        row2.pack(pady=5, padx=10)

        tk.Label(
            row2,
            text="Número de pasadas:",
            font=("Arial", 10, "bold"),
            bg="#E3F2FD"
        ).pack(side="left", padx=(0, 10))

        for i in [1, 3, 5, 10]:
            rb = tk.Radiobutton(
                row2, text=str(i), variable=self.test_count, value=i,
                font=("Arial", 9), bg="#E3F2FD", width=3
            )
            rb.pack(side="left", padx=2)

        tk.Label(
            row2,
            text="(Más pasadas = Promedio más preciso)",
            font=("Arial", 8, "italic"),
            fg="gray", bg="#E3F2FD"
        ).pack(side="left", padx=(10, 0))

        # Discos detectados
        self.disks_label = tk.Label(
            self.root, text="Detectando discos...",
            font=("Arial", 9), fg="gray"
        )
        self.disks_label.pack(pady=5)

        # Botón de inicio
        self.start_btn = tk.Button(
            self.root, text="🚀 INICIAR TEST",
            command=self.start_test,
            font=("Arial", 12, "bold"),
            bg="#4CAF50", fg="white",
            width=20, height=2, cursor="hand2"
        )
        self.start_btn.pack(pady=8)

        # Barra de progreso
        progress_frame = tk.Frame(self.root)
        progress_frame.pack(pady=8, padx=30, fill="x")

        self.status_label = tk.Label(
            progress_frame, text="Listo para iniciar",
            font=("Arial", 10, "bold")
        )
        self.status_label.pack()

        self.progress = ttk.Progressbar(
            progress_frame, orient="horizontal",
            length=700, mode="determinate"
        )
        self.progress.pack(pady=8)

        self.progress_label = tk.Label(
            progress_frame, text="", font=("Arial", 9), fg="#555"
        )
        self.progress_label.pack()

        # Tabla de resultados
        results_frame = tk.Frame(self.root)
        results_frame.pack(pady=8, padx=15, fill="both", expand=True)

        tk.Label(
            results_frame,
            text="📊 RESULTADOS (Promedio de N pasadas)",
            font=("Arial", 11, "bold"), fg="#1976D2"
        ).pack(pady=(0, 8))

        # Tabla
        table_frame = tk.Frame(results_frame)
        table_frame.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(table_frame, orient="vertical")
        hsb = ttk.Scrollbar(table_frame, orient="horizontal")

        columns = ("disco", "escritura", "lectura", "tipo")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings",
            yscrollcommand=vsb.set, xscrollcommand=hsb.set, height=8
        )

        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        self.tree.heading("disco", text="Disco")
        self.tree.heading("escritura", text="Escritura ▼")
        self.tree.heading("lectura", text="Lectura ▲")
        self.tree.heading("tipo", text="Tipo Detectado")

        self.tree.column("disco", width=120, anchor="center")
        self.tree.column("escritura", width=180, anchor="center")
        self.tree.column("lectura", width=180, anchor="center")
        self.tree.column("tipo", width=200, anchor="center")

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Estilos de filas
        self.tree.tag_configure("nvme", background="#A5D6A7", foreground="#1B5E20")
        self.tree.tag_configure("ssd_fast", background="#C8E6C9", foreground="#2E7D32")
        self.tree.tag_configure("ssd", background="#E8F5E9", foreground="#388E3C")
        self.tree.tag_configure("hdd", background="#FFF9C4", foreground="#F57F17")
        self.tree.tag_configure("slow", background="#FFCDD2", foreground="#C62828")

        # Info
        tk.Label(
            self.root,
            text="Nota: Los resultados pueden variar. Cierra其他 programas antes de testear.",
            font=("Arial", 8), fg="gray"
        ).pack(pady=3)

    def get_temp_path_for_disk(self, disk_path):
        """
        Obtiene una ruta temporal válida para el disco.
        Para el disco del sistema, usa el directorio temporal del usuario.
        """
        try:
            disk_path = os.path.abspath(disk_path)
            drive_letter = os.path.splitdrive(disk_path)[0].upper()

            # Para el disco del sistema, usar TEMP del usuario
            if drive_letter == os.path.splitdrive(os.environ.get('SYSTEMDRIVE', 'C:'))[0]:
                temp_dir = tempfile.gettempdir()
                if os.path.splitdrive(temp_dir)[0].upper() == drive_letter:
                    return temp_dir

            # Para otros discos, intentar crear directorio temporal
            temp_dir = os.path.join(disk_path, '.temp_speed_test')
            try:
                os.makedirs(temp_dir, exist_ok=True)
                return temp_dir
            except:
                pass

            return disk_path
        except Exception:
            return disk_path

    def detect_disks(self):
        """Detecta todos los discos disponibles"""
        self.disks = []
        try:
            partitions = psutil.disk_partitions(all=False)
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    if usage.total > 1024 * 1024 * 1024:  # Al menos 1 GB
                        temp_path = self.get_temp_path_for_disk(partition.mountpoint)
                        self.disks.append({
                            'path': temp_path,
                            'label': partition.mountpoint,
                            'free_bytes': usage.free
                        })
                except (PermissionError, Exception):
                    continue
        except Exception as e:
            print(f"Error: {e}")

        self.disks.sort(key=lambda x: x['label'])
        return self.disks

    def format_speed(self, bytes_per_second):
        """Formatea velocidad - usa MB/s como CrystalDiskMark"""
        mb_per_second = bytes_per_second / (1024 * 1024)
        return f"{mb_per_second:.2f} MB/s"

    def get_disk_type(self, write_mb, read_mb):
        """Clasifica el tipo de disco"""
        avg = (write_mb + read_mb) / 2
        if avg > 3000:
            return "NVMe Gen5", "nvme"
        elif avg > 1500:
            return "NVMe Gen4", "nvme"
        elif avg > 500:
            return "NVMe Gen3 / SSD RAID", "ssd_fast"
        elif avg > 300:
            return "SSD SATA Rápido", "ssd_fast"
        elif avg > 150:
            return "SSD SATA Estándar", "ssd"
        elif avg > 80:
            return "HDD 7200 RPM", "hdd"
        else:
            return "HDD 5400 RPM/Lento", "slow"

    def flush_disk_cache(self, path):
        """Intenta limpiar el caché del disco"""
        try:
            # Crear y abrir un archivo para forzar flush
            test_file = os.path.join(path, "._flush_tmp_")
            with open(test_file, 'wb') as f:
                f.write(b'x' * 1024 * 1024)
                f.flush()
                os.fsync(f.fileno())
            os.remove(test_file)
            time.sleep(0.2)
        except:
            pass

    def test_disk_speed_pro(self, disk_info, file_size_mb, num_passes):
        """Test profesional con múltiples pasadas y promedio"""
        path = disk_info['path']
        file_size = file_size_mb * 1024 * 1024

        # Alineación de 1 MB (óptimo para SSD)
        chunk_size = 1024 * 1024

        # Usar tempfile para crear archivo único y seguro
        temp_fd, temp_file = tempfile.mkstemp(
            suffix='.speed_test',
            dir=path,
            prefix='.disktest_'
        )
        os.close(temp_fd)  # Cerrar file descriptor, lo reabriremos después

        write_speeds = []
        read_speeds = []

        try:
            for pass_num in range(num_passes):
                # Limpiar caché entre pasadas
                self.flush_disk_cache(path)

                # === TEST DE ESCRITURA ===
                self.root.after(0, lambda p=pass_num+1: self.update_status(
                    f"Pasada {p}/{num_passes} - Escribiendo {file_size_mb} MB en {disk_info['label']}..."))

                start_time = time.time()
                written = 0

                with open(temp_file, 'wb', buffering=8*1024*1024) as f:
                    data = b'x' * chunk_size
                    while written < file_size:
                        f.write(data)
                        written += chunk_size

                        # Actualizar progreso
                        total_progress = ((pass_num * 2) + (written / file_size)) / (num_passes * 2) * 100
                        self.root.after(0, lambda p=total_progress: self.progress.configure(value=p))
                        self.root.after(0, lambda w=written: self.progress_label.config(
                            text=f"Escritura: {self.format_speed(w/((time.time()-start_time+0.001)*1024*1024)) if w > 0 else '0 MB/s'}"))

                    # Forzar escritura física ANTES de cerrar el archivo
                    f.flush()
                    os.fsync(f.fileno())

                elapsed = time.time() - start_time
                if elapsed > 0:
                    write_speeds.append(written / elapsed)

                # Pausa breve
                time.sleep(0.3)

                # === TEST DE LECTURA ===
                self.root.after(0, lambda p=pass_num+1: self.update_status(
                    f"Pasada {p}/{num_passes} - Leyendo {file_size_mb} MB de {disk_info['label']}..."))

                # Invalidar caché de sistema
                try:
                    with open(temp_file, 'rb') as f:
                        start_time = time.time()
                        read_bytes = 0

                        while read_bytes < file_size:
                            chunk = f.read(chunk_size)
                            if not chunk:
                                break
                            read_bytes += len(chunk)

                            # Actualizar progreso
                            total_progress = ((pass_num * 2) + 1 + (read_bytes / file_size)) / (num_passes * 2) * 100
                            self.root.after(0, lambda p=total_progress: self.progress.configure(value=p))
                            self.root.after(0, lambda r=read_bytes: self.progress_label.config(
                                text=f"Lectura: {self.format_speed(r/((time.time()-start_time+0.001)*1024*1024)) if r > 0 else '0 MB/s'}"))

                        elapsed = time.time() - start_time
                        if elapsed > 0:
                            read_speeds.append(read_bytes / elapsed)
                except:
                    pass

            # Calcular promedios (descartar min/max como CrystalDiskMark)
            if write_speeds:
                if len(write_speeds) >= 3:
                    write_speeds = sorted(write_speeds)[1:-1]  # Quitar extremos
                avg_write = sum(write_speeds) / len(write_speeds)
            else:
                avg_write = 0

            if read_speeds:
                if len(read_speeds) >= 3:
                    read_speeds = sorted(read_speeds)[1:-1]
                avg_read = sum(read_speeds) / len(read_speeds)
            else:
                avg_read = 0

        except Exception as e:
            print(f"Error en {path}: {e}")
            avg_write, avg_read = 0, 0

        finally:
            # Eliminar archivo temporal
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except:
                pass

        return avg_write, avg_read

    def update_status(self, message):
        self.status_label.config(text=message)

    def run_all_tests(self):
        file_size_mb = self.file_size_mb.get()
        num_passes = self.test_count.get()
        total_disks = len(self.disks)

        for idx, disk in enumerate(self.disks):
            required_bytes = file_size_mb * 1024 * 1024 * 1.3

            if disk['free_bytes'] < required_bytes:
                result = {
                    'disk': disk['label'],
                    'write': "N/A", 'read': "N/A",
                    'type': "Espacio insuficiente", 'tag': "slow"
                }
                self.root.after(0, lambda r=result: self.add_result(r))
                continue

            self.root.after(0, lambda d=disk: self.progress_label.config(text=f"Analizando: {d['label']}"))

            write_speed, read_speed = self.test_disk_speed_pro(disk, file_size_mb, num_passes)

            write_mb = write_speed / (1024 * 1024)
            read_mb = read_speed / (1024 * 1024)
            disk_type, tag = self.get_disk_type(write_mb, read_mb)

            result = {
                'disk': disk['label'],
                'write': self.format_speed(write_speed),
                'read': self.format_speed(read_speed),
                'type': disk_type, 'tag': tag
            }

            self.root.after(0, lambda r=result: self.add_result(r))

        self.root.after(0, self.test_completed)

    def add_result(self, result):
        self.tree.insert("", "end", values=(
            result['disk'], result['write'], result['read'], result['type']
        ), tags=(result['tag'],))

    def test_completed(self):
        self.test_running = False
        self.update_status("✅ ¡TEST COMPLETADO!")
        self.progress_label.config(text="")
        self.start_btn.config(state="normal", bg="#4CAF50", text="🔄 NUEVO TEST")

    def start_test(self):
        if self.test_running:
            return

        self.disks = self.detect_disks()

        if self.disks:
            disk_list = ", ".join([d['label'] for d in self.disks])
            self.disks_label.config(text=f"Discos: {disk_list}")
        else:
            self.disks_label.config(text="❌ No se detectaron discos")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.test_running = True
        self.start_btn.config(state="disabled", bg="#888", text="⏳ TESTEANDO...")
        self.progress['value'] = 0

        Thread(target=self.run_all_tests, daemon=True).start()


def main():
    root = tk.Tk()
    style = ttk.Style()
    style.theme_use('clam')

    style.configure("Horizontal.TProgressbar",
                    troughcolor='#E0E0E0', background='#4CAF50')

    app = DiskSpeedTestApp(root)

    root.update_idletasks()
    x = (root.winfo_screenwidth() - root.winfo_width()) // 2
    y = (root.winfo_screenheight() - root.winfo_height()) // 2
    root.geometry(f'+{x}+{y}')

    root.mainloop()


if __name__ == "__main__":
    main()
