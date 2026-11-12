import tkinter as tk
from tkinter import font as tkfont, colorchooser, ttk
import psutil
import time
import json
import os
import sys
import winreg
import threading
import subprocess
import traceback

# ── Paths ────────────────────────────────────────────────────────────────────
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(BASE_DIR, "netspeed_config.json")
STARTUP_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME    = "NetSpeedMonitor"

# ── Startup registry ─────────────────────────────────────────────────────────
def _exe_path():
    return sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)

def set_startup(enabled: bool):
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_KEY, 0, winreg.KEY_SET_VALUE)
        if enabled:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{_exe_path()}"')
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass

def get_startup() -> bool:
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_KEY, 0, winreg.KEY_READ)
        val, _ = winreg.QueryValueEx(key, APP_NAME)
        winreg.CloseKey(key)
        return _exe_path().lower() in val.lower()
    except Exception:
        return False

# ── Config ───────────────────────────────────────────────────────────────────
DEFAULT_CONFIG = {
    "font_family": "Consolas",
    "font_size": 11,
    "font_bold": True,
    "text_color": "#00FF88",
    "bg_color": "#1a1a1a",
    "opacity": 0.90,
    "pos_x": -1,
    "pos_y": -1,
    "unit": "auto",
    "update_interval": 1000,
}

def load_config():
    try:
        with open(CONFIG_FILE, "r") as f:
            cfg = json.load(f)
        for k, v in DEFAULT_CONFIG.items():
            cfg.setdefault(k, v)
        return cfg
    except Exception:
        return DEFAULT_CONFIG.copy()

def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass

# ── Speed formatting ─────────────────────────────────────────────────────────
def fmt(bps, unit):
    bps = max(0.0, bps)
    if unit == "MB":
        return f"{bps/1048576:6.2f} MB/s"
    elif unit == "KB":
        return f"{bps/1024:6.2f} KB/s"
    else:
        mb = bps / 1048576
        return f"{mb:6.2f} MB/s" if mb >= 1 else f"{bps/1024:6.2f} KB/s"

# ── Settings Window ──────────────────────────────────────────────────────────
class SettingsWindow:
    def __init__(self, parent, cfg, on_save):
        self.cfg     = cfg.copy()
        self.on_save = on_save
        self.win = tk.Toplevel(parent)
        self.win.title("NetSpeed Settings")
        self.win.resizable(False, False)
        self.win.attributes("-topmost", True)
        self.win.grab_set()
        self._build()

    def _build(self):
        win = self.win
        pad = {"padx": 10, "pady": 5}

        rows = [
            ("Font:",       self._font_row),
            ("Size:",       self._size_row),
            (None,          self._bold_row),
            ("Text Color:", self._txtcolor_row),
            ("Background:", self._bgcolor_row),
            ("Opacity:",    self._opacity_row),
            ("Speed Unit:", self._unit_row),
            ("Auto-Start:", self._startup_row),
        ]
        for i, (label, builder) in enumerate(rows):
            if label:
                tk.Label(win, text=label).grid(row=i, column=0, sticky="e", **pad)
            builder(win, i, pad)

        bf = tk.Frame(win)
        bf.grid(row=len(rows), column=0, columnspan=2, pady=10)
        tk.Button(bf, text="Save",   width=10, command=self._save).pack(side="left", padx=5)
        tk.Button(bf, text="Cancel", width=10, command=self.win.destroy).pack(side="left", padx=5)

    def _font_row(self, win, r, pad):
        self.font_var = tk.StringVar(value=self.cfg["font_family"])
        families = sorted(set(tkfont.families()))
        ttk.Combobox(win, textvariable=self.font_var, values=families, width=20).grid(row=r, column=1, **pad)

    def _size_row(self, win, r, pad):
        self.size_var = tk.IntVar(value=self.cfg["font_size"])
        tk.Spinbox(win, from_=6, to=48, textvariable=self.size_var, width=5).grid(row=r, column=1, sticky="w", **pad)

    def _bold_row(self, win, r, pad):
        self.bold_var = tk.BooleanVar(value=self.cfg["font_bold"])
        tk.Checkbutton(win, text="Bold", variable=self.bold_var).grid(row=r, column=1, sticky="w", **pad)

    def _txtcolor_row(self, win, r, pad):
        self.txt_color = self.cfg["text_color"]
        self.txt_btn = tk.Button(win, text="  ", bg=self.txt_color,
                                 command=self._pick_text_color, width=4)
        self.txt_btn.grid(row=r, column=1, sticky="w", **pad)

    def _bgcolor_row(self, win, r, pad):
        self.bg_color = self.cfg["bg_color"]
        self.bg_btn = tk.Button(win, text="  ", bg=self.bg_color,
                                command=self._pick_bg_color, width=4)
        self.bg_btn.grid(row=r, column=1, sticky="w", **pad)

    def _opacity_row(self, win, r, pad):
        self.opacity_var = tk.DoubleVar(value=self.cfg["opacity"])
        tk.Scale(win, variable=self.opacity_var, from_=0.2, to=1.0,
                 resolution=0.05, orient="horizontal", length=150).grid(row=r, column=1, **pad)

    def _unit_row(self, win, r, pad):
        self.unit_var = tk.StringVar(value=self.cfg["unit"])
        ttk.Combobox(win, textvariable=self.unit_var, values=["auto","KB","MB"],
                     width=6, state="readonly").grid(row=r, column=1, sticky="w", **pad)

    def _startup_row(self, win, r, pad):
        self.startup_var = tk.BooleanVar(value=get_startup())
        tk.Checkbutton(win, text="Run at Windows Startup",
                       variable=self.startup_var).grid(row=r, column=1, sticky="w", **pad)

    def _pick_text_color(self):
        c = colorchooser.askcolor(color=self.txt_color, parent=self.win, title="Text Color")
        if c[1]:
            self.txt_color = c[1]
            self.txt_btn.config(bg=self.txt_color)

    def _pick_bg_color(self):
        c = colorchooser.askcolor(color=self.bg_color, parent=self.win, title="Background Color")
        if c[1]:
            self.bg_color = c[1]
            self.bg_btn.config(bg=self.bg_color)

    def _save(self):
        self.cfg.update({
            "font_family": self.font_var.get(),
            "font_size":   self.size_var.get(),
            "font_bold":   self.bold_var.get(),
            "text_color":  self.txt_color,
            "bg_color":    self.bg_color,
            "opacity":     round(self.opacity_var.get(), 2),
            "unit":        self.unit_var.get(),
        })
        set_startup(self.startup_var.get())
        self.on_save(self.cfg)
        self.win.destroy()

# ── Main App ─────────────────────────────────────────────────────────────────
class NetSpeedApp:
    def __init__(self):
        self.cfg        = load_config()
        self._alive     = True
        self._prev_io   = None
        self._prev_time = None
        self._drag_x    = self._drag_y = 0

        self.root = tk.Tk()
        # Prevent any close event from killing the app
        self.root.protocol("WM_DELETE_WINDOW", lambda: None)
        self._build_window()
        self._apply_config()
        self._position_taskbar()
        self._reset_counters()
        self._tick()
        # Watchdog: if mainloop ever hangs, restart after 10s of silence
        self._last_tick = time.time()
        self._start_watchdog()
        self.root.mainloop()

    # ── window setup ────────────────────────────────────────────────────────
    def _build_window(self):
        r = self.root
        r.overrideredirect(True)
        r.attributes("-topmost", True)
        r.attributes("-toolwindow", True)

        self.menu = tk.Menu(r, tearoff=0)
        self.menu.add_command(label="⚙  Settings", command=self._open_settings)
        self.menu.add_separator()
        self.menu.add_command(label="✕  Exit",     command=self._quit)

        self.lbl = tk.Label(r, text="▲  0.00 KB/s\n▼  0.00 KB/s",
                            justify="left", padx=6, pady=2)
        self.lbl.pack()
        self.lbl.bind("<ButtonPress-1>",   self._drag_start)
        self.lbl.bind("<B1-Motion>",       self._drag_move)
        self.lbl.bind("<ButtonRelease-1>", self._drag_end)
        self.lbl.bind("<Button-3>",        self._show_menu)
        r.bind("<Button-3>",               self._show_menu)

    def _apply_config(self):
        c  = self.cfg
        wt = "bold" if c["font_bold"] else "normal"
        f  = tkfont.Font(family=c["font_family"], size=c["font_size"], weight=wt)
        self.lbl.config(font=f, fg=c["text_color"], bg=c["bg_color"])
        self.root.config(bg=c["bg_color"])
        self.root.attributes("-alpha", c["opacity"])

    def _position_taskbar(self):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w  = self.root.winfo_reqwidth()
        h  = self.root.winfo_reqheight()
        x  = self.cfg["pos_x"] if self.cfg["pos_x"] != -1 else sw - w - 10
        y  = self.cfg["pos_y"] if self.cfg["pos_y"] != -1 else sh - h - 44
        self.root.geometry(f"+{x}+{y}")

    # ── drag ────────────────────────────────────────────────────────────────
    def _drag_start(self, e):
        self._drag_x = e.x_root - self.root.winfo_x()
        self._drag_y = e.y_root - self.root.winfo_y()

    def _drag_move(self, e):
        self.root.geometry(f"+{e.x_root - self._drag_x}+{e.y_root - self._drag_y}")

    def _drag_end(self, e):
        self.cfg["pos_x"] = self.root.winfo_x()
        self.cfg["pos_y"] = self.root.winfo_y()
        save_config(self.cfg)

    # ── menu ────────────────────────────────────────────────────────────────
    def _show_menu(self, e):
        try:
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()

    def _open_settings(self):
        def on_save(new_cfg):
            self.cfg = new_cfg
            save_config(self.cfg)
            self._apply_config()
        SettingsWindow(self.root, self.cfg, on_save)

    # ── speed update ────────────────────────────────────────────────────────
    def _reset_counters(self):
        """Safely reset network counters (handles interface changes)."""
        try:
            self._prev_io   = psutil.net_io_counters()
            self._prev_time = time.time()
        except Exception:
            self._prev_io   = None
            self._prev_time = time.time()

    def _tick(self):
        if not self._alive:
            return
        try:
            self._last_tick = time.time()
            now = time.time()
            cur = psutil.net_io_counters()

            if self._prev_io is None:
                self._prev_io   = cur
                self._prev_time = now
            else:
                elapsed = now - self._prev_time
                if elapsed > 0:
                    up = (cur.bytes_sent - self._prev_io.bytes_sent) / elapsed
                    dn = (cur.bytes_recv - self._prev_io.bytes_recv) / elapsed
                    # Guard against counter resets (interface restart gives negative)
                    if up < 0 or dn < 0:
                        up = dn = 0
                    unit = self.cfg.get("unit", "auto")
                    self.lbl.config(text=f"▲  {fmt(up, unit)}\n▼  {fmt(dn, unit)}")
                self._prev_io   = cur
                self._prev_time = now
        except Exception:
            # Network interface may have changed — reset and keep going
            self._reset_counters()
            self.lbl.config(text="▲  -- KB/s\n▼  -- KB/s")

        interval = self.cfg.get("update_interval", 1000)
        self.root.after(interval, self._tick)

    # ── watchdog ─────────────────────────────────────────────────────────────
    def _start_watchdog(self):
        """Background thread: if _tick stops updating for >15s, restart app."""
        def watch():
            time.sleep(15)
            while self._alive:
                if time.time() - self._last_tick > 15:
                    save_config(self.cfg)
                    subprocess.Popen([_exe_path()])
                    os._exit(0)
                time.sleep(5)
        t = threading.Thread(target=watch, daemon=True)
        t.start()

    # ── quit ────────────────────────────────────────────────────────────────
    def _quit(self):
        self._alive = False
        save_config(self.cfg)
        self.root.destroy()
        os._exit(0)


# ── Entry point with outer crash-restart loop ─────────────────────────────────
def main():
    while True:
        try:
            NetSpeedApp()
            break          # clean exit via _quit()
        except Exception:
            # Log crash and restart after 2 seconds
            try:
                log = os.path.join(BASE_DIR, "netspeed_crash.log")
                with open(log, "a") as f:
                    f.write(f"\n--- {time.strftime('%Y-%m-%d %H:%M:%S')} ---\n")
                    traceback.print_exc(file=f)
            except Exception:
                pass
            time.sleep(2)   # brief pause before restart

if __name__ == "__main__":
    main()
