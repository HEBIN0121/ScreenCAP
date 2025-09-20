## Windows Screen Recorder (C + Python)

Modular Windows screen recording project suitable for a graduation project. It combines a native C DLL (GDI-based screen capture) with a Python application (Tkinter UI + ffmpeg encoding) and supports packaging as a standalone `.exe` via PyInstaller.

### Features
- C DLL using Win32 GDI to capture the desktop as BGRA frames
- Python pipeline streams frames to `ffmpeg` for H.264/MP4 or others
- Tkinter UI: start/stop, FPS, region, output path
- Packaged `.exe` for distribution without Python installed

### Project Structure
```
native/                 # C DLL (GDI capture) with CMake
  include/
  src/
  CMakeLists.txt
  build.ps1
python/
  screensnapper/        # Python package
    capture.py          # ctypes wrapper to C DLL
    recorder.py         # capture loop piping to ffmpeg
    ui.py               # Tkinter UI
    __init__.py
  main.py               # Entry point
  requirements.txt
  build_exe.ps1         # PyInstaller build
scripts/
  fetch_ffmpeg.ps1      # Download ffmpeg (Windows static)
third_party/
  (ffmpeg will be placed here)
```

### Prerequisites
- Windows 10/11 (x64)
- Visual Studio Build Tools or MSVC (for CMake) OR MinGW (adjust toolchain as needed)
- CMake 3.20+
- Python 3.10+ (64-bit)
- PowerShell

### Option A) No-compiler path (recommended if you don't want to install VS)
- Use ffmpeg `gdigrab` backend; no native build needed.
- Run app:
```bat
run.bat
```
- Package exe:
```bat
package.bat
```
Make sure `ffmpeg.exe` is available (either in PATH or run `scripts/fetch_ffmpeg.ps1`).

### Option B) Build the C DLL (optional, native capture)
Open PowerShell in the project root and run:
```powershell
cd native
./build.ps1
```
The DLL will be output to `native/build/Release/screensnapper.dll`.

### Get ffmpeg
```powershell
./scripts/fetch_ffmpeg.ps1
```
This downloads a static Windows build of ffmpeg into `third_party/ffmpeg/bin/ffmpeg.exe`.

### 3) Set up Python env
```powershell
cd python
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 4) Run (development)
```powershell
cd python
python main.py
```

### 5) Package as EXE
```powershell
cd python
./build_exe.ps1
```
The packaged app will be in `python\dist\ScreenRecorder\ScreenRecorder.exe`.

### Notes
- On first run, Windows may prompt for screen capture permission if any overlay/AV is active. GDI capture works for most apps but some hardware-accelerated content may be blacked out.
- Encoding parameters can be adjusted in `screensnapper/recorder.py`.


