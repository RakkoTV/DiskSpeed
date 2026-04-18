# DiskSpeedTest

[Español](README_ES.md) | English

Professional disk speed test program, CrystalDiskMark style.

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-blue.svg)

## 🆕 v3.0 Features

### Core Features
- ✅ **win32file engine** - Uses low-level Windows APIs
- ✅ **FILE_FLAG_WRITE_THROUGH** - Direct physical disk write
- ✅ **FILE_FLAG_NO_BUFFERING** - Read without system cache
- ✅ **Multiple passes** (1, 3, 5, 9) with real averaging
- ✅ **Discards extreme values** (min/max) like CrystalDiskMark
- ✅ **Cache flush** between passes for accuracy
- ✅ **Two modes**: Sequential (1MB) and Random 4K
- ✅ **Sizes**: 100 MB, 500 MB, 1 GB, 2 GB, 4 GB, 8 GB

### New in v3.0
- 📥 **CSV Export** - Export test results to CSV file
- ℹ️ **Disk Information** - View model, firmware, serial, interface
- 📊 **Visual Charts** - Bar charts comparing disk speeds
- 🗂️ **Tabbed Interface** - Separate tabs for Test, Info, and Charts
- 🔄 **Auto-refresh** - Refresh disk info with one click

## Comparison with CrystalDiskMark

| Feature | CrystalDiskMark | DiskSpeedTest |
|---------|-----------------|---------------|
| API | Windows DeviceIoControl | Python win32file + flags |
| Sizes | 1GB, 4GB, etc. | Same sizes |
| Passes | 5 by default | Configurable 1-9 |
| Average | Discards extremes | ✅ Yes, same |
| Results | MB/s | ✅ MB/s standard |
| Modes | Seq, Rnd4K | ✅ Seq, Rnd4K |

## Installation

### From source code:

```bash
git clone https://github.com/RakkoTV/DiskSpeed.git
cd DiskSpeed
pip install -r requirements.txt
python disk_speed_test_pro.py
```

### Requirements:

- Windows 10/11
- Python 3.8+
- pywin32 (included in requirements.txt)

## Usage

### Option 1: Executable (Recommended)

```
dist\DiskSpeedTest.exe
```

### Option 2: Python

```bash
python disk_speed_test_pro.py
```

### Recommended Configuration:

For CrystalDiskMark comparable results:

- **Size**: 1 GB
- **Passes**: 5
- **Method**: Sequential
- **Preparation**: Close all programs before testing

## Disk Classification

| Type | Average Speed |
|------|---------------|
| NVMe Gen5 | > 5000 MB/s |
| NVMe Gen4 | > 2000 MB/s |
| NVMe Gen3 / SSD RAID | > 1000 MB/s |
| SSD SATA Fast | > 300 MB/s |
| SSD SATA Standard | > 150 MB/s |
| HDD 7200 RPM | > 80 MB/s |
| HDD 5400 RPM | < 80 MB/s |

## Build Executable

```bash
pip install -r requirements.txt
pyinstaller --onefile --windowed --name "DiskSpeedTest" disk_speed_test_pro.py
```

Or use the script:
```bash
compilar_exe.bat
```

## License

This project is under the MIT License - see [LICENSE](LICENSE) for details.

## Author

**RakkoTV** - [GitHub](https://github.com/RakkoTV)

## Acknowledgments

- Inspired by [CrystalDiskMark](https://crystalmark.info/en/software/crystaldiskmark/)
- Uses [pywin32](https://github.com/mhammond/pywin32) for Windows APIs
- Uses [psutil](https://github.com/giampaolo/psutil) for system information
