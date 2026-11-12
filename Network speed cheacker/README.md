# 🌐 NetSpeed Monitor

<div align="center">

![Platform](https://img.shields.io/badge/Platform-Windows-blue?logo=windows)
![Python](https://img.shields.io/badge/Python-3.12-yellow?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

**A lightweight, always-on-top network speed monitor that lives on your taskbar.**  
Displays real-time upload & download speeds in KB/s or MB/s — fully customizable, crash-proof, and auto-starts with Windows.

</div>

---

## 📸 Preview

```
▲   1.24 MB/s
▼  12.87 MB/s
```

> Sits quietly at the bottom of your screen, next to the clock — always visible, never in the way.

---

## ✨ Features

- **📊 Real-time Speed** — Upload (▲) and Download (▼) updated every second
- **📐 Auto Unit Switching** — Automatically shows KB/s or MB/s based on current speed
- **🎨 Full Customization** — Font family, size, bold, text color, background color, opacity
- **📌 Always on Top** — Stays visible over all other windows, just like the taskbar clock
- **🖱️ Draggable** — Drag it anywhere on screen; position is saved automatically
- **🚀 Auto-Start** — Optional: launch automatically when Windows starts
- **♻️ Crash-Proof** — Self-restarts on any error; watchdog thread relaunches on freeze
- **💾 Single EXE** — No installation needed, no Python required

---

## 🚀 Getting Started

### Option 1 — Use the prebuilt EXE (recommended)

1. Download `NetSpeedMonitor.exe` from the [Releases](../../releases) page
2. Double-click to run — it appears at the bottom-right of your screen instantly
3. **Right-click → ⚙ Settings → check "Run at Windows Startup"** to auto-launch with Windows

### Option 2 — Build from source

**Requirements:**
- Python 3.10+
- pip

```bash
git clone https://github.com/YOUR_USERNAME/NetSpeedMonitor.git
cd NetSpeedMonitor

pip install psutil pyinstaller

pyinstaller --onefile --noconsole --name "NetSpeedMonitor" netspeed.py
```

The EXE will be in the `dist/` folder.

---

## 🎛️ Usage

| Action | How |
|--------|-----|
| **Move widget** | Left-click and drag |
| **Open Settings** | Right-click → ⚙ Settings |
| **Enable auto-start** | Settings → ☑ Run at Windows Startup |
| **Exit** | Right-click → ✕ Exit |

### Settings Panel

| Option | Description |
|--------|-------------|
| **Font** | Choose any installed font on your system |
| **Size** | Font size from 6 to 48 |
| **Bold** | Toggle bold text |
| **Text Color** | Pick any color via color picker |
| **Background** | Pick background color |
| **Opacity** | Transparency from 20% to 100% |
| **Speed Unit** | Auto (smart switch) / KB/s / MB/s |
| **Auto-Start** | Register/remove from Windows startup |

---

## 🛡️ Reliability

The app is designed to **never stop on its own**:

- **Crash Recovery Loop** — If any error occurs, the app restarts itself within 2 seconds
- **Watchdog Thread** — Monitors the UI; if it freezes for 15+ seconds, automatically relaunches the EXE
- **Network Interface Guard** — Handles WiFi/Ethernet disconnects and reconnects gracefully (no crash on counter reset)
- **Close Protection** — The window cannot be accidentally closed; only **Right-click → Exit** stops it
- **Crash Logs** — Any errors are written to `netspeed_crash.log` next to the EXE for debugging

---

## 📁 File Structure

```
NetSpeedMonitor/
├── netspeed.py               # Main application source
├── netspeed.spec             # PyInstaller build config
├── build.bat                 # One-click build script
├── README.md                 # This file
├── dist/
│   └── NetSpeedMonitor.exe   # Ready-to-run EXE
└── netspeed_config.json      # Auto-created; stores your settings & position
```

> `netspeed_config.json` is created automatically next to the EXE on first run.

---

## ⚙️ Configuration File

Settings are stored in `netspeed_config.json`:

```json
{
  "font_family": "Consolas",
  "font_size": 11,
  "font_bold": true,
  "text_color": "#00FF88",
  "bg_color": "#1a1a1a",
  "opacity": 0.9,
  "pos_x": 1820,
  "pos_y": 1020,
  "unit": "auto",
  "update_interval": 1000
}
```

---

## 🔧 Tech Stack

| Component | Technology |
|-----------|-----------|
| UI | Python `tkinter` |
| Network Stats | `psutil` |
| Packaging | `PyInstaller` |
| Auto-Start | Windows Registry (`HKCU\Run`) |
| Persistence | JSON config file |

---

## 📋 Requirements (source build only)

```
psutil>=5.9.0
pyinstaller>=6.0.0
```

Python's built-in `tkinter` and `winreg` are used — no extra UI dependencies.

---

## 🪟 Windows Compatibility

| Windows Version | Status |
|----------------|--------|
| Windows 10 | ✅ Fully supported |
| Windows 11 | ✅ Fully supported |
| Windows 7/8 | ⚠️ Not tested |

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

---

<div align="center">
Made with ❤️ using Python & tkinter
</div>
