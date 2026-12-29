"""
============================================================
<<<<<<< Updated upstream
 AVIZOR CLEANER PRO v2.0 - GUI EDITION
============================================================
Aplicación de escritorio estilo Windows para mantenimiento.

INSTALACIÓN (una sola vez):
    pip install customtkinter psutil requests speedtest-cli

EJECUCIÓN:
    python avizor_cleaner.py

Requiere Windows 10/11 para funcionalidad completa.
Algunas acciones (SFC, DISM, telemetría, RAM real) requieren
ejecutar como Administrador. Si no lo estás, la app te lo dirá.
"""

import os
import re
import sys
import json
import time
import socket
import platform
import tempfile
import subprocess
import threading
import ctypes
import shutil
=======
 AVIZOR CLEANER PRO v2.4
============================================================
INSTALACIÓN:
    pip install customtkinter psutil requests speedtest-cli

EJECUCIÓN:
    python app.py   (pide UAC al arrancar)

NOVEDADES v2.4:
 • Monitor en vivo (CPU por núcleo, RAM, disco I/O, red, temps)
 • Diagnóstico (errores Windows 7 días + gestión de servicios)
 • Presets 1-click: Gaming / Trabajo / Batería
 • Reporte HTML con estilo dark
 • Migración automática del schema AI antiguo
 • Punto de restauración / Top archivos grandes / GameDVR / Windows Update
 • Reconstruir caché fuentes+iconos / Matar árbol de procesos
"""

import os, re, sys, json, time, socket, platform, tempfile
import subprocess, threading, ctypes
import tkinter as tk
>>>>>>> Stashed changes
from datetime import datetime
from tkinter import simpledialog, messagebox

import psutil

try:
    import customtkinter as ctk
except ImportError:
<<<<<<< Updated upstream
    print("Falta 'customtkinter'. Instala con:")
    print("    pip install customtkinter")
=======
    print("Falta 'customtkinter'. Instala:")
    print("    pip install customtkinter psutil requests speedtest-cli")
>>>>>>> Stashed changes
    sys.exit(1)

try:
    import requests
except ImportError:
    requests = None
<<<<<<< Updated upstream


# =========================================================
# CONSTANTES
# =========================================================
CREATE_NO_WINDOW      = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
GUID_RE               = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)
ULTIMATE_PERF_GUID    = "e9a42b02-d5df-448d-aa00-03f14749eb61"
PROCESS_TRIM_ACCESS   = 0x0400 | 0x0100
SE_PRIVILEGE_ENABLED  = 0x00000002
TOKEN_ADJUST_PRIVILEGES = 0x0020
TOKEN_QUERY           = 0x0008
SYSTEM_MEMORY_LIST_INFO   = 80
MEMORY_PURGE_STANDBY_LIST = 4


# =========================================================
# UTILIDADES DEL SISTEMA
# =========================================================
=======


# =========================================================
# PALETA
# =========================================================
COLORS = {
    "bg":       "#070b14", "sidebar":  "#0a0f1c",
    "card":     "#0f1625", "card2":    "#141d30",
    "border":   "#1c2942", "text":     "#e6edf3",
    "text_dim": "#8b95a5", "cyan":     "#00e5ff",
    "magenta":  "#ff2d95", "green":    "#00ff88",
    "purple":   "#a855f7", "yellow":   "#ffe600",
    "blue":     "#00bfff", "red":      "#ff4d6d",
    "orange":   "#ff9500",
}

CREATE_NO_WINDOW         = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
GUID_RE                  = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
ULTIMATE_PERF_GUID       = "e9a42b02-d5df-448d-aa00-03f14749eb61"
PROCESS_TRIM_ACCESS      = 0x0400 | 0x0100
SE_PRIVILEGE_ENABLED     = 0x00000002
TOKEN_ADJUST_PRIVILEGES  = 0x0020
TOKEN_QUERY              = 0x0008
SYSTEM_MEMORY_LIST_INFO  = 80
MEMORY_PURGE_STANDBY_LIST = 4


# =========================================================
# ADMIN + RUTA APP
# =========================================================
>>>>>>> Stashed changes
def is_admin():
    if os.name != "nt":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def resolve_app_dir():
    if getattr(sys, "frozen", False):
        base = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    try:
        os.makedirs(base, exist_ok=True)
        probe = os.path.join(base, ".avizor_probe")
        with open(probe, "w") as f:
            f.write("1")
        os.remove(probe)
        return base
    except Exception:
<<<<<<< Updated upstream
        fallback = os.path.join(
            os.environ.get("LOCALAPPDATA", tempfile.gettempdir()), "AvizorCleaner"
        )
        os.makedirs(fallback, exist_ok=True)
        return fallback


APP_DIR      = resolve_app_dir()
REPORTS_DIR  = os.path.join(APP_DIR, "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)


def run_hidden(args, timeout=30, shell=False):
    kwargs = {
        "args": args, "capture_output": True, "timeout": timeout,
        "shell": shell, "stdin": subprocess.DEVNULL,
    }
=======
        fb = os.path.join(os.environ.get("LOCALAPPDATA", tempfile.gettempdir()),
                          "AvizorCleaner")
        os.makedirs(fb, exist_ok=True)
        return fb


APP_DIR          = resolve_app_dir()
REPORTS_DIR      = os.path.join(APP_DIR, "reports")
AI_CONFIG_FILE   = os.path.join(APP_DIR, "ai_providers.json")
os.makedirs(REPORTS_DIR, exist_ok=True)


def request_admin_elevation():
    if os.name != "nt" or is_admin():
        return False
    try:
        if getattr(sys, "frozen", False):
            exe  = sys.executable
            args = " ".join(f'"{a}"' for a in sys.argv[1:])
        else:
            exe  = sys.executable
            args = " ".join(f'"{a}"' for a in sys.argv)
        ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, args, APP_DIR, 1)
        try:
            return int(ret) > 32
        except (TypeError, ValueError):
            return False
    except Exception:
        return False


def run_hidden(args, timeout=30, shell=False):
    kw = {"args": args, "capture_output": True, "timeout": timeout,
          "shell": shell, "stdin": subprocess.DEVNULL}
>>>>>>> Stashed changes
    if os.name == "nt":
        kw["creationflags"] = CREATE_NO_WINDOW
        kw["encoding"] = "oem"
        kw["errors"] = "replace"
    else:
<<<<<<< Updated upstream
        kwargs["text"] = True
    try:
        res = subprocess.run(**kwargs)
        return res.returncode, (res.stdout or "").strip(), (res.stderr or "").strip()
=======
        kw["text"] = True
    try:
        r = subprocess.run(**kw)
        return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()
>>>>>>> Stashed changes
    except subprocess.TimeoutExpired:
        return -1, "", "Timeout."
    except Exception as e:
        return -1, "", str(e)


# =========================================================
<<<<<<< Updated upstream
# INFO DEL SISTEMA & SALUD
=======
# SYSTEM INFO
>>>>>>> Stashed changes
# =========================================================
class SystemInfo:
    @staticmethod
    def get_info():
        vm   = psutil.virtual_memory()
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        return {
<<<<<<< Updated upstream
            "hostname":     platform.node(),
            "os":           f"{platform.system()} {platform.release()}",
            "cpu_usage":    psutil.cpu_percent(interval=0.2),
            "cpu_cores":    psutil.cpu_count(logical=True),
            "ram_usage":    vm.percent,
            "ram_total_gb": round(vm.total / (1024**3), 2),
            "ram_free_gb":  round(vm.available / (1024**3), 2),
            "disk_usage":   disk.percent,
            "disk_total_gb":round(disk.total / (1024**3), 2),
            "disk_free_gb": round(disk.free / (1024**3), 2),
            "is_admin":     is_admin(),
            "timestamp":    datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
=======
            "hostname":      platform.node(),
            "os":            f"{platform.system()} {platform.release()}",
            "cpu_usage":     psutil.cpu_percent(interval=0.2),
            "cpu_cores":     psutil.cpu_count(logical=True),
            "ram_usage":     vm.percent,
            "ram_total_gb":  round(vm.total / (1024**3), 2),
            "ram_free_gb":   round(vm.available / (1024**3), 2),
            "disk_usage":    disk.percent,
            "disk_total_gb": round(disk.total / (1024**3), 2),
            "disk_free_gb":  round(disk.free / (1024**3), 2),
            "is_admin":      is_admin(),
            "timestamp":     datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
>>>>>>> Stashed changes
        }


class HealthAnalyzer:
    @staticmethod
    def calculate(info):
<<<<<<< Updated upstream
        cpu_score  = max(0, 25 - int(info["cpu_usage"] / 4))
        ram_score  = max(0, 25 - int(info["ram_usage"] / 4))
        disk_score = max(0, 20 - int(info["disk_usage"] / 5))
        score = int(((cpu_score + ram_score + disk_score) / 70) * 100)
        if score > 80:
            return {"score": score, "status": "Excelente", "color": "#22c55e"}
        if score > 60:
            return {"score": score, "status": "Bueno", "color": "#f59e0b"}
        return {"score": score, "status": "Atención requerida", "color": "#ef4444"}
=======
        cpu_s  = max(0, 25 - int(info["cpu_usage"] / 4))
        ram_s  = max(0, 25 - int(info["ram_usage"] / 4))
        disk_s = max(0, 20 - int(info["disk_usage"] / 5))
        score  = int(((cpu_s + ram_s + disk_s) / 70) * 100)
        if score > 80:
            return {"score": score, "status": "Excelente", "color": COLORS["green"]}
        if score > 60:
            return {"score": score, "status": "Bueno", "color": COLORS["yellow"]}
        return {"score": score, "status": "Atención", "color": COLORS["red"]}
>>>>>>> Stashed changes


# =========================================================
# LIMPIEZA
# =========================================================
class Cleaner:
    @staticmethod
<<<<<<< Updated upstream
    def _delete_folder_contents(folder_path):
        if not os.path.exists(folder_path):
            return 0
        removed = 0
        try:
            walker = os.walk(folder_path)
        except Exception:
            return 0
        for root, _, files in walker:
            for f in files:
                try:
                    os.remove(os.path.join(root, f))
                    removed += 1
                except Exception:
                    pass
        return removed

    @staticmethod
    def clean_temp():
        return Cleaner._delete_folder_contents(tempfile.gettempdir())

    @staticmethod
    def scan_temp():
        temp_dir = tempfile.gettempdir()
        total, count = 0, 0
        for root, _, files in os.walk(temp_dir):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                    count += 1
                except Exception:
                    pass
        return {"files": count, "size_mb": round(total / (1024 * 1024), 2)}

    @staticmethod
    def clean_recycle_bin():
        if os.name != "nt":
            return "Solo Windows."
        try:
            ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 7)
            return "Papelera vaciada."
        except Exception as e:
            return f"Error: {e}"
=======
    def _del(p):
        if not os.path.exists(p): return 0
        n = 0
        for r, _, fs in os.walk(p):
            for f in fs:
                try: os.remove(os.path.join(r, f)); n += 1
                except Exception: pass
        return n

    @staticmethod
    def clean_temp(): return Cleaner._del(tempfile.gettempdir())

    @staticmethod
    def scan_temp():
        t, c = 0, 0
        for r, _, fs in os.walk(tempfile.gettempdir()):
            for f in fs:
                try: t += os.path.getsize(os.path.join(r, f)); c += 1
                except Exception: pass
        return {"files": c, "size_mb": round(t/(1024*1024), 2)}

    @staticmethod
    def clean_recycle():
        if os.name != "nt": return "Solo Windows."
        try:
            ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 7)
            return "Papelera vaciada."
        except Exception as e: return f"Error: {e}"
>>>>>>> Stashed changes

    @staticmethod
    def clean_prefetch():
        return Cleaner._del(r"C:\Windows\Prefetch") if os.name == "nt" else 0

    @staticmethod
    def clean_logs():
<<<<<<< Updated upstream
        if os.name != "nt":
            return 0
        removed = 0
        for p in [r"C:\Windows\Logs", r"C:\Windows\Temp"]:
            removed += Cleaner._delete_folder_contents(p)
        return removed

    @staticmethod
    def clean_browser_cache():
        local = os.environ.get("LOCALAPPDATA", "")
        if not local:
            return 0
=======
        if os.name != "nt": return 0
        return sum(Cleaner._del(p) for p in [r"C:\Windows\Logs", r"C:\Windows\Temp"])

    @staticmethod
    def clean_browsers():
        local = os.environ.get("LOCALAPPDATA", "")
        if not local: return 0
>>>>>>> Stashed changes
        targets = [
            os.path.join(local, r"Google\Chrome\User Data\Default\Cache"),
            os.path.join(local, r"Microsoft\Edge\User Data\Default\Cache"),
            os.path.join(local, r"Mozilla\Firefox\Profiles"),
        ]
<<<<<<< Updated upstream
        removed = 0
        for t in targets:
            if "Firefox" in t and os.path.exists(t):
                for prof in os.listdir(t):
                    removed += Cleaner._delete_folder_contents(
                        os.path.join(t, prof, "cache2"))
            else:
                removed += Cleaner._delete_folder_contents(t)
        return removed
=======
        n = 0
        for t in targets:
            if "Firefox" in t and os.path.exists(t):
                for prof in os.listdir(t):
                    n += Cleaner._del(os.path.join(t, prof, "cache2"))
            else:
                n += Cleaner._del(t)
        return n
>>>>>>> Stashed changes

    @staticmethod
    def clean_old_downloads(days=30):
        dl = os.path.join(os.path.expanduser("~"), "Downloads")
<<<<<<< Updated upstream
        if not os.path.exists(dl):
            return 0, 0.0
        cutoff = time.time() - days * 86400
        exts = {".exe", ".msi", ".iso", ".zip", ".rar", ".tar", ".gz"}
        removed, freed = 0, 0
        for f in os.listdir(dl):
            path = os.path.join(dl, f)
            try:
                if not os.path.isfile(path):
                    continue
                if (os.path.splitext(f)[1].lower() in exts
                        and os.path.getmtime(path) < cutoff):
                    sz = os.path.getsize(path)
                    os.remove(path)
                    freed += sz
                    removed += 1
            except Exception:
                pass
        return removed, round(freed / (1024 * 1024), 2)
=======
        if not os.path.exists(dl): return 0, 0.0
        cutoff = time.time() - days*86400
        exts = {".exe",".msi",".iso",".zip",".rar",".tar",".gz"}
        n, freed = 0, 0
        for f in os.listdir(dl):
            p = os.path.join(dl, f)
            try:
                if not os.path.isfile(p): continue
                if os.path.splitext(f)[1].lower() in exts and os.path.getmtime(p) < cutoff:
                    sz = os.path.getsize(p); os.remove(p); freed += sz; n += 1
            except Exception: pass
        return n, round(freed/(1024*1024), 2)
>>>>>>> Stashed changes


class DeepCleaner:
    @staticmethod
<<<<<<< Updated upstream
    def clean_directx_shaders():
        local = os.environ.get("LOCALAPPDATA", "")
        return Cleaner._delete_folder_contents(
            os.path.join(local, "D3DSCache")) if local else 0

    @staticmethod
    def clean_crash_dumps():
        if os.name != "nt":
            return 0
        removed = Cleaner._delete_folder_contents(r"C:\Windows\Minidump")
        mem = r"C:\Windows\MEMORY.DMP"
        if os.path.exists(mem):
            try:
                os.remove(mem)
                removed += 1
            except Exception:
                pass
        return removed

    @staticmethod
    def clean_windows_update():
        if os.name != "nt":
            return False, "Solo Windows."
        if not is_admin():
            return False, "Requiere Administrador."
        code, out, err = run_hidden(
            ["dism.exe", "/online", "/cleanup-image",
             "/startcomponentcleanup", "/resetbase"], timeout=1800)
        if code == 0:
            return True, "Actualizaciones obsoletas eliminadas."
        return False, f"Error: {err or out or code}"
=======
    def clean_shaders():
        local = os.environ.get("LOCALAPPDATA", "")
        return Cleaner._del(os.path.join(local, "D3DSCache")) if local else 0

    @staticmethod
    def clean_dumps():
        if os.name != "nt": return 0
        n = Cleaner._del(r"C:\Windows\Minidump")
        m = r"C:\Windows\MEMORY.DMP"
        if os.path.exists(m):
            try: os.remove(m); n += 1
            except Exception: pass
        return n

    @staticmethod
    def clean_windows_update():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        code, out, err = run_hidden(["dism.exe","/online","/cleanup-image",
                                     "/startcomponentcleanup","/resetbase"], timeout=1800)
        return (True, "OK.") if code == 0 else (False, f"Error: {err or out or code}")
>>>>>>> Stashed changes


# =========================================================
# REPARACIÓN
# =========================================================
class RepairManager:
    @staticmethod
    def run_sfc():
<<<<<<< Updated upstream
        if os.name != "nt":
            return "Solo Windows."
        if not is_admin():
            return "Requiere Administrador."
        code, out, err = run_hidden(["sfc", "/scannow"], timeout=1800)
        return "SFC completado." if code == 0 else f"SFC con observaciones: {err or out}"

    @staticmethod
    def run_dism_restore():
        if os.name != "nt":
            return "Solo Windows."
        if not is_admin():
            return "Requiere Administrador."
        code, out, err = run_hidden(
            ["DISM", "/Online", "/Cleanup-Image", "/RestoreHealth"], timeout=1800)
=======
        if os.name != "nt": return "Solo Windows."
        if not is_admin(): return "Requiere Administrador."
        code, out, err = run_hidden(["sfc","/scannow"], timeout=1800)
        return "SFC OK." if code == 0 else f"SFC con obs.: {err or out}"

    @staticmethod
    def run_dism():
        if os.name != "nt": return "Solo Windows."
        if not is_admin(): return "Requiere Administrador."
        code, out, err = run_hidden(["DISM","/Online","/Cleanup-Image","/RestoreHealth"], timeout=1800)
>>>>>>> Stashed changes
        return "Imagen reparada." if code == 0 else f"Error: {err or out}"

    @staticmethod
    def check_smart():
<<<<<<< Updated upstream
        if os.name != "nt":
            return []
        cmd = ("Get-PhysicalDisk | Select-Object FriendlyName, MediaType,"
               "HealthStatus, OperationalStatus | ConvertTo-Json")
        code, out, _ = run_hidden(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd],
            timeout=25)
        if code != 0 or not out:
            return []
=======
        if os.name != "nt": return []
        cmd = ("Get-PhysicalDisk | Select-Object FriendlyName,MediaType,"
               "HealthStatus,OperationalStatus | ConvertTo-Json")
        code, out, _ = run_hidden(["powershell","-NoProfile","-NonInteractive","-Command",cmd], timeout=25)
        if code != 0 or not out: return []
>>>>>>> Stashed changes
        try:
            d = json.loads(out)
            return [d] if isinstance(d, dict) else d
        except Exception: return []


# =========================================================
# RENDIMIENTO
# =========================================================
class PerformanceTweaks:
    @staticmethod
<<<<<<< Updated upstream
    def enable_ultimate_performance():
        if os.name != "nt":
            return False, "Solo Windows."
        if not is_admin():
            return False, "Requiere Administrador."
        run_hidden(["powercfg", "-duplicatescheme", ULTIMATE_PERF_GUID])
        code, out, err = run_hidden(["powercfg", "/list"])
        guid = None
        if code == 0 and out:
            for line in out.splitlines():
                if GUID_RE.search(line) and (
                        "ultimate" in line.lower()
                        or "máximo" in line.lower()
                        or "maximo" in line.lower()):
                    guid = GUID_RE.search(line).group(0)
                    break
        guid = guid or ULTIMATE_PERF_GUID
        sc, _o, se = run_hidden(["powercfg", "/setactive", guid])
        if sc == 0:
            return True, "Plan 'Máximo Rendimiento' activado."
        return False, se or err or "No se pudo activar el plan."

    @staticmethod
    def run_trim_ssd():
        if os.name != "nt":
            return False, "Solo Windows."
        if not is_admin():
            return False, "Requiere Administrador."
        code, out, err = run_hidden(["defrag", "C:", "/O"], timeout=600)
        return (True, "TRIM completado.") if code == 0 else (False, err or out or f"Código {code}")

    @staticmethod
    def optimize_tcp():
        if os.name != "nt":
            return False, "Solo Windows."
        if not is_admin():
            return False, "Requiere Administrador."
        code, out, err = run_hidden(
            ["netsh", "int", "tcp", "set", "global", "autotuninglevel=normal"])
        return (True, "TCP Auto-Tuning configurado.") if code == 0 else (False, err or out)

    @staticmethod
    def disable_telemetry():
        if os.name != "nt":
            return False, "Solo Windows."
        if not is_admin():
            return False, "Requiere Administrador."
        failed = []
        for s in ["DiagTrack", "dmwappushservice"]:
            run_hidden(["sc", "stop", s])
            code, _o, err = run_hidden(["sc", "config", s, "start=", "disabled"])
            if code != 0:
                failed.append(s)
        if failed:
            return False, "No se pudieron desactivar: " + ", ".join(failed)
=======
    def enable_ultimate():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        run_hidden(["powercfg","-duplicatescheme",ULTIMATE_PERF_GUID])
        code, out, err = run_hidden(["powercfg","/list"])
        guid = None
        if code == 0 and out:
            for line in out.splitlines():
                if GUID_RE.search(line) and ("ultimate" in line.lower()
                        or "máximo" in line.lower() or "maximo" in line.lower()):
                    guid = GUID_RE.search(line).group(0); break
        guid = guid or ULTIMATE_PERF_GUID
        sc, _o, se = run_hidden(["powercfg","/setactive",guid])
        return (True, "Plan Máximo Rendimiento activado.") if sc == 0 else (False, se or err or "Fallo.")

    @staticmethod
    def run_trim():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        code, out, err = run_hidden(["defrag","C:","/O"], timeout=600)
        return (True, "TRIM OK.") if code == 0 else (False, err or out or f"Código {code}")

    @staticmethod
    def optimize_tcp():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        code, out, err = run_hidden(["netsh","int","tcp","set","global","autotuninglevel=normal"])
        return (True, "TCP OK.") if code == 0 else (False, err or out)

    @staticmethod
    def disable_telemetry():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        fail = []
        for s in ["DiagTrack","dmwappushservice"]:
            run_hidden(["sc","stop",s])
            c, _o, e = run_hidden(["sc","config",s,"start=","disabled"])
            if c != 0: fail.append(s)
        if fail: return False, "No se pudo: " + ", ".join(fail)
>>>>>>> Stashed changes
        return True, "Telemetría desactivada."


# =========================================================
<<<<<<< Updated upstream
# PROGRAMAS E INICIO
=======
# PROGRAMAS
>>>>>>> Stashed changes
# =========================================================
class AppManager:
    @staticmethod
    def get_installed():
        if os.name != "nt": return []
        import winreg
<<<<<<< Updated upstream
        results = []
=======
        res = []
>>>>>>> Stashed changes
        paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
        for root, p in paths:
            try:
<<<<<<< Updated upstream
                with winreg.OpenKey(root, p, 0, winreg.KEY_READ) as key:
                    for i in range(winreg.QueryInfoKey(key)[0]):
                        try:
                            sub = winreg.EnumKey(key, i)
                            with winreg.OpenKey(key, sub, 0, winreg.KEY_READ) as sk:
                                name, _ = winreg.QueryValueEx(sk, "DisplayName")
                                cmd, _ = winreg.QueryValueEx(sk, "UninstallString")
                                if name and cmd:
                                    results.append({"name": name, "cmd": cmd})
                        except Exception:
                            continue
            except Exception:
                continue
        uniq = {a["name"]: a for a in results}
        return sorted(uniq.values(), key=lambda x: x["name"].lower())

    @staticmethod
    def get_startup_apps():
        if os.name != "nt":
            return []
        import winreg
        results = []
=======
                with winreg.OpenKey(root, p, 0, winreg.KEY_READ) as k:
                    for i in range(winreg.QueryInfoKey(k)[0]):
                        try:
                            sub = winreg.EnumKey(k, i)
                            with winreg.OpenKey(k, sub, 0, winreg.KEY_READ) as sk:
                                name, _ = winreg.QueryValueEx(sk, "DisplayName")
                                cmd, _  = winreg.QueryValueEx(sk, "UninstallString")
                                if name and cmd: res.append({"name": name, "cmd": cmd})
                        except Exception: continue
            except Exception: continue
        uniq = {a["name"]: a for a in res}
        return sorted(uniq.values(), key=lambda x: x["name"].lower())

    @staticmethod
    def get_startup():
        if os.name != "nt": return []
        import winreg
        res = []
>>>>>>> Stashed changes
        keys = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", "Usuario"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run", "Sistema"),
        ]
<<<<<<< Updated upstream
        for root, subkey, scope in keys:
            try:
                with winreg.OpenKey(root, subkey, 0, winreg.KEY_READ) as key:
                    for i in range(winreg.QueryInfoKey(key)[1]):
                        try:
                            name, val, _ = winreg.EnumValue(key, i)
                            results.append({"name": name, "cmd": str(val), "scope": scope})
                        except Exception:
                            continue
            except Exception:
                continue
        return results

    @staticmethod
    def remove_startup(name, scope="Usuario"):
        if os.name != "nt":
            return False, "Solo Windows."
        import winreg
        root = winreg.HKEY_CURRENT_USER if scope == "Usuario" else winreg.HKEY_LOCAL_MACHINE
        if scope != "Usuario" and not is_admin():
            return False, "Requiere Administrador para el ámbito Sistema."
        try:
            with winreg.OpenKey(root, r"Software\Microsoft\Windows\CurrentVersion\Run",
                                0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, name)
            return True, f"'{name}' eliminado del arranque."
        except Exception as e:
            return False, str(e)

    @staticmethod
    def uninstall(cmd):
        try:
            kwargs = {"shell": True, "stdin": subprocess.DEVNULL}
            if os.name == "nt":
                kwargs["creationflags"] = CREATE_NO_WINDOW
            subprocess.Popen(cmd, **kwargs)
            return True, "Desinstalador iniciado."
        except Exception as e:
            return False, str(e)


# =========================================================
# RED
# =========================================================
class NetworkManager:
    _ip_cache = {"v": None, "t": 0}
=======
        for root, sub, scope in keys:
            try:
                with winreg.OpenKey(root, sub, 0, winreg.KEY_READ) as k:
                    for i in range(winreg.QueryInfoKey(k)[1]):
                        try:
                            n, v, _ = winreg.EnumValue(k, i)
                            res.append({"name": n, "cmd": str(v), "scope": scope})
                        except Exception: continue
            except Exception: continue
        return res

    @staticmethod
    def remove_startup(name, scope="Usuario"):
        if os.name != "nt": return False, "Solo Windows."
        import winreg
        root = winreg.HKEY_CURRENT_USER if scope == "Usuario" else winreg.HKEY_LOCAL_MACHINE
        if scope != "Usuario" and not is_admin(): return False, "Requiere Administrador."
        try:
            with winreg.OpenKey(root, r"Software\Microsoft\Windows\CurrentVersion\Run",
                                0, winreg.KEY_SET_VALUE) as k:
                winreg.DeleteValue(k, name)
            return True, f"'{name}' eliminado."
        except Exception as e: return False, str(e)
>>>>>>> Stashed changes

    @staticmethod
    def uninstall(cmd):
        try:
            kw = {"shell": True, "stdin": subprocess.DEVNULL}
            if os.name == "nt": kw["creationflags"] = CREATE_NO_WINDOW
            subprocess.Popen(cmd, **kw)
            return True, "Desinstalador iniciado."
        except Exception as e: return False, str(e)


# =========================================================
# RED
# =========================================================
class NetworkManager:
    _c = {"v": None, "t": 0}

    @staticmethod
    def local_ip():
        s = None
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(2)
            s.connect(("8.8.8.8", 80)); return s.getsockname()[0]
        except Exception: return "N/D"
        finally:
            if s:
<<<<<<< Updated upstream
                s.close()

    @staticmethod
    def get_public_ip():
        now = time.time()
        c = NetworkManager._ip_cache
        if c["v"] and now - c["t"] < 120:
            return c["v"]
        if requests is None:
            return "Falta requests"
        try:
            ip = requests.get("https://api.ipify.org", timeout=3).text.strip()
            NetworkManager._ip_cache = {"v": ip or "N/D", "t": now}
            return ip or "No disponible"
        except Exception:
            return "No disponible"
=======
                try: s.close()
                except Exception: pass

    @staticmethod
    def public_ip():
        now = time.time(); c = NetworkManager._c
        if c["v"] and now - c["t"] < 120: return c["v"]
        if requests is None: return "Falta requests"
        try:
            ip = requests.get("https://api.ipify.org", timeout=3).text.strip()
            NetworkManager._c = {"v": ip or "N/D", "t": now}
            return ip or "N/D"
        except Exception: return "N/D"
>>>>>>> Stashed changes

    @staticmethod
    def ping(host="8.8.8.8"):
        try:
<<<<<<< Updated upstream
            cmd = (["ping", "-n", "1", "-w", "2000", host]
                   if os.name == "nt" else ["ping", "-c", "1", host])
            start = time.time()
            code, _o, _e = run_hidden(cmd, timeout=6)
            return round((time.time() - start) * 1000, 2) if code == 0 else -1
        except Exception:
            return -1

    @staticmethod
    def speedtest():
        try:
            import speedtest
        except ImportError:
            return {"success": False, "error": "Instala: pip install speedtest-cli"}
        try:
            st = speedtest.Speedtest()
            st.get_best_server()
            return {
                "success": True,
                "download": round(st.download() / 1_000_000, 2),
                "upload": round(st.upload() / 1_000_000, 2),
                "ping": round(st.results.ping, 2),
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def flush_dns():
        cmd = ["ipconfig", "/flushdns"] if os.name == "nt" else ["resolvectl", "flush-caches"]
=======
            cmd = (["ping","-n","1","-w","2000",host] if os.name == "nt"
                   else ["ping","-c","1",host])
            st = time.time()
            code, _o, _e = run_hidden(cmd, timeout=6)
            return round((time.time()-st)*1000, 2) if code == 0 else -1
        except Exception: return -1

    @staticmethod
    def speedtest():
        try:
            import speedtest
        except ImportError: return {"success": False, "error": "Falta speedtest-cli"}
        try:
            st = speedtest.Speedtest(); st.get_best_server()
            return {"success": True,
                    "download": round(st.download()/1_000_000, 2),
                    "upload": round(st.upload()/1_000_000, 2),
                    "ping": round(st.results.ping, 2)}
        except Exception as e: return {"success": False, "error": str(e)}

    @staticmethod
    def flush_dns():
        cmd = ["ipconfig","/flushdns"] if os.name == "nt" else ["resolvectl","flush-caches"]
>>>>>>> Stashed changes
        code, _o, _e = run_hidden(cmd, timeout=15)
        return code == 0

    @staticmethod
    def set_fast_dns(adapter="Wi-Fi", primary="1.1.1.1", secondary="1.0.0.1"):
<<<<<<< Updated upstream
        if os.name != "nt":
            return False, "Solo Windows."
        if not is_admin():
            return False, "Requiere Administrador."
        iface = f"name={adapter}"
        c1, _o, e = run_hidden(
            ["netsh", "interface", "ip", "set", "dns", iface, "static", primary])
        run_hidden(
            ["netsh", "interface", "ip", "add", "dns", iface, secondary, "index=2"])
        run_hidden(["ipconfig", "/flushdns"])
        if c1 == 0:
            return True, f"DNS ajustados a {primary} y {secondary}."
        return False, e or "No se pudo cambiar el DNS. ¿Adaptador correcto?"


# =========================================================
# RAM - OPTIMIZACIÓN REAL
# =========================================================
class _LUID(ctypes.Structure):
    _fields_ = [("LowPart", ctypes.c_ulong), ("HighPart", ctypes.c_long)]

class _LUID_ATTR(ctypes.Structure):
    _fields_ = [("Luid", _LUID), ("Attributes", ctypes.c_ulong)]

class _TOKEN_PRIV(ctypes.Structure):
    _fields_ = [("PrivilegeCount", ctypes.c_ulong),
                ("Privileges", _LUID_ATTR * 1)]


def _enable_privilege(name):
    if os.name != "nt":
        return False
    try:
        advapi = ctypes.windll.advapi32
        kernel = ctypes.windll.kernel32
        token = ctypes.c_void_p()
        if not advapi.OpenProcessToken(
                kernel.GetCurrentProcess(),
                TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, ctypes.byref(token)):
            return False
        try:
            luid = _LUID()
            if not advapi.LookupPrivilegeValueW(None, name, ctypes.byref(luid)):
                return False
            tp = _TOKEN_PRIV()
            tp.PrivilegeCount = 1
            tp.Privileges[0].Luid = luid
            tp.Privileges[0].Attributes = SE_PRIVILEGE_ENABLED
            return bool(advapi.AdjustTokenPrivileges(
                token, False, ctypes.byref(tp), 0, None, None))
        finally:
            kernel.CloseHandle(token)
    except Exception:
        return False


def _purge_standby():
    if os.name != "nt" or not is_admin():
        return False
    if not _enable_privilege("SeProfileSingleProcessPrivilege"):
        return False
    try:
        cmd = ctypes.c_int(MEMORY_PURGE_STANDBY_LIST)
        return ctypes.windll.ntdll.NtSetSystemInformation(
            SYSTEM_MEMORY_LIST_INFO, ctypes.byref(cmd),
            ctypes.sizeof(cmd)) == 0
    except Exception:
        return False


def _clear_file_cache():
    if os.name != "nt" or not is_admin():
        return False
    if not _enable_privilege("SeIncreaseQuotaPrivilege"):
        return False
    try:
        invalid = ctypes.c_size_t(-1).value
        return bool(ctypes.windll.kernel32.SetSystemFileCacheSize(
            invalid, invalid, 0))
    except Exception:
        return False


def _empty_working_sets():
    if os.name != "nt":
        return 0
    try:
        op = ctypes.windll.kernel32.OpenProcess
        cl = ctypes.windll.kernel32.CloseHandle
        ew = ctypes.windll.psapi.EmptyWorkingSet
        op.restype = ctypes.c_void_p
        cl.argtypes = [ctypes.c_void_p]
        ew.argtypes = [ctypes.c_void_p]
    except Exception:
        return 0
    count = 0
    for p in psutil.process_iter(["pid"]):
        h = None
        try:
            pid = p.info["pid"]
            if not pid:
                continue
            h = op(PROCESS_TRIM_ACCESS, False, pid)
            if h:
                ew(h)
                count += 1
        except Exception:
            pass
        finally:
            if h:
                try:
                    cl(h)
                except Exception:
                    pass
    return count


def optimize_ram_real():
    result = {
        "before_gb": 0.0, "after_gb": 0.0, "freed_mb": 0.0,
        "trimmed": 0, "standby": False, "filecache": False,
        "needs_admin": not is_admin(),
    }
    if os.name != "nt":
        return result
    before = psutil.virtual_memory()
    result["before_gb"] = round(before.used / (1024**3), 2)

    result["trimmed"]   = _empty_working_sets()
    result["standby"]   = _purge_standby()
    result["filecache"] = _clear_file_cache()

    time.sleep(0.6)
    after = psutil.virtual_memory()
    result["after_gb"] = round(after.used / (1024**3), 2)
    result["freed_mb"] = round((before.used - after.used) / (1024 * 1024), 2)
    return result


# =========================================================
# REPORTES
=======
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        iface = f"name={adapter}"
        c, _o, e = run_hidden(["netsh","interface","ip","set","dns",iface,"static",primary])
        run_hidden(["netsh","interface","ip","add","dns",iface,secondary,"index=2"])
        run_hidden(["ipconfig","/flushdns"])
        return (True, f"DNS → {primary}, {secondary}.") if c == 0 else (False, e or "Fallo.")


# =========================================================
# RAM REAL
# =========================================================
class _LUID(ctypes.Structure):
    _fields_ = [("LowPart", ctypes.c_ulong), ("HighPart", ctypes.c_long)]

class _LUID_ATTR(ctypes.Structure):
    _fields_ = [("Luid", _LUID), ("Attributes", ctypes.c_ulong)]

class _TOKEN_PRIV(ctypes.Structure):
    _fields_ = [("PrivilegeCount", ctypes.c_ulong), ("Privileges", _LUID_ATTR * 1)]


def _enable_priv(name):
    if os.name != "nt": return False
    try:
        adv = ctypes.windll.advapi32; k32 = ctypes.windll.kernel32
        tok = ctypes.c_void_p()
        if not adv.OpenProcessToken(k32.GetCurrentProcess(),
                TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, ctypes.byref(tok)): return False
        try:
            luid = _LUID()
            if not adv.LookupPrivilegeValueW(None, name, ctypes.byref(luid)): return False
            tp = _TOKEN_PRIV(); tp.PrivilegeCount = 1
            tp.Privileges[0].Luid = luid; tp.Privileges[0].Attributes = SE_PRIVILEGE_ENABLED
            return bool(adv.AdjustTokenPrivileges(tok, False, ctypes.byref(tp), 0, None, None))
        finally: k32.CloseHandle(tok)
    except Exception: return False


def _purge_standby():
    if os.name != "nt" or not is_admin(): return False
    if not _enable_priv("SeProfileSingleProcessPrivilege"): return False
    try:
        cmd = ctypes.c_int(MEMORY_PURGE_STANDBY_LIST)
        return ctypes.windll.ntdll.NtSetSystemInformation(
            SYSTEM_MEMORY_LIST_INFO, ctypes.byref(cmd), ctypes.sizeof(cmd)) == 0
    except Exception: return False


def _clear_file_cache():
    if os.name != "nt" or not is_admin(): return False
    if not _enable_priv("SeIncreaseQuotaPrivilege"): return False
    try:
        invalid = ctypes.c_size_t(-1).value
        return bool(ctypes.windll.kernel32.SetSystemFileCacheSize(invalid, invalid, 0))
    except Exception: return False


def _empty_working_sets():
    if os.name != "nt": return 0
    try:
        op = ctypes.windll.kernel32.OpenProcess; cl = ctypes.windll.kernel32.CloseHandle
        ew = ctypes.windll.psapi.EmptyWorkingSet
        op.restype = ctypes.c_void_p; cl.argtypes = [ctypes.c_void_p]; ew.argtypes = [ctypes.c_void_p]
    except Exception: return 0
    n = 0
    for p in psutil.process_iter(["pid"]):
        h = None
        try:
            pid = p.info["pid"]
            if not pid: continue
            h = op(PROCESS_TRIM_ACCESS, False, pid)
            if h: ew(h); n += 1
        except Exception: pass
        finally:
            if h:
                try: cl(h)
                except Exception: pass
    return n


def optimize_ram_real():
    r = {"before_gb": 0.0, "after_gb": 0.0, "freed_mb": 0.0,
         "trimmed": 0, "standby": False, "filecache": False,
         "needs_admin": not is_admin()}
    if os.name != "nt": return r
    before = psutil.virtual_memory()
    r["before_gb"] = round(before.used / (1024**3), 2)
    r["trimmed"]   = _empty_working_sets()
    r["standby"]   = _purge_standby()
    r["filecache"] = _clear_file_cache()
    time.sleep(0.6)
    after = psutil.virtual_memory()
    r["after_gb"] = round(after.used / (1024**3), 2)
    r["freed_mb"] = round((before.used - after.used) / (1024 * 1024), 2)
    return r


# =========================================================
# REPORTE JSON
>>>>>>> Stashed changes
# =========================================================
class ReportGenerator:
    @staticmethod
    def generate():
        info = SystemInfo.get_info()
<<<<<<< Updated upstream
        report = {
            "generated_at": datetime.now().isoformat(),
            "system": info,
            "health": HealthAnalyzer.calculate(info),
            "temp_scan": Cleaner.scan_temp(),
            "network": {
                "local_ip": NetworkManager.get_local_ip(),
                "public_ip": NetworkManager.get_public_ip(),
                "ping_google": NetworkManager.ping("8.8.8.8"),
                "ping_cloudflare": NetworkManager.ping("1.1.1.1"),
            },
        }
        fname = os.path.join(REPORTS_DIR, f"report_{int(time.time())}.json")
        with open(fname, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4, ensure_ascii=False)
        return fname


# =========================================================
# AI HUB (Gemini)
# =========================================================
class AIHub:
    @staticmethod
    def test_gemini_key(key):
        if requests is None:
            return False, "Falta 'requests'."
        try:
            url = "https://generativelanguage.googleapis.com/v1beta/models"
            r = requests.get(url, params={"key": key}, timeout=10)
            if r.status_code == 400:
                return False, "API Key inválida (400)."
            if r.status_code == 403:
                return False, "Cuota bloqueada (403)."
            if r.status_code != 200:
                return False, f"Error servidor ({r.status_code})."
            data = r.json()
            models = [m["name"].replace("models/", "")
                      for m in data.get("models", [])
                      if "generateContent" in m.get("supportedGenerationMethods", [])]
            if not models:
                return False, "Sin modelos disponibles."
            selected = next((m for m in models if "flash" in m.lower()), models[0])
            return True, selected
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def diagnose(key, model, summary):
        if requests is None:
            return "Falta 'requests'."
        try:
            url = (f"https://generativelanguage.googleapis.com/v1beta/"
                   f"models/{model}:generateContent")
            prompt = (
                "Eres AvizorCleaner. Analiza estas métricas y entrega un dictamen "
                f"en 3 puntos (estado, cuello de botella, 2 recomendaciones):\n\n{summary}"
            )
            r = requests.post(url, params={"key": key},
                              json={"contents": [{"parts": [{"text": prompt}]}]},
                              timeout=15)
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            return f"Error: {r.status_code}"
        except Exception as e:
            return f"Error: {e}"
=======
        rep = {"generated_at": datetime.now().isoformat(), "system": info,
               "health": HealthAnalyzer.calculate(info), "temp_scan": Cleaner.scan_temp(),
               "network": {"local_ip": NetworkManager.local_ip(),
                           "public_ip": NetworkManager.public_ip(),
                           "ping_google": NetworkManager.ping("8.8.8.8"),
                           "ping_cloudflare": NetworkManager.ping("1.1.1.1")}}
        fn = os.path.join(REPORTS_DIR, f"report_{int(time.time())}.json")
        with open(fn, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=4, ensure_ascii=False)
        return fn


# =========================================================
# PROVEEDORES IA
# =========================================================
PROVIDER_PRESETS = {
    "gemini":     {"label": "Google Gemini",     "kind": "gemini",
                   "endpoint": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                   "model": "gemini-2.0-flash", "free": True},
    "openai":     {"label": "OpenAI (ChatGPT)",  "kind": "openai",
                   "endpoint": "https://api.openai.com/v1/chat/completions",
                   "model": "gpt-4o-mini", "free": False},
    "anthropic":  {"label": "Anthropic (Claude)", "kind": "anthropic",
                   "endpoint": "https://api.anthropic.com/v1/messages",
                   "model": "claude-3-5-haiku-latest", "free": False},
    "groq":       {"label": "Groq (gratis)",     "kind": "openai",
                   "endpoint": "https://api.groq.com/openai/v1/chat/completions",
                   "model": "llama-3.3-70b-versatile", "free": True},
    "openrouter": {"label": "OpenRouter",        "kind": "openai",
                   "endpoint": "https://openrouter.ai/api/v1/chat/completions",
                   "model": "meta-llama/llama-3.3-70b-instruct", "free": True},
    "mistral":    {"label": "Mistral AI",        "kind": "openai",
                   "endpoint": "https://api.mistral.ai/v1/chat/completions",
                   "model": "mistral-small-latest", "free": True},
    "deepseek":   {"label": "DeepSeek",          "kind": "openai",
                   "endpoint": "https://api.deepseek.com/v1/chat/completions",
                   "model": "deepseek-chat", "free": False},
    "ollama":     {"label": "Ollama (local)",    "kind": "ollama",
                   "endpoint": "http://localhost:11434/api/generate",
                   "model": "llama3.2", "free": True},
}


class AIStore:
    @staticmethod
    def load():
        if not os.path.exists(AI_CONFIG_FILE):
            return AIStore._seed()
        try:
            with open(AI_CONFIG_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            if not isinstance(d, dict):
                return AIStore._seed()

            # Migración schema viejo (lista) → nuevo (dict)
            if isinstance(d.get("providers"), list):
                new_p = {}
                for item in d["providers"]:
                    if not isinstance(item, dict): continue
                    name = (item.get("name") or "").lower()
                    if not name: continue
                    pid = name if name in PROVIDER_PRESETS else f"custom_{name}"
                    preset = PROVIDER_PRESETS.get(pid, {})
                    new_p[pid] = {
                        "label": item.get("name", pid),
                        "kind": "gemini" if "gemini" in name else "openai",
                        "endpoint": item.get("endpoint") or preset.get("endpoint", ""),
                        "model": item.get("detected_model") or item.get("model") or preset.get("model", ""),
                        "api_key": item.get("api_key", ""),
                        "last_test": None,
                    }
                for pid, p in PROVIDER_PRESETS.items():
                    new_p.setdefault(pid, {
                        "label": p["label"], "kind": p["kind"],
                        "endpoint": p["endpoint"], "model": p["model"],
                        "api_key": "", "last_test": None,
                    })
                d = {"active": None, "providers": new_p}
                AIStore.save(d)

            d.setdefault("active", None)
            d.setdefault("providers", {})
            return d
        except Exception:
            return AIStore._seed()

    @staticmethod
    def _seed():
        d = {"active": None, "providers": {}}
        for pid, p in PROVIDER_PRESETS.items():
            d["providers"][pid] = {
                "label": p["label"], "kind": p["kind"], "endpoint": p["endpoint"],
                "model": p["model"], "api_key": "", "last_test": None,
            }
        AIStore.save(d)
        return d

    @staticmethod
    def save(data):
        try:
            with open(AI_CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            return True
        except Exception: return False

    @staticmethod
    def get(pid):
        return AIStore.load()["providers"].get(pid, {})

    @staticmethod
    def update(pid, **kw):
        d = AIStore.load()
        d["providers"].setdefault(pid, {})
        d["providers"][pid].update(kw)
        AIStore.save(d)

    @staticmethod
    def remove(pid):
        d = AIStore.load()
        d["providers"].pop(pid, None)
        if d.get("active") == pid: d["active"] = None
        AIStore.save(d)

    @staticmethod
    def set_active(pid):
        d = AIStore.load(); d["active"] = pid; AIStore.save(d)

    @staticmethod
    def get_active():
        d = AIStore.load()
        pid = d.get("active")
        if pid and pid in d["providers"]:
            p = d["providers"][pid]
            if p.get("api_key") or p.get("kind") == "ollama":
                return pid, p
        return None, None


class AIClient:
    @staticmethod
    def test(kind, endpoint, api_key, model):
        if requests is None: return False, "Falta 'requests'."
        if not endpoint: return False, "Falta endpoint."
        if not model: return False, "Falta modelo."
        url = endpoint.replace("{model}", model) if "{model}" in endpoint else endpoint
        try:
            if kind == "gemini":
                r = requests.post(f"{url}?key={api_key}",
                    json={"contents": [{"parts": [{"text": "ping"}]}]}, timeout=15)
                if r.status_code == 200: return True, f"✓ '{model}' responde."
                return False, f"HTTP {r.status_code}: {r.text[:120]}"

            if kind == "anthropic":
                r = requests.post(url,
                    headers={"x-api-key": api_key, "anthropic-version": "2023-06-01",
                             "content-type": "application/json"},
                    json={"model": model, "max_tokens": 10,
                          "messages": [{"role": "user", "content": "ping"}]}, timeout=15)
                if r.status_code == 200: return True, f"✓ '{model}' responde."
                return False, f"HTTP {r.status_code}: {r.text[:120]}"

            if kind == "ollama":
                r = requests.post(url, json={"model": model, "prompt": "ping", "stream": False}, timeout=15)
                if r.status_code == 200: return True, f"✓ '{model}' (local) responde."
                return False, f"HTTP {r.status_code}: {r.text[:120]}"

            h = {"Content-Type": "application/json"}
            if api_key: h["Authorization"] = f"Bearer {api_key}"
            r = requests.post(url, headers=h,
                json={"model": model, "max_tokens": 10,
                      "messages": [{"role": "user", "content": "ping"}]}, timeout=15)
            if r.status_code == 200: return True, f"✓ '{model}' responde."
            return False, f"HTTP {r.status_code}: {r.text[:120]}"
        except requests.exceptions.Timeout: return False, "Timeout 15s."
        except requests.exceptions.ConnectionError: return False, "No se pudo conectar."
        except Exception as e: return False, f"Error: {e}"

    @staticmethod
    def diagnose(kind, endpoint, api_key, model, summary):
        if requests is None: return "Falta 'requests'."
        url = endpoint.replace("{model}", model) if "{model}" in endpoint else endpoint
        prompt = ("Eres el motor de diagnóstico de AvizorCleaner. Analiza estas "
                  f"métricas y entrega un dictamen breve (estado general, cuello de "
                  f"botella, 2 recomendaciones):\n\n{summary}")
        try:
            if kind == "gemini":
                r = requests.post(f"{url}?key={api_key}",
                    json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
                if r.status_code == 200:
                    return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                return f"Error {r.status_code}: {r.text[:150]}"

            if kind == "anthropic":
                r = requests.post(url,
                    headers={"x-api-key": api_key, "anthropic-version": "2023-06-01",
                             "content-type": "application/json"},
                    json={"model": model, "max_tokens": 500,
                          "messages": [{"role": "user", "content": prompt}]}, timeout=30)
                if r.status_code == 200:
                    return r.json()["content"][0]["text"].strip()
                return f"Error {r.status_code}: {r.text[:150]}"

            if kind == "ollama":
                r = requests.post(url, json={"model": model, "prompt": prompt, "stream": False}, timeout=60)
                if r.status_code == 200: return r.json().get("response", "").strip()
                return f"Error {r.status_code}: {r.text[:150]}"

            h = {"Content-Type": "application/json"}
            if api_key: h["Authorization"] = f"Bearer {api_key}"
            r = requests.post(url, headers=h,
                json={"model": model, "max_tokens": 500,
                      "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            if r.status_code == 200:
                return r.json()["choices"][0]["message"]["content"].strip()
            return f"Error {r.status_code}: {r.text[:150]}"
        except Exception as e: return f"Error: {e}"


# =========================================================
# v2.3 EXTRAS
# =========================================================
class RestorePoint:
    @staticmethod
    def create(description="AvizorCleaner-Manual"):
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        cmd = ("Enable-ComputerRestore -Drive 'C:\\'; "
               f"Checkpoint-Computer -Description '{description}' "
               "-RestorePointType 'MODIFY_SETTINGS'")
        code, out, err = run_hidden(
            ["powershell","-NoProfile","-NonInteractive","-Command",cmd], timeout=300)
        if code == 0: return True, "✓ Punto de restauración creado."
        return False, f"Error: {(err or out or f'Código {code}')[:200]}"


class BigFilesFinder:
    @staticmethod
    def find(limit=20, min_mb=100):
        home = os.path.expanduser("~")
        skip = {"AppData","node_modules",".git","__pycache__","venv","env",
                ".venv","site-packages",".cache"}
        results = []
        def scan(root):
            try:
                with os.scandir(root) as it:
                    for e in it:
                        try:
                            if e.is_dir(follow_symlinks=False):
                                if e.name in skip or e.name.startswith("."): continue
                                scan(e.path)
                            elif e.is_file(follow_symlinks=False):
                                sz = e.stat().st_size
                                if sz >= min_mb * 1024 * 1024:
                                    results.append((e.path, sz))
                        except (PermissionError, OSError): continue
            except (PermissionError, OSError): pass
        scan(home)
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:limit]


class GamingTweaks:
    @staticmethod
    def disable_gamedvr():
        if os.name != "nt": return False, "Solo Windows."
        import winreg
        try:
            changes = 0
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"System\GameConfigStore") as k:
                winreg.SetValueEx(k, "GameDVR_Enabled", 0, winreg.REG_DWORD, 0); changes += 1
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                                  r"Software\Microsoft\Windows\CurrentVersion\GameDVR") as k:
                winreg.SetValueEx(k, "AppCaptureEnabled", 0, winreg.REG_DWORD, 0); changes += 1
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                                  r"Software\Microsoft\GameBar") as k:
                winreg.SetValueEx(k, "AutoGameModeEnabled", 0, winreg.REG_DWORD, 0); changes += 1
            return True, f"GameDVR desactivado ({changes} ajustes). Cierra sesión."
        except Exception as e: return False, str(e)


class WindowsUpdateStatus:
    @staticmethod
    def get_status():
        if os.name != "nt": return "Solo Windows."
        cmd = ("$s = (New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher(); "
               "$r = $s.Search('IsInstalled=0'); $r.Updates.Count")
        code, out, err = run_hidden(
            ["powershell","-NoProfile","-NonInteractive","-Command",cmd], timeout=60)
        if code != 0:
            return f"Error: {(err or out or 'desconocido')[:120]}"
        try:
            n = int(out.strip())
            return "✓ Sistema actualizado" if n == 0 else f"⚠ {n} actualizaciones pendientes"
        except Exception: return f"Respuesta: {out[:100]}"


class CacheRebuilder:
    @staticmethod
    def rebuild_font_cache():
        if os.name != "nt": return False, "Solo Windows."
        run_hidden(["net","stop","FontCache"], timeout=20)
        local = os.environ.get("LOCALAPPDATA","")
        deleted = Cleaner._del(os.path.join(local, "FontCache")) if local else 0
        run_hidden(["net","start","FontCache"], timeout=20)
        return True, f"Caché fuentes reconstruida ({deleted} archivos)."

    @staticmethod
    def rebuild_icon_cache():
        if os.name != "nt": return False, "Solo Windows."
        local = os.environ.get("LOCALAPPDATA","")
        ed = os.path.join(local, "Microsoft","Windows","Explorer")
        deleted = 0
        if os.path.exists(ed):
            for f in os.listdir(ed):
                if "iconcache" in f.lower() or "thumbcache" in f.lower():
                    try: os.remove(os.path.join(ed, f)); deleted += 1
                    except Exception: pass
        run_hidden(["taskkill","/F","/IM","explorer.exe"], timeout=10)
        time.sleep(1)
        try: subprocess.Popen(["explorer.exe"], shell=False)
        except Exception: pass
        return True, f"Caché iconos reconstruida ({deleted} archivos)."


class ProcessKiller:
    @staticmethod
    def kill_tree(pid):
        if os.name != "nt":
            try:
                p = psutil.Process(pid)
                for c in p.children(recursive=True):
                    try: c.terminate()
                    except Exception: pass
                p.terminate()
                return True, f"PID {pid} y sus hijos terminados."
            except Exception as e: return False, str(e)
        code, out, err = run_hidden(["taskkill","/F","/T","/PID",str(pid)], timeout=15)
        if code == 0: return True, f"Árbol PID {pid} terminado."
        return False, err or out or f"Código {code}"


# =========================================================
# v2.4 EXTRAS: MONITOR, DIAGNÓSTICO, SERVICIOS, PRESETS, HTML
# =========================================================
class MonitorHelper:
    _last_net = None
    _last_disk = None
    _last_time = None

    @staticmethod
    def snapshot():
        now = time.time()
        dt = max((now - MonitorHelper._last_time) if MonitorHelper._last_time else 1.0, 0.1)

        net = psutil.net_io_counters()
        disk = None
        try: disk = psutil.disk_io_counters()
        except Exception: pass

        result = {
            "cpu_pcts": psutil.cpu_percent(interval=None, percpu=True),
            "mem": psutil.virtual_memory(),
            "swap": psutil.swap_memory(),
            "net_down_kbs": 0.0, "net_up_kbs": 0.0,
            "disk_read_mbs": 0.0, "disk_write_mbs": 0.0,
            "temps": {},
        }
        if MonitorHelper._last_net:
            result["net_down_kbs"] = (net.bytes_recv - MonitorHelper._last_net.bytes_recv) / dt / 1024
            result["net_up_kbs"]   = (net.bytes_sent - MonitorHelper._last_net.bytes_sent) / dt / 1024
        if MonitorHelper._last_disk and disk:
            result["disk_read_mbs"]  = (disk.read_bytes - MonitorHelper._last_disk.read_bytes)  / dt / (1024*1024)
            result["disk_write_mbs"] = (disk.write_bytes - MonitorHelper._last_disk.write_bytes) / dt / (1024*1024)

        try:
            t = psutil.sensors_temperatures()
            result["temps"] = t if t else {}
        except Exception: result["temps"] = {}

        MonitorHelper._last_net  = net
        MonitorHelper._last_disk = disk
        MonitorHelper._last_time = now
        return result


class EventLogAnalyzer:
    @staticmethod
    def get_errors(days=7, limit=20):
        if os.name != "nt": return "Solo Windows."
        cmd = (f"Get-WinEvent -FilterHashtable @{{LogName='System';Level=1,2;"
               f"StartTime=(Get-Date).AddDays(-{days})}} -MaxEvents {limit} "
               "-ErrorAction SilentlyContinue | Select-Object TimeCreated,ProviderName,"
               "Id,LevelDisplayName,Message | ConvertTo-Json -Depth 3")
        code, out, err = run_hidden(
            ["powershell","-NoProfile","-NonInteractive","-Command",cmd], timeout=45)
        if code != 0 or not out:
            return f"Sin errores recientes (o no se pudo consultar: {err[:100]})."
        try:
            data = json.loads(out)
            if isinstance(data, dict): data = [data]
        except Exception: return f"Respuesta inesperada: {out[:200]}"
        if not data: return "✓ Sin errores en el registro del sistema."
        lines = [f"⚠ {len(data)} errores recientes (últimos {days} días)", "-"*100]
        for ev in data[:limit]:
            ts  = str(ev.get("TimeCreated",""))[:19].replace("T"," ")
            src = str(ev.get("ProviderName","?"))[:28]
            lvl = str(ev.get("LevelDisplayName","?"))[:10]
            msg = str(ev.get("Message","")).splitlines()[0][:80]
            lines.append(f"{ts}  [{lvl:<10}] {src:<28} {msg}")
        return "\n".join(lines)


class ServiceManager:
    SAFE_SERVICES = {
        "DiagTrack":        "Telemetría",
        "dmwappushservice": "WAP Push (telemetría)",
        "SysMain":          "Superfetch / Prefetch",
        "WSearch":          "Búsqueda Windows",
        "Fax":              "Servicio Fax",
        "RetailDemo":       "Modo Demostración",
        "MapsBroker":       "Mapas descargados",
        "XblAuthManager":   "Xbox Live Auth",
        "XblGameSave":      "Xbox Live Game Save",
        "XboxNetApiSvc":    "Xbox Live Networking",
        "XboxGipSvc":       "Xbox Game Input",
        "WMPNetworkSvc":    "Compartir WMP",
    }

    @staticmethod
    def get_status(name):
        code, out, _ = run_hidden(["sc","query",name], timeout=10)
        if code != 0: return "no-existe", ""
        state, start = "?", "?"
        for line in out.splitlines():
            if "STATE" in line.upper():
                state = "running" if "RUNNING" in line.upper() else "stopped"
            if "START_TYPE" in line.upper():
                low = line.lower()
                if "auto" in low: start = "auto"
                elif "demand" in low: start = "manual"
                elif "disabled" in low: start = "disabled"
        return state, start

    @staticmethod
    def set_start_type(name, mode):
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        if mode not in ("auto","manual","disabled"): return False, "Modo inválido."
        code, _o, err = run_hidden(["sc","config",name,"start=",mode], timeout=15)
        if code != 0: return False, err or "No se pudo cambiar."
        if mode == "disabled": run_hidden(["sc","stop",name], timeout=15)
        return True, f"{name} → {mode}."


class PerformancePresets:
    @staticmethod
    def apply_gaming():
        results = []
        ok, msg = PerformanceTweaks.enable_ultimate(); results.append(f"Plan energía: {msg}")
        ok, msg = GamingTweaks.disable_gamedvr();      results.append(f"GameDVR: {msg}")
        ok, msg = PerformanceTweaks.disable_telemetry(); results.append(f"Telemetría: {msg}")
        ok, msg = PerformanceTweaks.optimize_tcp();    results.append(f"TCP: {msg}")
        for s in ["XboxGipSvc","XblAuthManager","XblGameSave"]:
            ServiceManager.set_start_type(s, "manual")
        results.append("Xbox Live: manual.")
        return "\n".join(results)

    @staticmethod
    def apply_work():
        results = []
        if os.name == "nt" and is_admin():
            run_hidden(["powercfg","/setactive","SCHEME_BALANCED"], timeout=10)
            results.append("Plan energía: Balanced.")
        ok, msg = PerformanceTweaks.disable_telemetry(); results.append(f"Telemetría: {msg}")
        ok, msg = PerformanceTweaks.optimize_tcp();     results.append(f"TCP: {msg}")
        for s in ["Fax","RetailDemo","WMPNetworkSvc"]:
            ServiceManager.set_start_type(s, "disabled")
        results.append("Servicios innecesarios: desactivados.")
        return "\n".join(results)

    @staticmethod
    def apply_battery():
        results = []
        if os.name == "nt" and is_admin():
            run_hidden(["powercfg","/setactive","SCHEME_MIN"], timeout=10)
            results.append("Plan energía: Ahorro.")
        for s in ["XboxGipSvc","XblAuthManager","XblGameSave","WMPNetworkSvc","Fax"]:
            ServiceManager.set_start_type(s, "disabled")
        results.append("Servicios de fondo: desactivados.")
        return "\n".join(results)


class HTMLReport:
    @staticmethod
    def _bar(pct, label):
        pct = max(0, min(100, pct))
        color = "#00ff88" if pct < 60 else ("#ffe600" if pct <= 80 else "#ff4d6d")
        return (f'<div class="metric"><div class="label"><span>{label}</span>'
                f'<span>{pct:.1f}%</span></div><div class="bar">'
                f'<div style="width:{pct}%;background:{color};"></div></div></div>')

    @staticmethod
    def generate():
        info   = SystemInfo.get_info()
        health = HealthAnalyzer.calculate(info)
        ts     = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        procs = []
        for p in psutil.process_iter(["pid","name","memory_info"]):
            try:
                procs.append((p.info["pid"], p.info["name"],
                              p.info["memory_info"].rss / (1024*1024)))
            except Exception: pass
        procs.sort(key=lambda x: x[2], reverse=True); procs = procs[:10]

        rows = "".join(
            f"<tr><td>{p[0]}</td><td>{p[1][:40]}</td>"
            f"<td class='right'>{p[2]:.1f} MB</td></tr>" for p in procs)

        html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>AvizorCleaner — {ts}</title>
<style>
*{{box-sizing:border-box}}
body{{background:#070b14;color:#e6edf3;font-family:'Segoe UI',sans-serif;margin:0;padding:32px}}
h1{{color:#00e5ff;margin:0 0 4px;font-size:28px}}
.sub{{color:#8b95a5;margin-bottom:28px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}}
.card{{background:#0f1625;border:1px solid #1c2942;border-radius:12px;padding:20px}}
.card h2{{color:#00e5ff;font-size:14px;margin:0 0 14px;text-transform:uppercase;letter-spacing:1px}}
.metric{{margin:12px 0}}
.label{{display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px}}
.label span:first-child{{color:#8b95a5}}
.label span:last-child{{font-weight:bold}}
.bar{{height:8px;background:#1c2942;border-radius:4px;overflow:hidden}}
.bar>div{{height:100%;border-radius:4px}}
.score{{font-size:56px;font-weight:bold;color:{health['color']};text-align:center;margin:10px 0}}
.status{{text-align:center;font-size:16px;color:{health['color']}}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px}}
th{{text-align:left;color:#8b95a5;border-bottom:1px solid #1c2942;padding:6px 8px;font-weight:normal}}
td{{padding:6px 8px;border-bottom:1px solid #0f1625}}
.right{{text-align:right}}
.kv{{display:flex;justify-content:space-between;padding:6px 0;font-size:13px;border-bottom:1px solid #0f1625}}
.kv span:first-child{{color:#8b95a5}}
.footer{{text-align:center;color:#4b5563;font-size:12px;margin-top:32px}}
</style></head><body>
<h1>◆ AvizorCleaner</h1>
<div class="sub">Reporte generado el {ts}</div>
<div class="grid">
  <div class="card"><h2>Salud del sistema</h2>
    <div class="score">{health['score']}</div>
    <div class="status">{health['status']}</div></div>
  <div class="card"><h2>Recursos</h2>
    {HTMLReport._bar(info['cpu_usage'], 'CPU')}
    {HTMLReport._bar(info['ram_usage'], 'RAM')}
    {HTMLReport._bar(info['disk_usage'], 'Disco')}</div>
  <div class="card"><h2>Sistema</h2>
    <div class="kv"><span>Host</span><span>{info['hostname']}</span></div>
    <div class="kv"><span>SO</span><span>{info['os']}</span></div>
    <div class="kv"><span>Núcleos</span><span>{info['cpu_cores']}</span></div>
    <div class="kv"><span>RAM total</span><span>{info['ram_total_gb']} GB</span></div>
    <div class="kv"><span>RAM libre</span><span>{info['ram_free_gb']} GB</span></div>
    <div class="kv"><span>Disco libre</span><span>{info['disk_free_gb']} GB</span></div>
    <div class="kv"><span>Admin</span><span>{'Sí' if info['is_admin'] else 'No'}</span></div></div>
  <div class="card"><h2>Red</h2>
    <div class="kv"><span>IP local</span><span>{NetworkManager.local_ip()}</span></div>
    <div class="kv"><span>IP pública</span><span>{NetworkManager.public_ip()}</span></div>
    <div class="kv"><span>Ping Google</span><span>{NetworkManager.ping('8.8.8.8')} ms</span></div>
    <div class="kv"><span>Ping Cloudflare</span><span>{NetworkManager.ping('1.1.1.1')} ms</span></div></div>
  <div class="card" style="grid-column:1/-1;"><h2>Top 10 procesos por RAM</h2>
    <table><tr><th>PID</th><th>Nombre</th><th class="right">RAM</th></tr>{rows}</table></div>
</div>
<div class="footer">AvizorCleaner Pro v2.4 · {info['hostname']}</div>
</body></html>"""

        fn = os.path.join(REPORTS_DIR, f"report_{int(time.time())}.html")
        with open(fn, "w", encoding="utf-8") as f:
            f.write(html)
        return fn
>>>>>>> Stashed changes


# =========================================================
# GUI
# =========================================================
class AvizorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
<<<<<<< Updated upstream

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("AvizorCleaner Pro — Mantenimiento Windows")
        self.geometry("1180x780")
        self.minsize(1000, 700)
=======
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.title("AvizorCleaner Pro v2.4")
        self.geometry("1200x860")
        self.minsize(950, 680)
        self.configure(fg_color=COLORS["bg"])

        self.ui_scale       = 1.0
        self.current_page   = "dashboard"
        self._dashboard_job = None
        self._ram_job       = None
        self._monitor_job   = None
        self._ai_status     = {}
        self._log_height    = 140
        self._drag_y        = 0
        self._drag_h        = 0
>>>>>>> Stashed changes

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

<<<<<<< Updated upstream
        self.current_page = "dashboard"
        self._pages = {}
        self._ai_key = None
        self._ai_model = None
        self._dashboard_job = None

=======
>>>>>>> Stashed changes
        self._build_sidebar()
        self._build_content()
        self._show_page("dashboard")

<<<<<<< Updated upstream
    # -------------------- SIDEBAR --------------------
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=230, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(20, weight=1)

        title = ctk.CTkLabel(
            self.sidebar, text="◆ AVIZOR\nCLEANER PRO",
            font=ctk.CTkFont(size=20, weight="bold"), justify="center")
        title.grid(row=0, column=0, padx=20, pady=(25, 5))

        subtitle = ctk.CTkLabel(
            self.sidebar, text="v2.0 · GUI Edition",
            font=ctk.CTkFont(size=11), text_color="#6b7280")
        subtitle.grid(row=1, column=0, pady=(0, 25))

        items = [
            ("dashboard", "🏠  Dashboard"),
=======
        self.bind("<Control-plus>",  lambda e: self._zoom_in())
        self.bind("<Control-equal>", lambda e: self._zoom_in())
        self.bind("<Control-minus>", lambda e: self._zoom_out())
        self.bind("<Control-Key-0>", lambda e: self._zoom_reset())

    # ---- escala ----
    def _fs(self, size, weight="normal"):
        return ctk.CTkFont(size=int(size * self.ui_scale), weight=weight)
    def _s(self, v): return int(v * self.ui_scale)

    def _zoom_in(self):  self.ui_scale = min(2.0, round(self.ui_scale + 0.1, 2)); self._rebuild_ui()
    def _zoom_out(self): self.ui_scale = max(0.7, round(self.ui_scale - 0.1, 2)); self._rebuild_ui()
    def _zoom_reset(self): self.ui_scale = 1.0; self._rebuild_ui()

    def _rebuild_ui(self):
        for j in (self._dashboard_job, self._ram_job, self._monitor_job):
            if j:
                try: self.after_cancel(j)
                except Exception: pass
        self._dashboard_job = self._ram_job = self._monitor_job = None
        self._ai_status = {}
        for w in (self.sidebar, self.content):
            w.destroy()
        self._build_sidebar()
        self._build_content()
        self._show_page(self.current_page)

    # =====================================================
    # SIDEBAR
    # =====================================================
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=self._s(230), corner_radius=0,
                                    fg_color=COLORS["sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(15, weight=1)

        ctk.CTkLabel(self.sidebar, text="◆ AVIZOR",
            font=self._fs(22, "bold"), text_color=COLORS["cyan"])\
            .grid(row=0, column=0, padx=self._s(20), pady=(self._s(25), 2))
        ctk.CTkLabel(self.sidebar, text="CLEANER PRO  v2.4",
            font=self._fs(11), text_color=COLORS["text_dim"])\
            .grid(row=1, column=0, pady=(0, self._s(20)))

        items = [
            ("dashboard", "🏠  Dashboard"),
            ("monitor",   "📈  Monitor"),
>>>>>>> Stashed changes
            ("cleaner",   "🧹  Limpieza"),
            ("perf",      "⚡  Rendimiento"),
            ("programs",  "📦  Programas"),
            ("ram",       "🧠  Memoria RAM"),
            ("network",   "🌐  Red & DNS"),
<<<<<<< Updated upstream
=======
            ("diagnose",  "🩺  Diagnóstico"),
>>>>>>> Stashed changes
            ("ai",        "✨  AI Hub"),
        ]
        self.nav_buttons = {}
        for i, (key, label) in enumerate(items, start=2):
<<<<<<< Updated upstream
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w", height=42,
                font=ctk.CTkFont(size=14),
                fg_color="transparent", hover_color="#1f2937",
                command=lambda k=key: self._show_page(k))
            btn.grid(row=i, column=0, padx=12, pady=3, sticky="ew")
            self.nav_buttons[key] = btn

        self.admin_label = ctk.CTkLabel(
            self.sidebar, text="Verificando permisos...",
            font=ctk.CTkFont(size=11), text_color="#6b7280")
        self.admin_label.grid(row=21, column=0, padx=12, pady=15, sticky="sw")
        self.after(100, self._update_admin_label)

    def _update_admin_label(self):
        if is_admin():
            self.admin_label.configure(text="✓ Admin", text_color="#22c55e")
        else:
            self.admin_label.configure(text="⚠ Sin Admin", text_color="#f59e0b")

    # -------------------- CONTENT LAYOUT --------------------
    def _build_content(self):
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=0)

        self.page_container = ctk.CTkFrame(
            self.content, corner_radius=0, fg_color="transparent")
        self.page_container.grid(row=0, column=0, sticky="nsew")
        self.page_container.grid_columnconfigure(0, weight=1)
        self.page_container.grid_rowconfigure(0, weight=1)

        # Log area at bottom
        log_frame = ctk.CTkFrame(self.content, height=140)
        log_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(5, 15))
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(1, weight=1)

        log_title = ctk.CTkLabel(
            log_frame, text="📋  Actividad",
            font=ctk.CTkFont(size=12, weight="bold"), anchor="w")
        log_title.grid(row=0, column=0, sticky="w", padx=12, pady=(8, 4))

        self.log_box = ctk.CTkTextbox(
            log_frame, height=100,
            font=ctk.CTkFont(family="Consolas", size=12),
            wrap="word")
        self.log_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 10))
        self.log_box.configure(state="disabled")
        self._log("AvizorCleaner Pro iniciado. Selecciona un módulo.", "info")

    # -------------------- NAVIGATION --------------------
    def _show_page(self, name):
        if self._dashboard_job:
            self.after_cancel(self._dashboard_job)
            self._dashboard_job = None

        for k, b in self.nav_buttons.items():
            b.configure(fg_color="#1f538d" if k == name else "transparent")

        for w in self.page_container.winfo_children():
            w.destroy()

        builder = getattr(self, f"_page_{name}", None)
        if builder:
            builder()
        self.current_page = name

    # -------------------- HELPERS --------------------
    def _log(self, msg, level="info"):
        prefix = {"info": "ℹ️", "ok": "✅", "warn": "⚠️", "err": "❌"}.get(level, "·")
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{ts}] {prefix}  {msg}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _clear_log(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def _run_async(self, fn, on_done):
        def worker():
            try:
                result = fn()
                self.after(0, lambda: on_done(result))
            except Exception as e:
                self.after(0, lambda: self._log(f"Error: {e}", "err"))
        threading.Thread(target=worker, daemon=True).start()

    def _page_header(self, parent, title, what, why):
        header = ctk.CTkFrame(parent, corner_radius=12)
        header.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(header, text=title,
                     font=ctk.CTkFont(size=26, weight="bold"))\
            .pack(anchor="w", padx=22, pady=(18, 4))
        ctk.CTkLabel(header, text=what, wraplength=800,
                     font=ctk.CTkFont(size=14), justify="left")\
            .pack(anchor="w", padx=22)
        ctk.CTkLabel(header, text=why, wraplength=800,
                     font=ctk.CTkFont(size=12), text_color="#9ca3af",
                     justify="left")\
            .pack(anchor="w", padx=22, pady=(4, 18))

    def _action_card(self, parent, title, desc, command, emoji="▶"):
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.pack(fill="x", pady=4)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=15, pady=12)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text=emoji, font=ctk.CTkFont(size=22))\
            .grid(row=0, column=0, rowspan=2, padx=(0, 15))

        ctk.CTkLabel(row, text=title, font=ctk.CTkFont(size=14, weight="bold"),
                     anchor="w").grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(row, text=desc, font=ctk.CTkFont(size=12),
                     text_color="#9ca3af", anchor="w", wraplength=560)\
            .grid(row=1, column=1, sticky="w", pady=(2, 0))

        ctk.CTkButton(row, text="Ejecutar", width=100, command=command)\
            .grid(row=0, column=2, rowspan=2, padx=(10, 0))

    # =====================================================
    # PAGE: DASHBOARD
    # =====================================================
    def _page_dashboard(self):
        frame = ctk.CTkScrollableFrame(self.page_container, corner_radius=0)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        self._page_header(
            frame, "Dashboard",
            "Estado general del equipo en tiempo real.",
            "Métricas de CPU, RAM y Disco con indicador de salud global. "
            "Se actualiza cada 2 segundos.")

        # Metrics
        cards = ctk.CTkFrame(frame, fg_color="transparent")
        cards.pack(fill="x", pady=(0, 20))
        cards.grid_columnconfigure((0, 1, 2), weight=1)

        self.cpu_card = self._metric_card(cards, "CPU", 0, "🖥")
        self.ram_card = self._metric_card(cards, "RAM", 1, "🧠")
        self.disk_card = self._metric_card(cards, "Disco", 2, "💾")

        # Health
        self.health_frame = ctk.CTkFrame(frame, corner_radius=12)
        self.health_frame.pack(fill="x", pady=(0, 20))
        self.health_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.health_frame, text="SALUD DEL SISTEMA",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#9ca3af")\
            .grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(15, 5))

        self.health_score = ctk.CTkLabel(
            self.health_frame, text="--",
            font=ctk.CTkFont(size=42, weight="bold"))
        self.health_score.grid(row=1, column=0, padx=20, pady=(0, 15))

        self.health_status = ctk.CTkLabel(
            self.health_frame, text="Calculando...",
            font=ctk.CTkFont(size=18))
        self.health_status.grid(row=1, column=1, sticky="w", pady=(0, 15))

        # System info
        info_card = ctk.CTkFrame(frame, corner_radius=12)
        info_card.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(info_card, text="INFORMACIÓN DEL SISTEMA",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#9ca3af")\
            .pack(anchor="w", padx=20, pady=(15, 10))

        self.info_box = ctk.CTkTextbox(
            info_card, height=140,
            font=ctk.CTkFont(family="Consolas", size=12))
        self.info_box.pack(fill="x", padx=20, pady=(0, 15))

        # Quick report
        quick = ctk.CTkFrame(frame, corner_radius=12)
        quick.pack(fill="x")

        ctk.CTkLabel(quick, text="ACCIÓN RÁPIDA",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#9ca3af")\
            .pack(anchor="w", padx=20, pady=(15, 5))

        ctk.CTkButton(
            quick, text="📄  Generar informe JSON",
            height=40, command=self._action_report)\
            .pack(anchor="w", padx=20, pady=(0, 20))

        self._refresh_dashboard()

    def _metric_card(self, parent, label, col, emoji):
        card = ctk.CTkFrame(parent, corner_radius=12)
        card.grid(row=0, column=col, padx=8, sticky="ew")

        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 5))

        ctk.CTkLabel(header, text=f"{emoji}  {label}",
                     font=ctk.CTkFont(size=13, weight="bold"))\
            .pack(side="left")

        value = ctk.CTkLabel(card, text="--%",
                             font=ctk.CTkFont(size=34, weight="bold"))
        value.pack(anchor="w", padx=15)

        bar = ctk.CTkProgressBar(card, height=8)
        bar.pack(fill="x", padx=15, pady=(5, 5))
        bar.set(0)

        sub = ctk.CTkLabel(card, text="",
                           font=ctk.CTkFont(size=11), text_color="#9ca3af")
        sub.pack(anchor="w", padx=15, pady=(0, 15))

        return {"value": value, "bar": bar, "sub": sub}

    def _refresh_dashboard(self):
        if self.current_page != "dashboard":
            return
        try:
            info = SystemInfo.get_info()
            health = HealthAnalyzer.calculate(info)

            for card, pct, subtext in [
                (self.cpu_card, info["cpu_usage"], f"{info['cpu_cores']} núcleos"),
                (self.ram_card, info["ram_usage"],
                 f"{info['ram_free_gb']} GB libres de {info['ram_total_gb']} GB"),
                (self.disk_card, info["disk_usage"],
                 f"{info['disk_free_gb']} GB libres de {info['disk_total_gb']} GB"),
            ]:
                color = "#22c55e" if pct < 60 else ("#f59e0b" if pct <= 80 else "#ef4444")
                card["value"].configure(text=f"{pct:.1f}%", text_color=color)
                card["bar"].configure(progress_color=color)
                card["bar"].set(pct / 100)
                card["sub"].configure(text=subtext)

            self.health_score.configure(
                text=f"{health['score']}", text_color=health["color"])
            self.health_status.configure(
                text=f"{health['status']}  ·  {info['os']}",
                text_color=health["color"])

            self.info_box.configure(state="normal")
            self.info_box.delete("1.0", "end")
            self.info_box.insert("1.0", (
                f"Host:       {info['hostname']}\n"
                f"SO:         {info['os']}\n"
                f"Admin:      {'Sí' if info['is_admin'] else 'No'}\n"
                f"IP pública: {NetworkManager.get_public_ip()}\n"
                f"Timestamp:  {info['timestamp']}\n"))
            self.info_box.configure(state="disabled")
        except Exception as e:
            self._log(f"Dashboard error: {e}", "err")

        self._dashboard_job = self.after(2000, self._refresh_dashboard)

    def _action_report(self):
        self._log("Generando informe JSON...", "info")
        self._run_async(
            ReportGenerator.generate,
            lambda r: self._log(f"Informe generado en: {r}", "ok"))

    # =====================================================
    # PAGE: CLEANER
    # =====================================================
    def _page_cleaner(self):
        frame = ctk.CTkScrollableFrame(self.page_container, corner_radius=0)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        self._page_header(
            frame, "Limpieza & Espacio",
            "Libera espacio en disco borrando archivos innecesarios.",
            "Cada acción actúa sobre ubicaciones concretas del sistema. "
            "Ninguna toca documentos personales (la opción 7 SÍ borra Descargas antiguas "
            "tras confirmación).")

        self._action_card(frame, "Temporales (TEMP)",
            "Archivos temporales de Windows y aplicaciones.",
            self._act_clean_temp, "🧹")
        self._action_card(frame, "Papelera de Reciclaje",
            "Elimina definitivamente lo que ya habías borrado.",
            self._act_clean_recycle, "🗑")
        self._action_card(frame, "Caché de Navegadores",
            "Chrome, Edge y Firefox.",
            self._act_clean_browsers, "🌐")
        self._action_card(frame, "Shaders DirectX + Crash Dumps",
            "Libera MB tras juegos/apps que fallaron.",
            self._act_clean_shaders, "🎮")
        self._action_card(frame, "Prefetch y Logs",
            "Windows los regenera en el próximo arranque.",
            self._act_clean_prefetch, "📝")
        self._action_card(frame, "Actualizaciones antiguas (DISM)",
            "Solo componentes obsoletos de Windows Update. Tarda minutos.",
            self._act_clean_dism, "♻")
        self._action_card(frame, "Descargas >30 días",
            "Borra .exe/.msi/.iso/.zip antiguos de la carpeta Descargas.",
            self._act_clean_downloads, "📥")

        # Full cleanup
        ctk.CTkButton(
            frame, text="🚀  LIMPIEZA COMPLETA (TEMP + Navegadores + Shaders + Prefetch + Papelera)",
            height=48, fg_color="#16a34a", hover_color="#15803d",
            command=self._act_clean_full)\
            .pack(fill="x", pady=(20, 5))

    def _act_clean_temp(self):
        self._log("Limpiando TEMP...", "info")
        self._run_async(Cleaner.clean_temp,
            lambda r: self._log(f"Temporales eliminados: {r} archivos.", "ok"))

    def _act_clean_recycle(self):
        self._log("Vaciando papelera...", "info")
        self._run_async(Cleaner.clean_recycle_bin,
            lambda r: self._log(str(r), "ok"))

    def _act_clean_browsers(self):
        self._log("Limpiando caché de navegadores...", "info")
        self._run_async(Cleaner.clean_browser_cache,
            lambda r: self._log(f"Archivos de caché eliminados: {r}.", "ok"))

    def _act_clean_shaders(self):
        self._log("Limpiando shaders y dumps...", "info")
        def work():
            dx = DeepCleaner.clean_directx_shaders()
            dumps = DeepCleaner.clean_crash_dumps()
            return dx, dumps
        self._run_async(work,
            lambda r: self._log(f"Shaders: {r[0]} · Dumps: {r[1]}.", "ok"))

    def _act_clean_prefetch(self):
        self._log("Limpiando Prefetch y Logs...", "info")
        def work():
            p = Cleaner.clean_prefetch()
            l = Cleaner.clean_logs()
            return p, l
        self._run_async(work,
            lambda r: self._log(f"Prefetch: {r[0]} · Logs: {r[1]}.", "ok"))

    def _act_clean_dism(self):
        self._log("Ejecutando DISM cleanup (puede tardar)...", "info")
        self._run_async(DeepCleaner.clean_windows_update,
            lambda r: self._log(str(r[1]),
                "ok" if r[0] else "warn"))

    def _act_clean_downloads(self):
        ok = messagebox.askyesno(
            "Confirmar",
            "Se borrarán .exe/.msi/.iso/.zip de Descargas con más de 30 días.\n\n¿Continuar?")
        if not ok:
            return
        self._log("Limpiando Descargas antiguas...", "info")
        self._run_async(lambda: Cleaner.clean_old_downloads(30),
            lambda r: self._log(f"Eliminados {r[0]} archivos ({r[1]} MB).", "ok"))

    def _act_clean_full(self):
        self._log("Limpieza completa en curso...", "info")
        def work():
            t = Cleaner.clean_temp()
            b = Cleaner.clean_browser_cache()
            d = DeepCleaner.clean_directx_shaders()
            p = Cleaner.clean_prefetch()
            r = Cleaner.clean_recycle_bin()
            return t, b, d, p, r
        def done(res):
            self._log(
                f"Limpieza completa → TEMP:{res[0]} · Navegadores:{res[1]} · "
                f"Shaders:{res[2]} · Prefetch:{res[3]} · {res[4]}", "ok")
        self._run_async(work, done)

    # =====================================================
    # PAGE: PERFORMANCE
    # =====================================================
    def _page_perf(self):
        frame = ctk.CTkScrollableFrame(self.page_container, corner_radius=0)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        self._page_header(
            frame, "Rendimiento & Reparación",
            "Ajustes que mejoran velocidad, salud del disco y del sistema.",
            "Las acciones de reparación (SFC, DISM) requieren Administrador "
            "y pueden tardar varios minutos.")

        self._action_card(frame, "Plan de Energía Máximo Rendimiento",
            "Desbloquea el plan Ultimate de Windows. Solo en Win10/11 Pro.",
            self._act_perf_ultimate, "⚡")
        self._action_card(frame, "TRIM / Optimización SSD",
            "Envía TRIM al disco C: (equivalente al 'Optimizar' de Windows).",
            self._act_perf_trim, "💾")
        self._action_card(frame, "Optimizar Pila TCP",
            "Ajusta el auto-tuning TCP al modo recomendado por Microsoft.",
            self._act_perf_tcp, "🌐")
        self._action_card(frame, "Comprobar Integridad (SFC /scannow)",
            "Verifica y repara archivos dañados de Windows. Tarda minutos.",
            self._act_perf_sfc, "🔧")
        self._action_card(frame, "Reparar Imagen Windows (DISM)",
            "RestoreHealth: repara componentes del sistema. Requiere conexión.",
            self._act_perf_dism, "🛠")
        self._action_card(frame, "Diagnóstico S.M.A.R.T. de Discos",
            "Muestra el estado de salud reportado por el hardware.",
            self._act_perf_smart, "📊")
        self._action_card(frame, "Desactivar Telemetría de Windows",
            "Detiene servicios de rastreo (DiagTrack y compañía).",
            self._act_perf_telemetry, "🕵")

    def _act_perf_ultimate(self):
        self._log("Activando plan Ultimate...", "info")
        self._run_async(PerformanceTweaks.enable_ultimate_performance,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))

    def _act_perf_trim(self):
        self._log("Enviando TRIM...", "info")
        self._run_async(PerformanceTweaks.run_trim_ssd,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))

    def _act_perf_tcp(self):
        self._log("Optimizando TCP...", "info")
        self._run_async(PerformanceTweaks.optimize_tcp,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))

    def _act_perf_sfc(self):
        self._log("Ejecutando SFC /scannow (puede tardar varios minutos)...", "info")
        self._run_async(RepairManager.run_sfc,
            lambda r: self._log(str(r), "ok"))

    def _act_perf_dism(self):
        self._log("Ejecutando DISM RestoreHealth (puede tardar)...", "info")
        self._run_async(RepairManager.run_dism_restore,
            lambda r: self._log(str(r), "ok"))

    def _act_perf_smart(self):
        self._log("Consultando S.M.A.R.T....", "info")
        def work():
            disks = RepairManager.check_smart()
            if not disks:
                return "No se pudo obtener información S.M.A.R.T."
            lines = [f"{'Disco':<30} {'Tipo':<10} {'Salud':<12} Estado"]
            lines.append("-" * 80)
            for d in disks:
                lines.append(
                    f"{str(d.get('FriendlyName','?'))[:28]:<30} "
                    f"{str(d.get('MediaType','?')):<10} "
                    f"{str(d.get('HealthStatus','?')):<12} "
                    f"{str(d.get('OperationalStatus','?'))}")
            return "\n".join(lines)
        self._run_async(work, lambda r: self._log(r, "ok"))

    def _act_perf_telemetry(self):
        self._log("Desactivando telemetría...", "info")
        self._run_async(PerformanceTweaks.disable_telemetry,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))

    # =====================================================
    # PAGE: PROGRAMS
    # =====================================================
    def _page_programs(self):
        frame = ctk.CTkScrollableFrame(self.page_container, corner_radius=0)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        self._page_header(
            frame, "Programas & Arranque",
            "Gestiona qué se inicia con Windows y desinstala aplicaciones.",
            "El inicio automático afecta al tiempo de arranque. "
            "Para desinstalar solo debes elegir el programa de la lista.")

        self._action_card(frame, "Ver Programas que Inician con Windows",
            "Lista entradas de arranque de Usuario y Sistema.",
            self._act_prog_list_startup, "🚀")
        self._action_card(frame, "Quitar Programa del Inicio",
            "Elimina una entrada de arranque por nombre.",
            self._act_prog_remove_startup, "❌")
        self._action_card(frame, "Desinstalar Aplicaciones",
            "Muestra la lista de programas instalados y ejecuta su desinstalador.",
            self._act_prog_uninstall, "📦")

    def _act_prog_list_startup(self):
        self._log("Consultando programas de inicio...", "info")
        def work():
            apps = AppManager.get_startup_apps()
            if not apps:
                return "No se encontraron entradas de inicio."
            lines = [f"{'Ámbito':<10} {'Nombre':<30} Comando"]
            lines.append("-" * 90)
            for a in apps:
                lines.append(
                    f"{a['scope']:<10} {a['name'][:28]:<30} {a['cmd'][:40]}")
            return "\n".join(lines)
        self._run_async(work, lambda r: self._log(r, "ok"))

    def _act_prog_remove_startup(self):
        name = simpledialog.askstring(
            "Quitar del inicio", "Nombre exacto de la entrada:", parent=self)
        if not name:
            return
        scope = simpledialog.askstring(
            "Ámbito", "Escribe 'Usuario' o 'Sistema':",
            initialvalue="Usuario", parent=self) or "Usuario"
        self._run_async(
            lambda: AppManager.remove_startup(name, scope.strip()),
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))

    def _act_prog_uninstall(self):
        self._log("Cargando programas instalados...", "info")
        def work():
            apps = AppManager.get_installed_apps()
            return apps[:50]
        def done(apps):
            if not apps:
                self._log("No se encontraron aplicaciones.", "warn")
                return
            names = [f"{i+1}. {a['name']}" for i, a in enumerate(apps)]
            text = "\n".join(names)
            self._log(text, "ok")
            idx = simpledialog.askinteger(
                "Desinstalar",
                f"Selecciona número (1-{len(apps)}):",
                minvalue=1, maxvalue=len(apps), parent=self)
            if idx:
                target = apps[idx - 1]
                ok, msg = AppManager.uninstall(target["cmd"])
                self._log(str(msg), "ok" if ok else "warn")
        self._run_async(work, done)

    # =====================================================
    # PAGE: RAM
    # =====================================================
    def _page_ram(self):
        frame = ctk.CTkScrollableFrame(self.page_container, corner_radius=0)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        self._page_header(
            frame, "Memoria RAM",
            "Analiza y libera memoria de forma REAL (no placebo).",
            "La optimización combina 3 técnicas: recorte de working sets + "
            "purgado de la Standby List + limpieza del File Cache. "
            "Requiere Administrador para el efecto completo.")

        # Live metrics
        self.ram_cards = ctk.CTkFrame(frame, fg_color="transparent")
        self.ram_cards.pack(fill="x", pady=(0, 16))
        self.ram_cards.grid_columnconfigure((0, 1), weight=1)
        self.ram_phys_card = self._metric_card(self.ram_cards, "RAM Física", 0, "🧠")
        self.ram_swap_card = self._metric_card(self.ram_cards, "Swap", 1, "💽")

        self._action_card(frame, "Top 15 Procesos por RAM",
            "Lista los procesos que más memoria consumen con uso en MB.",
            self._act_ram_top, "📊")
        self._action_card(frame, "Optimizar RAM (REAL)",
            "Recorta working sets + purga standby list + limpia file cache.",
            self._act_ram_optimize, "✨")
        self._action_card(frame, "Terminar Proceso por PID",
            "Pide el PID y cierra ese proceso.",
            self._act_ram_kill, "❌")
        self._action_card(frame, "Diagnóstico de Presión de Memoria",
            "Analiza Swap vs RAM total para detectar saturación.",
            self._act_ram_diag, "🩺")

        self._refresh_ram_metrics()

    def _refresh_ram_metrics(self):
        if self.current_page != "ram":
            return
        try:
            mem = psutil.virtual_memory()
            swap = psutil.swap_memory()
            for card, pct, sub in [
                (self.ram_phys_card, mem.percent,
                 f"{round(mem.available/(1024**3),2)} GB libres de {round(mem.total/(1024**3),2)} GB"),
                (self.ram_swap_card, swap.percent,
                 f"{round(swap.free/(1024**3),2)} GB libres de {round(swap.total/(1024**3),2)} GB"),
            ]:
                color = "#22c55e" if pct < 60 else ("#f59e0b" if pct <= 80 else "#ef4444")
                card["value"].configure(text=f"{pct:.1f}%", text_color=color)
                card["bar"].configure(progress_color=color)
                card["bar"].set(pct / 100)
                card["sub"].configure(text=sub)
        except Exception:
            pass
        self.after(2000, self._refresh_ram_metrics)

    def _act_ram_top(self):
        self._log("Cargando top 15 procesos por RAM...", "info")
        def work():
            procs = []
            for p in psutil.process_iter(["pid", "name", "memory_info"]):
                try:
                    procs.append((p.info["pid"], p.info["name"],
                                  p.info["memory_info"].rss))
                except Exception:
                    pass
            procs.sort(key=lambda x: x[2], reverse=True)
            lines = [f"{'PID':<8} {'Nombre':<32} {'RAM':>10}"]
            lines.append("-" * 55)
            for pid, name, rss in procs[:15]:
                lines.append(f"{pid:<8} {str(name)[:30]:<32} "
                             f"{round(rss/(1024*1024),2):>8} MB")
            return "\n".join(lines)
        self._run_async(work, lambda r: self._log(r, "ok"))

    def _act_ram_optimize(self):
        self._log("Aplicando optimización REAL de RAM...", "info")
        def work():
            return optimize_ram_real()
        def done(res):
            lines = [
                f"Procesos recortados: {res['trimmed']}",
                f"Standby List purgada: {'Sí' if res['standby'] else 'No (admin)'}",
                f"File cache limpiado:  {'Sí' if res['filecache'] else 'No (admin)'}",
                f"RAM usada antes:      {res['before_gb']} GB",
                f"RAM usada después:    {res['after_gb']} GB",
                f"RAM liberada:         {res['freed_mb']} MB",
            ]
            if res["needs_admin"]:
                lines.append("")
                lines.append("⚠️  Ejecuta como Administrador para el efecto completo.")
            self._log("\n".join(lines), "ok")
            self._refresh_ram_metrics()
        self._run_async(work, done)

    def _act_ram_kill(self):
        pid = simpledialog.askinteger("Terminar proceso", "PID:", parent=self)
        if not pid:
            return
        self._log(f"Terminando PID {pid}...", "info")
        def work():
            try:
                p = psutil.Process(pid)
                name = p.name()
                p.terminate()
                return True, f"Proceso {name} ({pid}) finalizado."
            except Exception as e:
                return False, str(e)
        self._run_async(work,
            lambda r: self._log(r[1], "ok" if r[0] else "err"))

    def _act_ram_diag(self):
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        alert = "⚠️ ALTO — Riesgo de lentitud" if swap.percent > 75 else "✓ NORMAL"
        msg = (
            f"RAM Total:      {round(mem.total/(1024**3),2)} GB\n"
            f"RAM Usada:      {round(mem.used/(1024**3),2)} GB ({mem.percent}%)\n"
            f"Swap Total:     {round(swap.total/(1024**3),2)} GB\n"
            f"Swap Usado:     {round(swap.used/(1024**3),2)} GB ({swap.percent}%)\n"
            f"\nDiagnóstico Swap: {alert}"
        )
        self._log(msg, "ok" if swap.percent <= 75 else "warn")

    # =====================================================
    # PAGE: NETWORK
    # =====================================================
    def _page_network(self):
        frame = ctk.CTkScrollableFrame(self.page_container, corner_radius=0)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        self._page_header(
            frame, "Red & DNS",
            "Diagnóstico de conexión y ajustes de DNS.",
            "Cambiar a DNS de Cloudflare (1.1.1.1) suele mejorar la resolución "
            "de dominios. Requiere Administrador.")

        self._action_card(frame, "Diagnóstico de IPs y Latencia",
            "Muestra IP local, IP pública y ping a Google/Cloudflare.",
            self._act_net_diag, "🔍")
        self._action_card(frame, "Vaciar Caché DNS",
            "Limpia la caché local (útil tras cambiar DNS).",
            self._act_net_flush, "🧹")
        self._action_card(frame, "Asignar DNS Rápidos (Cloudflare)",
            "Configura 1.1.1.1 / 1.0.0.1 en el adaptador elegido.",
            self._act_net_dns, "⚡")
        self._action_card(frame, "Test de Velocidad (Speedtest)",
            "Mide descarga, subida y ping. Tarda ~30s.",
            self._act_net_speed, "📶")

    def _act_net_diag(self):
        self._log("Consultando IPs y latencia...", "info")
        def work():
            return (
                NetworkManager.get_local_ip(),
                NetworkManager.get_public_ip(),
                NetworkManager.ping("8.8.8.8"),
                NetworkManager.ping("1.1.1.1"),
            )
        def done(r):
            self._log(
                f"IP Local:  {r[0]}\n"
                f"IP Pública: {r[1]}\n"
                f"Ping Google (8.8.8.8):    {r[2]} ms\n"
                f"Ping Cloudflare (1.1.1.1): {r[3]} ms", "ok")
        self._run_async(work, done)

    def _act_net_flush(self):
        self._log("Vaciando caché DNS...", "info")
        self._run_async(NetworkManager.flush_dns,
            lambda ok: self._log("Caché DNS vaciada." if ok else "Error.", "ok" if ok else "err"))

    def _act_net_dns(self):
        adapter = simpledialog.askstring(
            "Cambiar DNS", "Nombre del adaptador (ej. Wi-Fi, Ethernet):",
            initialvalue="Wi-Fi", parent=self)
        if not adapter:
            return
        self._log(f"Configurando DNS en '{adapter}'...", "info")
        self._run_async(
            lambda: NetworkManager.set_fast_dns(adapter),
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))

    def _act_net_speed(self):
        self._log("Midiendo velocidad de red...", "info")
        def work():
            return NetworkManager.speedtest()
        def done(r):
            if r.get("success"):
                self._log(
                    f"Descarga: {r['download']} Mbps · Subida: {r['upload']} Mbps · "
                    f"Ping: {r['ping']} ms", "ok")
            else:
                self._log(f"Error: {r.get('error')}", "err")
        self._run_async(work, done)

    # =====================================================
    # PAGE: AI HUB
    # =====================================================
    def _page_ai(self):
        frame = ctk.CTkScrollableFrame(self.page_container, corner_radius=0)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        self._page_header(
            frame, "AI Hub · Gemini",
            "Diagnóstico inteligente del equipo mediante LLM.",
            "Configura tu API Key de Google Gemini (gratis en "
            "https://aistudio.google.com/app/apikey) y obtén un análisis "
            "profesional de las métricas de tu PC.")

        status = "✓ Configurada" if self._ai_key else "⚠ Sin configurar"
        self._action_card(frame, f"Estado: {status}",
            "Vincular API Key de Gemini (autodetección de modelo disponible).",
            self._act_ai_key, "🔑")
        self._action_card(frame, "Solicitar Diagnóstico IA",
            "Envía métricas del sistema a Gemini y recibe recomendaciones.",
            self._act_ai_diag, "✨")

    def _act_ai_key(self):
        key = simpledialog.askstring(
            "API Key Gemini", "Pega tu API Key:", show="*", parent=self)
        if not key:
            return
        self._log("Validando credenciales con Google...", "info")
        self._run_async(
            lambda: AIHub.test_gemini_key(key),
            lambda r: self._on_ai_key_validated(key, r))

    def _on_ai_key_validated(self, key, result):
        ok, info = result
        if ok:
            self._ai_key = key
            self._ai_model = info
            self._log(f"API Key válida. Modelo seleccionado: {info}", "ok")
            self._show_page("ai")
        else:
            self._log(f"API Key rechazada: {info}", "err")

    def _act_ai_diag(self):
        if not self._ai_key:
            self._log("Primero configura la API Key.", "warn")
            return
        self._log("Generando diagnóstico con Gemini...", "info")
        info = SystemInfo.get_info()
        summary = (
            f"OS: {info['os']}, CPU: {info['cpu_usage']}%, "
            f"RAM: {info['ram_usage']}% ({info['ram_free_gb']} GB libres de {info['ram_total_gb']} GB), "
            f"Disco: {info['disk_usage']}%")
        self._run_async(
            lambda: AIHub.diagnose(self._ai_key, self._ai_model, summary),
            lambda r: self._log(r, "ok"))
=======
            b = ctk.CTkButton(self.sidebar, text=label, anchor="w",
                height=self._s(38), font=self._fs(13), corner_radius=8,
                fg_color="transparent", hover_color=COLORS["card2"],
                text_color=COLORS["text"], border_width=0,
                command=lambda k=key: self._show_page(k))
            b.grid(row=i, column=0, padx=self._s(12), pady=self._s(2), sticky="ew")
            self.nav_buttons[key] = b

        self.admin_label = ctk.CTkLabel(self.sidebar, text="Verificando...",
            font=self._fs(11), text_color=COLORS["text_dim"])
        self.admin_label.grid(row=16, column=0, padx=self._s(12),
                              pady=(self._s(10), self._s(5)), sticky="sw")
        self.after(100, self._update_admin_label)

        zoom = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        zoom.grid(row=17, column=0, padx=self._s(12),
                  pady=(self._s(5), self._s(20)), sticky="ew")
        zoom.grid_columnconfigure(1, weight=1)
        ctk.CTkButton(zoom, text="−", width=self._s(38), height=self._s(32),
            font=self._fs(16, "bold"), fg_color=COLORS["card2"],
            hover_color=COLORS["purple"], text_color=COLORS["cyan"],
            command=self._zoom_out).grid(row=0, column=0)
        self.zoom_label = ctk.CTkLabel(zoom, text=f"{int(self.ui_scale*100)}%",
            font=self._fs(12, "bold"), text_color=COLORS["yellow"])
        self.zoom_label.grid(row=0, column=1)
        ctk.CTkButton(zoom, text="+", width=self._s(38), height=self._s(32),
            font=self._fs(16, "bold"), fg_color=COLORS["card2"],
            hover_color=COLORS["purple"], text_color=COLORS["cyan"],
            command=self._zoom_in).grid(row=0, column=2)

    def _update_admin_label(self):
        if is_admin():
            self.admin_label.configure(text="✓ Admin", text_color=COLORS["green"])
        else:
            self.admin_label.configure(text="⚠ Sin Admin", text_color=COLORS["yellow"])

    # =====================================================
    # CONTENT
    # =====================================================
    def _build_content(self):
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color=COLORS["bg"])
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.page_container = ctk.CTkFrame(self.content, corner_radius=0,
                                           fg_color="transparent")
        self.page_container.grid(row=0, column=0, sticky="nsew",
                                 padx=self._s(15), pady=(self._s(15), 0))
        self.page_container.grid_columnconfigure(0, weight=1)
        self.page_container.grid_rowconfigure(0, weight=1)

        self.resizer = tk.Frame(self.content, height=8, bg=COLORS["border"],
                                cursor="sb_v_double_arrow")
        self.resizer.grid(row=1, column=0, sticky="ew",
                          padx=self._s(15), pady=(self._s(4), 0))
        self.resizer.bind("<ButtonPress-1>", self._resize_start)
        self.resizer.bind("<B1-Motion>", self._resize_move)

        self.log_frame = ctk.CTkFrame(self.content, height=self._log_height,
            fg_color=COLORS["card"], border_width=1, border_color=COLORS["border"])
        self.log_frame.grid(row=2, column=0, sticky="ew",
                            padx=self._s(15), pady=(0, self._s(15)))
        self.log_frame.grid_columnconfigure(0, weight=1)
        self.log_frame.grid_rowconfigure(1, weight=1)
        self.log_frame.grid_propagate(False)

        lh = ctk.CTkFrame(self.log_frame, fg_color="transparent")
        lh.grid(row=0, column=0, sticky="ew", padx=self._s(12),
                pady=(self._s(8), self._s(4)))
        lh.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(lh, text="📋  ACTIVIDAD", font=self._fs(11, "bold"),
            text_color=COLORS["cyan"], anchor="w")\
            .grid(row=0, column=0, sticky="w")
        ctk.CTkButton(lh, text="⛶", width=self._s(28), height=self._s(24),
            font=self._fs(11, "bold"), fg_color="transparent",
            hover_color=COLORS["card2"], text_color=COLORS["cyan"],
            command=self._log_fullscreen).grid(row=0, column=1, padx=(0, self._s(4)))

        self.log_box = ctk.CTkTextbox(self.log_frame, height=self._s(80),
            font=ctk.CTkFont(family="Consolas", size=self._s(12)),
            fg_color=COLORS["bg"], text_color=COLORS["text"],
            border_width=0, wrap="word")
        self.log_box.grid(row=1, column=0, sticky="nsew",
                          padx=self._s(12), pady=(0, self._s(10)))
        self.log_box.configure(state="disabled")
        self._log("AvizorCleaner Pro v2.4 iniciado.", "info")

    def _resize_start(self, e):
        self._drag_y = e.y_root; self._drag_h = self.log_frame.winfo_height()
    def _resize_move(self, e):
        new_h = max(70, min(600, self._drag_h + (self._drag_y - e.y_root)))
        self.log_frame.configure(height=new_h)
    def _log_fullscreen(self):
        self.log_frame.configure(height=600 if self.log_frame.winfo_height() < 400 else 140)

    def _show_page(self, name):
        for j in (self._dashboard_job, self._ram_job, self._monitor_job):
            if j:
                try: self.after_cancel(j)
                except Exception: pass
        self._dashboard_job = self._ram_job = self._monitor_job = None
        for k, b in self.nav_buttons.items():
            if k == name:
                b.configure(fg_color=COLORS["cyan"], text_color=COLORS["bg"],
                            hover_color=COLORS["cyan"])
            else:
                b.configure(fg_color="transparent", text_color=COLORS["text"],
                            hover_color=COLORS["card2"])
        for w in self.page_container.winfo_children():
            w.destroy()
        builder = getattr(self, f"_page_{name}", None)
        if builder:
            try: builder()
            except Exception as e:
                import traceback
                self._log(f"❌ Error en página '{name}': {e}", "err")
                traceback.print_exc()
        self.current_page = name

    # =====================================================
    # HELPERS
    # =====================================================
    def _log(self, msg, level="info"):
        prefix = {"info": "·", "ok": "✓", "warn": "⚠", "err": "✗"}.get(level, "·")
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{ts}] {prefix}  {msg}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _run_async(self, fn, on_done):
        def worker():
            try:
                r = fn(); self.after(0, lambda: on_done(r))
            except Exception as e:
                self.after(0, lambda: self._log(f"Error: {e}", "err"))
        threading.Thread(target=worker, daemon=True).start()

    def _page_header(self, parent, title, what, why):
        h = ctk.CTkFrame(parent, corner_radius=12, fg_color=COLORS["card"],
                         border_width=1, border_color=COLORS["border"])
        h.pack(fill="x", pady=(0, self._s(16)))
        ctk.CTkLabel(h, text=title, font=self._fs(26, "bold"),
            text_color=COLORS["cyan"], anchor="w")\
            .pack(fill="x", padx=self._s(22), pady=(self._s(18), self._s(4)))
        ctk.CTkLabel(h, text=what, wraplength=self._s(900),
            font=self._fs(14), text_color=COLORS["text"],
            justify="left", anchor="w")\
            .pack(fill="x", padx=self._s(22))
        ctk.CTkLabel(h, text=why, wraplength=self._s(900),
            font=self._fs(12), text_color=COLORS["text_dim"],
            justify="left", anchor="w")\
            .pack(fill="x", padx=self._s(22), pady=(self._s(4), self._s(18)))

    def _action_card(self, parent, title, desc, command, emoji="▶", accent=None):
        accent = accent or COLORS["cyan"]
        card = ctk.CTkFrame(parent, corner_radius=10, fg_color=COLORS["card"],
                            border_width=1, border_color=COLORS["border"])
        card.pack(fill="x", pady=self._s(4))
        card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(card, text=emoji, font=self._fs(20))\
            .grid(row=0, column=0, rowspan=2,
                  padx=(self._s(15), self._s(12)), pady=self._s(10))
        ctk.CTkLabel(card, text=title, font=self._fs(13, "bold"),
            text_color=COLORS["text"], anchor="w")\
            .grid(row=0, column=1, sticky="w", pady=(self._s(10), 0))
        lbl_desc = ctk.CTkLabel(card, text=desc, font=self._fs(11),
            text_color=COLORS["text_dim"], anchor="w",
            wraplength=self._s(560), justify="left")
        lbl_desc.grid(row=1, column=1, sticky="w", pady=(0, self._s(10)))
        btn_run = ctk.CTkButton(card, text="Ejecutar",
            width=self._s(90), height=self._s(28), font=self._fs(12, "bold"),
            fg_color=accent, hover_color=COLORS["purple"], text_color=COLORS["bg"],
            command=command)
        btn_run.grid(row=0, column=2, rowspan=2, padx=self._s(6))

        state = {"collapsed": False}
        def toggle():
            state["collapsed"] = not state["collapsed"]
            if state["collapsed"]: lbl_desc.grid_remove(); btn_run.grid_remove(); chevron.configure(text="▲")
            else: lbl_desc.grid(); btn_run.grid(); chevron.configure(text="▼")
        chevron = ctk.CTkButton(card, text="▼", width=self._s(26), height=self._s(26),
            font=self._fs(10, "bold"), fg_color="transparent",
            hover_color=COLORS["card2"], text_color=COLORS["cyan"], command=toggle)
        chevron.grid(row=0, column=3, rowspan=2, padx=(0, self._s(10)))

    def _metric_card(self, parent, label, col, emoji, accent=None):
        accent = accent or COLORS["cyan"]
        card = ctk.CTkFrame(parent, corner_radius=12, fg_color=COLORS["card"],
                            border_width=1, border_color=COLORS["border"])
        card.grid(row=0, column=col, padx=self._s(8), sticky="ew")
        hd = ctk.CTkFrame(card, fg_color="transparent")
        hd.pack(fill="x", padx=self._s(15), pady=(self._s(15), self._s(5)))
        ctk.CTkLabel(hd, text=f"{emoji}  {label}", font=self._fs(13, "bold"),
            text_color=accent).pack(side="left")
        val = ctk.CTkLabel(card, text="--%", font=self._fs(30, "bold"), text_color=accent)
        val.pack(anchor="w", padx=self._s(15))
        bar = ctk.CTkProgressBar(card, height=self._s(8),
            progress_color=accent, fg_color=COLORS["card2"])
        bar.pack(fill="x", padx=self._s(15), pady=(self._s(5), self._s(5)))
        bar.set(0)
        sub = ctk.CTkLabel(card, text="", font=self._fs(11), text_color=COLORS["text_dim"])
        sub.pack(anchor="w", padx=self._s(15), pady=(0, self._s(15)))
        return {"value": val, "bar": bar, "sub": sub, "accent": accent}

    # =====================================================
    # DASHBOARD
    # =====================================================
    def _page_dashboard(self):
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "Dashboard",
            "Estado general del equipo en tiempo real.",
            "Métricas de CPU, RAM y Disco con indicador de salud. Auto-refresh cada 2s.")

        cards = ctk.CTkFrame(f, fg_color="transparent")
        cards.pack(fill="x", pady=(0, self._s(20)))
        cards.grid_columnconfigure((0, 1, 2), weight=1)
        self.cpu_card  = self._metric_card(cards, "CPU",   0, "🖥", COLORS["cyan"])
        self.ram_card  = self._metric_card(cards, "RAM",   1, "🧠", COLORS["purple"])
        self.disk_card = self._metric_card(cards, "Disco", 2, "💾", COLORS["magenta"])

        hf = ctk.CTkFrame(f, corner_radius=12, fg_color=COLORS["card"],
                          border_width=1, border_color=COLORS["border"])
        hf.pack(fill="x", pady=(0, self._s(20)))
        hf.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(hf, text="SALUD DEL SISTEMA", font=self._fs(11, "bold"),
            text_color=COLORS["text_dim"])\
            .grid(row=0, column=0, columnspan=2, sticky="w",
                  padx=self._s(20), pady=(self._s(15), self._s(5)))
        self.health_score = ctk.CTkLabel(hf, text="--",
            font=self._fs(42, "bold"), text_color=COLORS["cyan"])
        self.health_score.grid(row=1, column=0, padx=self._s(20), pady=(0, self._s(15)))
        self.health_status = ctk.CTkLabel(hf, text="Calculando...",
            font=self._fs(18), text_color=COLORS["text"])
        self.health_status.grid(row=1, column=1, sticky="w", pady=(0, self._s(15)))

        ic = ctk.CTkFrame(f, corner_radius=12, fg_color=COLORS["card"],
                          border_width=1, border_color=COLORS["border"])
        ic.pack(fill="x", pady=(0, self._s(20)))
        ctk.CTkLabel(ic, text="INFORMACIÓN DEL SISTEMA", font=self._fs(11, "bold"),
            text_color=COLORS["text_dim"])\
            .pack(anchor="w", padx=self._s(20), pady=(self._s(15), self._s(10)))
        self.info_box = ctk.CTkTextbox(ic, height=self._s(140),
            font=ctk.CTkFont(family="Consolas", size=self._s(12)),
            fg_color=COLORS["bg"], text_color=COLORS["text"], border_width=0)
        self.info_box.pack(fill="x", padx=self._s(20), pady=(0, self._s(15)))

        qk = ctk.CTkFrame(f, corner_radius=12, fg_color=COLORS["card"],
                          border_width=1, border_color=COLORS["border"])
        qk.pack(fill="x")
        ctk.CTkLabel(qk, text="ACCIONES RÁPIDAS", font=self._fs(11, "bold"),
            text_color=COLORS["text_dim"])\
            .pack(anchor="w", padx=self._s(20), pady=(self._s(15), self._s(5)))
        ctk.CTkButton(qk, text="📄  Generar informe JSON",
            height=self._s(38), font=self._fs(13, "bold"),
            fg_color=COLORS["green"], hover_color=COLORS["purple"],
            text_color=COLORS["bg"], command=self._act_report)\
            .pack(anchor="w", padx=self._s(20), pady=(0, self._s(8)))
        ctk.CTkButton(qk, text="🌐  Generar informe HTML (visual)",
            height=self._s(38), font=self._fs(13, "bold"),
            fg_color=COLORS["cyan"], hover_color=COLORS["blue"],
            text_color=COLORS["bg"], command=self._act_html_report)\
            .pack(anchor="w", padx=self._s(20), pady=(0, self._s(18)))

        self._refresh_dashboard()

    def _refresh_dashboard(self):
        if self.current_page != "dashboard": return
        try:
            info = SystemInfo.get_info()
            health = HealthAnalyzer.calculate(info)
            for card, pct, subtext in [
                (self.cpu_card,  info["cpu_usage"], f"{info['cpu_cores']} núcleos"),
                (self.ram_card,  info["ram_usage"],
                 f"{info['ram_free_gb']} GB libres de {info['ram_total_gb']} GB"),
                (self.disk_card, info["disk_usage"],
                 f"{info['disk_free_gb']} GB libres de {info['disk_total_gb']} GB")]:
                c = (COLORS["green"] if pct < 60 else
                     COLORS["yellow"] if pct <= 80 else COLORS["red"])
                card["value"].configure(text=f"{pct:.1f}%", text_color=c)
                card["bar"].configure(progress_color=c); card["bar"].set(pct / 100)
                card["sub"].configure(text=subtext)
            self.health_score.configure(text=f"{health['score']}", text_color=health["color"])
            self.health_status.configure(text=f"{health['status']}  ·  {info['os']}",
                                        text_color=health["color"])
            self.info_box.configure(state="normal"); self.info_box.delete("1.0", "end")
            self.info_box.insert("1.0",
                f"Host:       {info['hostname']}\n"
                f"SO:         {info['os']}\n"
                f"Admin:      {'Sí' if info['is_admin'] else 'No'}\n"
                f"IP pública: {NetworkManager.public_ip()}\n"
                f"Timestamp:  {info['timestamp']}\n")
            self.info_box.configure(state="disabled")
        except Exception as e:
            self._log(f"Dashboard error: {e}", "err")
        self._dashboard_job = self.after(2000, self._refresh_dashboard)

    def _act_report(self):
        self._run_async(ReportGenerator.generate,
            lambda r: self._log(f"Informe JSON: {r}", "ok"))

    def _act_html_report(self):
        self._log("Generando reporte HTML...", "info")
        def done(p):
            self._log(f"✓ HTML: {p}", "ok")
            try: os.startfile(p)
            except Exception: pass
        self._run_async(HTMLReport.generate, done)

    # =====================================================
    # MONITOR
    # =====================================================
    def _page_monitor(self):
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "Monitor en vivo",
            "Métricas del sistema actualizadas cada segundo.",
            "CPU por núcleo, RAM, Swap, disco I/O, red y temperaturas (si el hardware las expone).")

        cpu_card = ctk.CTkFrame(f, corner_radius=12, fg_color=COLORS["card"],
                                border_width=1, border_color=COLORS["border"])
        cpu_card.pack(fill="x", pady=(0, self._s(12)))
        ctk.CTkLabel(cpu_card, text="CPU · POR NÚCLEO", font=self._fs(11, "bold"),
            text_color=COLORS["cyan"], anchor="w")\
            .pack(anchor="w", padx=self._s(18), pady=(self._s(12), self._s(6)))
        self.mon_cores_container = ctk.CTkFrame(cpu_card, fg_color="transparent")
        self.mon_cores_container.pack(fill="x", padx=self._s(18), pady=(0, self._s(14)))
        self.mon_cpu_bars = []
        cores = psutil.cpu_count(logical=True) or 1
        for i in range(cores):
            row = ctk.CTkFrame(self.mon_cores_container, fg_color="transparent")
            row.pack(fill="x", pady=1)
            ctk.CTkLabel(row, text=f"C{i:02d}", font=self._fs(10),
                text_color=COLORS["text_dim"], width=self._s(36), anchor="w")\
                .pack(side="left")
            bar = ctk.CTkProgressBar(row, height=self._s(12),
                progress_color=COLORS["green"], fg_color=COLORS["card2"])
            bar.pack(side="left", fill="x", expand=True, padx=self._s(6)); bar.set(0)
            lbl = ctk.CTkLabel(row, text="  0%", font=self._fs(10, "bold"),
                text_color=COLORS["text"], width=self._s(50), anchor="e")
            lbl.pack(side="right")
            self.mon_cpu_bars.append({"bar": bar, "lbl": lbl})

        grid = ctk.CTkFrame(f, fg_color="transparent")
        grid.pack(fill="x", pady=(0, self._s(12)))
        grid.grid_columnconfigure((0, 1, 2), weight=1)
        self.mon_ram_card  = self._metric_card(grid, "RAM",   0, "🧠", COLORS["purple"])
        self.mon_disk_card = self._metric_card(grid, "Disco", 1, "💾", COLORS["cyan"])
        self.mon_net_card  = self._metric_card(grid, "Red",   2, "🌐", COLORS["magenta"])

        tc = ctk.CTkFrame(f, corner_radius=12, fg_color=COLORS["card"],
                          border_width=1, border_color=COLORS["border"])
        tc.pack(fill="x", pady=(0, self._s(12)))
        ctk.CTkLabel(tc, text="TEMPERATURAS", font=self._fs(11, "bold"),
            text_color=COLORS["orange"], anchor="w")\
            .pack(anchor="w", padx=self._s(18), pady=(self._s(12), self._s(6)))
        self.mon_temp_label = ctk.CTkLabel(tc, text="Consultando...",
            font=self._fs(13), text_color=COLORS["text_dim"],
            anchor="w", justify="left")
        self.mon_temp_label.pack(anchor="w", padx=self._s(18), pady=(0, self._s(14)))

        pc = ctk.CTkFrame(f, corner_radius=12, fg_color=COLORS["card"],
                          border_width=1, border_color=COLORS["border"])
        pc.pack(fill="x", pady=(0, self._s(12)))
        ctk.CTkLabel(pc, text="TOP 5 PROCESOS (RAM)", font=self._fs(11, "bold"),
            text_color=COLORS["purple"], anchor="w")\
            .pack(anchor="w", padx=self._s(18), pady=(self._s(12), self._s(6)))
        self.mon_proc_label = ctk.CTkLabel(pc, text="Calculando...",
            font=ctk.CTkFont(family="Consolas", size=self._s(12)),
            text_color=COLORS["text"], anchor="w", justify="left")
        self.mon_proc_label.pack(anchor="w", padx=self._s(18), pady=(0, self._s(14)))

        MonitorHelper._last_net  = psutil.net_io_counters()
        MonitorHelper._last_disk = None
        try: MonitorHelper._last_disk = psutil.disk_io_counters()
        except Exception: pass
        MonitorHelper._last_time = time.time()

        self._refresh_monitor()

    def _refresh_monitor(self):
        if self.current_page != "monitor": return
        try:
            s = MonitorHelper.snapshot()
            for i, pct in enumerate(s["cpu_pcts"]):
                if i < len(self.mon_cpu_bars):
                    c = (COLORS["green"] if pct < 60 else
                         COLORS["yellow"] if pct <= 80 else COLORS["red"])
                    self.mon_cpu_bars[i]["bar"].configure(progress_color=c)
                    self.mon_cpu_bars[i]["bar"].set(pct / 100)
                    self.mon_cpu_bars[i]["lbl"].configure(text=f"{pct:>4.0f}%", text_color=c)

            mem = s["mem"]
            self.mon_ram_card["value"].configure(text=f"{mem.percent:.1f}%",
                text_color=COLORS["purple"])
            self.mon_ram_card["bar"].set(mem.percent / 100)
            self.mon_ram_card["sub"].configure(
                text=f"{round(mem.available/(1024**3),2)} GB libres · Swap {s['swap'].percent:.0f}%")

            dr, dw = s["disk_read_mbs"], s["disk_write_mbs"]
            self.mon_disk_card["value"].configure(text=f"{dr+dw:.1f} MB/s",
                text_color=COLORS["cyan"])
            self.mon_disk_card["bar"].set(min((dr+dw)/100, 1.0))
            self.mon_disk_card["sub"].configure(text=f"↓ {dr:.1f} · ↑ {dw:.1f} MB/s")

            nd, nu = s["net_down_kbs"], s["net_up_kbs"]
            self.mon_net_card["value"].configure(text=f"{nd+nu:.0f} KB/s",
                text_color=COLORS["magenta"])
            self.mon_net_card["bar"].set(min((nd+nu)/10000, 1.0))
            self.mon_net_card["sub"].configure(text=f"↓ {nd:.0f} · ↑ {nu:.0f} KB/s")

            temps = s["temps"]
            if temps:
                lines = []
                for name, entries in temps.items():
                    for e in entries:
                        v = e.current
                        c = "🟢" if v < 60 else "🟡" if v < 80 else "🔴"
                        lines.append(f"{c} {name} {e.label or ''}: {v:.1f}°C")
                self.mon_temp_label.configure(text="\n".join(lines),
                                              text_color=COLORS["text"])
            else:
                self.mon_temp_label.configure(
                    text="Sin sensores expuestos por el sistema (común en Windows; "
                         "requiere OpenHardwareMonitor o similar).",
                    text_color=COLORS["text_dim"])

            procs = []
            for p in psutil.process_iter(["pid","name","memory_info"]):
                try: procs.append((p.info["pid"], p.info["name"],
                                   p.info["memory_info"].rss / (1024*1024)))
                except Exception: pass
            procs.sort(key=lambda x: x[2], reverse=True)
            lines = [f"{'PID':<8} {'Nombre':<28} {'RAM':>10}"]
            for pid, name, mb in procs[:5]:
                lines.append(f"{pid:<8} {str(name)[:26]:<28} {mb:>8.1f} MB")
            self.mon_proc_label.configure(text="\n".join(lines))
        except Exception as e:
            self._log(f"Monitor error: {e}", "err")
        self._monitor_job = self.after(1000, self._refresh_monitor)

    # =====================================================
    # CLEANER
    # =====================================================
    def _page_cleaner(self):
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "Limpieza & Espacio",
            "Libera espacio en disco.",
            "Cada tarjeta se puede colapsar con ▼. Ninguna toca documentos "
            "(excepto Descargas >30 días, que pide confirmación).")

        self._action_card(f, "Temporales (TEMP)", "Archivos temporales de Windows y apps.",
            self._act_clean_temp, "🧹", COLORS["cyan"])
        self._action_card(f, "Papelera de Reciclaje", "Elimina definitivamente lo borrado.",
            self._act_clean_recycle, "🗑", COLORS["magenta"])
        self._action_card(f, "Caché de Navegadores", "Chrome, Edge y Firefox.",
            self._act_clean_browsers, "🌐", COLORS["cyan"])
        self._action_card(f, "Shaders DirectX + Crash Dumps", "Libera MB tras juegos/apps con fallos.",
            self._act_clean_shaders, "🎮", COLORS["purple"])
        self._action_card(f, "Prefetch y Logs", "Windows los regenera al reiniciar.",
            self._act_clean_prefetch, "📝", COLORS["cyan"])
        self._action_card(f, "Actualizaciones antiguas (DISM)",
            "Solo componentes obsoletos. Tarda minutos.", self._act_clean_dism, "♻", COLORS["orange"])
        self._action_card(f, "Descargas >30 días",
            "Borra .exe/.msi/.iso/.zip antiguos de Descargas. Pide confirmación.",
            self._act_clean_downloads, "📥", COLORS["yellow"])
        self._action_card(f, "Top 20 Archivos Grandes",
            "Encuentra los archivos más pesados (>100 MB) de tu perfil.",
            self._act_clean_bigfiles, "📊", COLORS["yellow"])
        self._action_card(f, "Reconstruir Caché Fuentes + Iconos",
            "Soluciona iconos borrosos o texto mal renderizado.",
            self._act_clean_rebuild_cache, "🔨", COLORS["orange"])

        ctk.CTkButton(f, text="🚀  LIMPIEZA COMPLETA", height=self._s(48),
            font=self._fs(15, "bold"), fg_color=COLORS["green"],
            hover_color=COLORS["purple"], text_color=COLORS["bg"],
            command=self._act_clean_full)\
            .pack(fill="x", pady=(self._s(20), self._s(5)))

    def _act_clean_temp(self):
        self._run_async(Cleaner.clean_temp,
            lambda r: self._log(f"TEMP: {r} archivos.", "ok"))
    def _act_clean_recycle(self):
        self._run_async(Cleaner.clean_recycle, lambda r: self._log(str(r), "ok"))
    def _act_clean_browsers(self):
        self._run_async(Cleaner.clean_browsers,
            lambda r: self._log(f"Navegadores: {r}.", "ok"))
    def _act_clean_shaders(self):
        def w(): return DeepCleaner.clean_shaders(), DeepCleaner.clean_dumps()
        self._run_async(w, lambda r: self._log(f"Shaders: {r[0]} · Dumps: {r[1]}.", "ok"))
    def _act_clean_prefetch(self):
        def w(): return Cleaner.clean_prefetch(), Cleaner.clean_logs()
        self._run_async(w, lambda r: self._log(f"Prefetch: {r[0]} · Logs: {r[1]}.", "ok"))
    def _act_clean_dism(self):
        self._log("DISM cleanup (minutos)...", "info")
        self._run_async(DeepCleaner.clean_windows_update,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_clean_downloads(self):
        if not messagebox.askyesno("Confirmar",
            "Se borrarán .exe/.msi/.iso/.zip de Descargas con más de 30 días."): return
        self._run_async(lambda: Cleaner.clean_old_downloads(30),
            lambda r: self._log(f"Eliminados {r[0]} ({r[1]} MB).", "ok"))
    def _act_clean_bigfiles(self):
        self._log("Buscando archivos >100 MB...", "info")
        def w():
            files = BigFilesFinder.find(limit=20, min_mb=100)
            if not files: return "Sin archivos >100 MB."
            lines = [f"{'Tamaño':>10}  Archivo", "-" * 110]
            for path, sz in files:
                lines.append(f"{sz/(1024*1024):>8.1f} MB  {path[:95]}")
            return "\n".join(lines)
        self._run_async(w, lambda r: self._log(r, "ok"))
    def _act_clean_rebuild_cache(self):
        self._log("Reconstruyendo cachés...", "info")
        def w():
            _, m1 = CacheRebuilder.rebuild_font_cache()
            _, m2 = CacheRebuilder.rebuild_icon_cache()
            return f"{m1}\n{m2}"
        self._run_async(w, lambda r: self._log(r, "ok"))
    def _act_clean_full(self):
        self._log("Limpieza completa...", "info")
        def w():
            return (Cleaner.clean_temp(), Cleaner.clean_browsers(),
                    DeepCleaner.clean_shaders(), Cleaner.clean_prefetch(),
                    Cleaner.clean_recycle())
        self._run_async(w, lambda r: self._log(
            f"TEMP:{r[0]} · Nav:{r[1]} · Shaders:{r[2]} · Pref:{r[3]} · {r[4]}", "ok"))

    # =====================================================
    # PERFORMANCE
    # =====================================================
    def _page_perf(self):
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "Rendimiento & Reparación",
            "Ajustes de velocidad, salud y reparación.",
            "SFC y DISM tardan minutos y requieren Admin.")

        # Presets
        preset = ctk.CTkFrame(f, corner_radius=12, fg_color=COLORS["card"],
                              border_width=1, border_color=COLORS["cyan"])
        preset.pack(fill="x", pady=(0, self._s(14)))
        ctk.CTkLabel(preset, text="⚡ PRESETS 1-CLICK",
            font=self._fs(12, "bold"), text_color=COLORS["cyan"], anchor="w")\
            .pack(anchor="w", padx=self._s(18), pady=(self._s(12), self._s(4)))
        ctk.CTkLabel(preset,
            text="Aplica un conjunto de ajustes recomendados según el uso del PC.",
            font=self._fs(11), text_color=COLORS["text_dim"], anchor="w")\
            .pack(anchor="w", padx=self._s(18), pady=(0, self._s(8)))
        btns = ctk.CTkFrame(preset, fg_color="transparent")
        btns.pack(fill="x", padx=self._s(18), pady=(0, self._s(14)))
        ctk.CTkButton(btns, text="🎮 Gaming", width=self._s(140), height=self._s(36),
            font=self._fs(13, "bold"), fg_color=COLORS["purple"],
            hover_color=COLORS["magenta"], text_color=COLORS["bg"],
            command=self._act_preset_gaming).pack(side="left", padx=(0, self._s(8)))
        ctk.CTkButton(btns, text="💼 Trabajo", width=self._s(140), height=self._s(36),
            font=self._fs(13, "bold"), fg_color=COLORS["cyan"],
            hover_color=COLORS["blue"], text_color=COLORS["bg"],
            command=self._act_preset_work).pack(side="left", padx=(0, self._s(8)))
        ctk.CTkButton(btns, text="🔋 Batería", width=self._s(140), height=self._s(36),
            font=self._fs(13, "bold"), fg_color=COLORS["yellow"],
            hover_color=COLORS["orange"], text_color=COLORS["bg"],
            command=self._act_preset_battery).pack(side="left")

        self._action_card(f, "🛡 Crear Punto de Restauración",
            "Backup del sistema ANTES de optimizar. Muy recomendado.",
            self._act_perf_restore, "🛡", COLORS["green"])
        self._action_card(f, "Plan Máximo Rendimiento", "Desbloquea el plan Ultimate.",
            self._act_perf_ultimate, "⚡", COLORS["yellow"])
        self._action_card(f, "TRIM / Optimización SSD", "Envía TRIM al C:.",
            self._act_perf_trim, "💾", COLORS["cyan"])
        self._action_card(f, "Optimizar Pila TCP", "Auto-tuning recomendado.",
            self._act_perf_tcp, "🌐", COLORS["blue"])
        self._action_card(f, "SFC /scannow", "Repara archivos dañados de Windows.",
            self._act_perf_sfc, "🔧", COLORS["orange"])
        self._action_card(f, "DISM RestoreHealth", "Repara componentes. Necesita internet.",
            self._act_perf_dism, "🛠", COLORS["orange"])
        self._action_card(f, "Diagnóstico S.M.A.R.T.", "Salud del disco.",
            self._act_perf_smart, "📊", COLORS["purple"])
        self._action_card(f, "Desactivar Telemetría", "Detiene servicios de rastreo.",
            self._act_perf_telemetry, "🕵", COLORS["magenta"])
        self._action_card(f, "Desactivar GameDVR / Xbox Bar",
            "Libera RAM y CPU en juegos. Ideal para gaming.",
            self._act_perf_gamedvr, "🎮", COLORS["purple"])
        self._action_card(f, "Estado de Windows Update",
            "Comprueba si hay actualizaciones pendientes.",
            self._act_perf_wu, "🔄", COLORS["blue"])

    def _act_perf_restore(self):
        self._log("Creando punto de restauración...", "info")
        self._run_async(RestorePoint.create,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_perf_ultimate(self):
        self._run_async(PerformanceTweaks.enable_ultimate,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_perf_trim(self):
        self._run_async(PerformanceTweaks.run_trim,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_perf_tcp(self):
        self._run_async(PerformanceTweaks.optimize_tcp,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_perf_sfc(self):
        self._log("SFC (minutos)...", "info")
        self._run_async(RepairManager.run_sfc, lambda r: self._log(str(r), "ok"))
    def _act_perf_dism(self):
        self._log("DISM (minutos)...", "info")
        self._run_async(RepairManager.run_dism, lambda r: self._log(str(r), "ok"))
    def _act_perf_smart(self):
        def w():
            d = RepairManager.check_smart()
            if not d: return "Sin datos S.M.A.R.T."
            lines = [f"{'Disco':<30} {'Tipo':<10} {'Salud':<12} Estado", "-"*80]
            for x in d:
                lines.append(f"{str(x.get('FriendlyName','?'))[:28]:<30} "
                             f"{str(x.get('MediaType','?')):<10} "
                             f"{str(x.get('HealthStatus','?')):<12} "
                             f"{str(x.get('OperationalStatus','?'))}")
            return "\n".join(lines)
        self._run_async(w, lambda r: self._log(r, "ok"))
    def _act_perf_telemetry(self):
        self._run_async(PerformanceTweaks.disable_telemetry,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_perf_gamedvr(self):
        self._run_async(GamingTweaks.disable_gamedvr,
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_perf_wu(self):
        self._log("Consultando Windows Update (~20s)...", "info")
        self._run_async(WindowsUpdateStatus.get_status,
            lambda r: self._log(str(r), "ok"))
    def _act_preset_gaming(self):
        if not messagebox.askyesno("Preset Gaming",
            "Plan energía + GameDVR off + Telemetría off + TCP + Xbox services → manual\n\n¿Continuar?"):
            return
        self._log("Aplicando preset GAMING...", "info")
        self._run_async(PerformancePresets.apply_gaming,
            lambda r: self._log("\n" + str(r), "ok"))
    def _act_preset_work(self):
        if not messagebox.askyesno("Preset Trabajo",
            "Plan Balanced + Telemetría off + TCP + Fax/RetailDemo/WMPNetwork → disabled\n\n¿Continuar?"):
            return
        self._log("Aplicando preset TRABAJO...", "info")
        self._run_async(PerformancePresets.apply_work,
            lambda r: self._log("\n" + str(r), "ok"))
    def _act_preset_battery(self):
        if not messagebox.askyesno("Preset Batería",
            "Plan Ahorro + servicios de fondo pesados → disabled\n\n¿Continuar?"):
            return
        self._log("Aplicando preset BATERÍA...", "info")
        self._run_async(PerformancePresets.apply_battery,
            lambda r: self._log("\n" + str(r), "ok"))

    # =====================================================
    # PROGRAMS
    # =====================================================
    def _page_programs(self):
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "Programas & Arranque",
            "Gestiona qué se inicia con Windows y desinstala apps.",
            "El inicio automático afecta al tiempo de arranque.")
        self._action_card(f, "Ver programas de inicio", "Entradas de Usuario y Sistema.",
            self._act_prog_list_startup, "🚀", COLORS["cyan"])
        self._action_card(f, "Quitar programa del inicio", "Elimina una entrada por nombre.",
            self._act_prog_remove_startup, "❌", COLORS["magenta"])
        self._action_card(f, "Desinstalar aplicaciones", "Lista de programas instalados.",
            self._act_prog_uninstall, "📦", COLORS["purple"])

    def _act_prog_list_startup(self):
        def w():
            apps = AppManager.get_startup()
            if not apps: return "Sin entradas."
            lines = [f"{'Ámbito':<10} {'Nombre':<30} Comando", "-"*90]
            for a in apps:
                lines.append(f"{a['scope']:<10} {a['name'][:28]:<30} {a['cmd'][:40]}")
            return "\n".join(lines)
        self._run_async(w, lambda r: self._log(r, "ok"))
    def _act_prog_remove_startup(self):
        n = simpledialog.askstring("Quitar del inicio", "Nombre exacto:", parent=self)
        if not n: return
        sc = simpledialog.askstring("Ámbito", "'Usuario' o 'Sistema':",
            initialvalue="Usuario", parent=self) or "Usuario"
        self._run_async(lambda: AppManager.remove_startup(n, sc.strip()),
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_prog_uninstall(self):
        def w(): return AppManager.get_installed()[:50]
        def done(apps):
            if not apps:
                self._log("Sin apps.", "warn"); return
            self._log("\n".join(f"{i+1}. {a['name']}" for i,a in enumerate(apps)), "ok")
            idx = simpledialog.askinteger("Desinstalar",
                f"Número (1-{len(apps)}):", minvalue=1, maxvalue=len(apps), parent=self)
            if idx:
                ok, msg = AppManager.uninstall(apps[idx-1]["cmd"])
                self._log(str(msg), "ok" if ok else "warn")
        self._run_async(w, done)

    # =====================================================
    # RAM
    # =====================================================
    def _page_ram(self):
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "Memoria RAM",
            "Analiza y libera memoria de forma REAL.",
            "Recorte de working sets + purga de Standby List + limpieza de File Cache.")

        pid_info = ctk.CTkFrame(f, corner_radius=10, fg_color=COLORS["card"],
                                border_width=1, border_color=COLORS["yellow"])
        pid_info.pack(fill="x", pady=(0, self._s(16)))
        ctk.CTkLabel(pid_info, text="ℹ️  ¿Qué es un PID?",
            font=self._fs(13, "bold"), text_color=COLORS["yellow"], anchor="w")\
            .pack(fill="x", padx=self._s(18), pady=(self._s(12), self._s(2)))
        ctk.CTkLabel(pid_info,
            text=("PID = Process ID. Número único que Windows asigna a cada programa. "
                  "Sirve para identificar y cerrar un proceso específico. "
                  "Usa 'Top 15' para verlos, luego 'Terminar por PID'."),
            font=self._fs(12), text_color=COLORS["text_dim"],
            wraplength=self._s(840), justify="left", anchor="w")\
            .pack(fill="x", padx=self._s(18), pady=(0, self._s(12)))

        self.ram_cards = ctk.CTkFrame(f, fg_color="transparent")
        self.ram_cards.pack(fill="x", pady=(0, self._s(16)))
        self.ram_cards.grid_columnconfigure((0, 1), weight=1)
        self.ram_phys_card = self._metric_card(self.ram_cards, "RAM Física", 0, "🧠", COLORS["cyan"])
        self.ram_swap_card = self._metric_card(self.ram_cards, "Swap", 1, "💽", COLORS["magenta"])

        self._action_card(f, "Top 15 Procesos por RAM", "Consumo + PID en MB.",
            self._act_ram_top, "📊", COLORS["cyan"])
        self._action_card(f, "Optimizar RAM (REAL)", "Working Sets + Standby + File Cache.",
            self._act_ram_optimize, "✨", COLORS["green"])
        self._action_card(f, "Terminar Proceso por PID", "Pide un PID de la lista.",
            self._act_ram_kill, "❌", COLORS["red"])
        self._action_card(f, "Terminar Árbol de Procesos",
            "Mata el proceso Y sus hijos (apps colgadas).",
            self._act_ram_killtree, "🌳", COLORS["orange"])
        self._action_card(f, "Diagnóstico de Presión de Memoria", "Analiza Swap vs RAM.",
            self._act_ram_diag, "🩺", COLORS["purple"])

        self._refresh_ram_metrics()

    def _refresh_ram_metrics(self):
        if self.current_page != "ram": return
        try:
            mem = psutil.virtual_memory(); swap = psutil.swap_memory()
            for card, pct, sub in [
                (self.ram_phys_card, mem.percent,
                 f"{round(mem.available/(1024**3),2)} GB libres de {round(mem.total/(1024**3),2)} GB"),
                (self.ram_swap_card, swap.percent,
                 f"{round(swap.free/(1024**3),2)} GB libres de {round(swap.total/(1024**3),2)} GB")]:
                c = (COLORS["green"] if pct < 60 else
                     COLORS["yellow"] if pct <= 80 else COLORS["red"])
                card["value"].configure(text=f"{pct:.1f}%", text_color=c)
                card["bar"].configure(progress_color=c); card["bar"].set(pct / 100)
                card["sub"].configure(text=sub)
        except Exception: pass
        self._ram_job = self.after(2000, self._refresh_ram_metrics)

    def _act_ram_top(self):
        def w():
            procs = []
            for p in psutil.process_iter(["pid","name","memory_info"]):
                try: procs.append((p.info["pid"], p.info["name"], p.info["memory_info"].rss))
                except Exception: pass
            procs.sort(key=lambda x: x[2], reverse=True)
            lines = [f"{'PID':<8} {'Nombre':<32} {'RAM':>10}", "-"*55]
            for pid, name, rss in procs[:15]:
                lines.append(f"{pid:<8} {str(name)[:30]:<32} {round(rss/(1024*1024),2):>8} MB")
            return "\n".join(lines)
        self._run_async(w, lambda r: self._log(r, "ok"))
    def _act_ram_optimize(self):
        self._log("Optimización REAL de RAM...", "info")
        def done(res):
            lines = [
                f"Procesos recortados: {res['trimmed']}",
                f"Standby List:    {'✓' if res['standby'] else '✗ (admin)'}",
                f"File Cache:      {'✓' if res['filecache'] else '✗ (admin)'}",
                f"RAM antes:   {res['before_gb']} GB",
                f"RAM después: {res['after_gb']} GB",
                f"Liberado:    {res['freed_mb']} MB"]
            if res["needs_admin"]: lines.append("⚠ Necesita Admin para efecto completo.")
            self._log("\n".join(lines), "ok")
            self._refresh_ram_metrics()
        self._run_async(optimize_ram_real, done)
    def _act_ram_kill(self):
        pid = simpledialog.askinteger("Terminar Proceso",
            "PID (ver 'Top 15'):", parent=self)
        if not pid: return
        def w():
            try:
                p = psutil.Process(pid); n = p.name(); p.terminate()
                return True, f"{n} ({pid}) finalizado."
            except Exception as e: return False, str(e)
        self._run_async(w, lambda r: self._log(r[1], "ok" if r[0] else "err"))
    def _act_ram_killtree(self):
        pid = simpledialog.askinteger("Terminar árbol",
            "PID raíz (ver 'Top 15'):", parent=self)
        if not pid: return
        self._run_async(lambda: ProcessKiller.kill_tree(pid),
            lambda r: self._log(str(r[1]), "ok" if r[0] else "err"))
    def _act_ram_diag(self):
        mem = psutil.virtual_memory(); swap = psutil.swap_memory()
        a = "⚠ ALTO" if swap.percent > 75 else "✓ NORMAL"
        self._log(f"RAM: {round(mem.used/(1024**3),2)}/{round(mem.total/(1024**3),2)} GB "
                  f"({mem.percent}%)\nSwap: {round(swap.used/(1024**3),2)}/"
                  f"{round(swap.total/(1024**3),2)} GB ({swap.percent}%)\n"
                  f"Diagnóstico: {a}", "ok" if swap.percent <= 75 else "warn")

    # =====================================================
    # NETWORK
    # =====================================================
    def _page_network(self):
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "Red & DNS",
            "Diagnóstico de conexión y ajustes DNS.",
            "Cloudflare (1.1.1.1) mejora la resolución de dominios.")
        self._action_card(f, "Diagnóstico IPs y Latencia", "IP local, pública y pings.",
            self._act_net_diag, "🔍", COLORS["cyan"])
        self._action_card(f, "Vaciar Caché DNS", "Útil tras cambiar DNS.",
            self._act_net_flush, "🧹", COLORS["purple"])
        self._action_card(f, "DNS Cloudflare", "1.1.1.1 / 1.0.0.1.",
            self._act_net_dns, "⚡", COLORS["yellow"])
        self._action_card(f, "Test de Velocidad", "Descarga, subida y ping.",
            self._act_net_speed, "📶", COLORS["magenta"])

    def _act_net_diag(self):
        def w():
            return (NetworkManager.local_ip(), NetworkManager.public_ip(),
                    NetworkManager.ping("8.8.8.8"), NetworkManager.ping("1.1.1.1"))
        def done(r):
            self._log(f"IP Local: {r[0]}\nIP Pública: {r[1]}\n"
                      f"Ping Google: {r[2]} ms\nPing Cloudflare: {r[3]} ms", "ok")
        self._run_async(w, done)
    def _act_net_flush(self):
        self._run_async(NetworkManager.flush_dns,
            lambda ok: self._log("DNS flushed." if ok else "Error.", "ok" if ok else "err"))
    def _act_net_dns(self):
        a = simpledialog.askstring("Cambiar DNS",
            "Adaptador (Wi-Fi, Ethernet...):", initialvalue="Wi-Fi", parent=self)
        if not a: return
        self._run_async(lambda: NetworkManager.set_fast_dns(a),
            lambda r: self._log(str(r[1]), "ok" if r[0] else "warn"))
    def _act_net_speed(self):
        self._log("Midiendo velocidad...", "info")
        def done(r):
            if r.get("success"):
                self._log(f"↓ {r['download']} Mbps  ↑ {r['upload']} Mbps  ping {r['ping']} ms", "ok")
            else:
                self._log(f"Error: {r.get('error')}", "err")
        self._run_async(NetworkManager.speedtest, done)

    # =====================================================
    # DIAGNÓSTICO
    # =====================================================
    def _page_diagnose(self):
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "Diagnóstico",
            "Errores del sistema y servicios de Windows.",
            "Consulta el registro de eventos y activa/desactiva servicios conocidos.")

        self._action_card(f, "Errores recientes (últimos 7 días)",
            "Muestra errores críticos del registro de eventos de Windows.",
            self._act_diag_events, "⚠", COLORS["yellow"])
        self._action_card(f, "Servicios comunes de Windows",
            "Ver y cambiar el estado de servicios seguros (telemetría, Xbox, etc.).",
            self._act_diag_services, "⚙", COLORS["cyan"])

    def _act_diag_events(self):
        self._log("Leyendo Event Log (~15s)...", "info")
        self._run_async(EventLogAnalyzer.get_errors, lambda r: self._log(r, "ok"))

    def _act_diag_services(self):
        def w():
            lines = [f"{'Servicio':<22} {'Descripción':<26} {'Estado':<10} Inicio"]
            lines.append("-" * 78)
            for name, desc in ServiceManager.SAFE_SERVICES.items():
                state, start = ServiceManager.get_status(name)
                lines.append(f"{name:<22} {desc[:24]:<26} {state:<10} {start}")
            return "\n".join(lines)
        def done(text):
            self._log(text, "ok")
            name = simpledialog.askstring("Modificar servicio",
                "Nombre del servicio (ej: SysMain) o vacío para cerrar:", parent=self)
            if not name: return
            mode = simpledialog.askstring("Modo",
                "auto / manual / disabled:", initialvalue="disabled", parent=self)
            if not mode: return
            ok, msg = ServiceManager.set_start_type(name.strip(), mode.strip().lower())
            self._log(str(msg), "ok" if ok else "warn")
        self._run_async(w, done)

    # =====================================================
    # AI HUB
    # =====================================================
    def _page_ai(self):
        self._ai_status = {}
        f = ctk.CTkScrollableFrame(self.page_container, corner_radius=0, fg_color="transparent")
        f.pack(fill="both", expand=True)
        self._page_header(f, "AI Hub · Multi-Provider",
            "Configura varias IA y prueba cuál funciona en tiempo real.",
            "Cada tarjeta guarda su estado. Pulsa 'Probar' para verificar. "
            "Usa '+ Añadir IA' para agregar cualquier API compatible.")

        store  = AIStore.load()
        active = store.get("active")

        diag = ctk.CTkFrame(f, corner_radius=12, fg_color=COLORS["card"],
                            border_width=2, border_color=COLORS["purple"])
        diag.pack(fill="x", pady=(0, self._s(16)))
        diag.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(diag, text="✨ DIAGNÓSTICO DEL EQUIPO CON IA",
            font=self._fs(13, "bold"), text_color=COLORS["purple"])\
            .grid(row=0, column=0, sticky="w", padx=self._s(18),
                  pady=(self._s(15), self._s(5)))
        ctk.CTkLabel(diag,
            text=(f"Activo: {store['providers'].get(active,{}).get('label',active)}"
                  if active else "Sin proveedor activo"),
            font=self._fs(12), text_color=COLORS["text_dim"])\
            .grid(row=1, column=0, sticky="w", padx=self._s(18), pady=(0, self._s(15)))
        ctk.CTkButton(diag, text="Solicitar diagnóstico",
            font=self._fs(13, "bold"), fg_color=COLORS["purple"],
            hover_color=COLORS["magenta"], text_color=COLORS["bg"],
            height=self._s(34), command=self._act_ai_diag)\
            .grid(row=0, column=1, rowspan=2, sticky="e",
                  padx=self._s(18), pady=self._s(15))

        add_row = ctk.CTkFrame(f, fg_color="transparent")
        add_row.pack(fill="x", pady=(0, self._s(10)))
        ctk.CTkButton(add_row, text="➕  Añadir IA personalizada",
            font=self._fs(13, "bold"), fg_color=COLORS["cyan"],
            hover_color=COLORS["blue"], text_color=COLORS["bg"],
            height=self._s(38), command=self._act_add_provider)\
            .pack(side="left")
        ctk.CTkLabel(add_row,
            text="  Endpoint compatible con OpenAI/Gemini/Anthropic/Ollama",
            font=self._fs(11), text_color=COLORS["text_dim"]).pack(side="left")

        for pid, cfg in store["providers"].items():
            self._build_provider_card(f, pid, cfg, pid == active)

    def _build_provider_card(self, parent, pid, cfg, is_active):
        label    = cfg.get("label", pid)
        kind     = cfg.get("kind", "openai")
        endpoint = cfg.get("endpoint", "")
        model    = cfg.get("model", "")
        api_key  = cfg.get("api_key", "")
        last     = cfg.get("last_test")

        card = ctk.CTkFrame(parent, corner_radius=10, fg_color=COLORS["card"],
                            border_width=2,
                            border_color=(COLORS["green"] if is_active else COLORS["border"]))
        card.pack(fill="x", pady=self._s(4))
        card.grid_columnconfigure(1, weight=1)

        hd = ctk.CTkFrame(card, fg_color="transparent")
        hd.grid(row=0, column=0, columnspan=4, sticky="ew",
                padx=self._s(15), pady=(self._s(12), self._s(6)))
        hd.grid_columnconfigure(1, weight=1)

        lbl_entry = ctk.CTkEntry(hd, font=self._fs(14, "bold"),
            height=self._s(30), fg_color=COLORS["card2"],
            border_color=COLORS["border"], text_color=COLORS["cyan"])
        lbl_entry.grid(row=0, column=0, sticky="w"); lbl_entry.insert(0, label)

        if is_active: badge_txt, badge_color = "🟢 ACTIVO", COLORS["green"]
        elif last:
            if last.get("ok"): badge_txt, badge_color = f"✓ {last.get('ts','')}", COLORS["green"]
            else:              badge_txt, badge_color = f"✗ {last.get('ts','')}", COLORS["red"]
        else: badge_txt, badge_color = "sin testear", COLORS["text_dim"]

        badge = ctk.CTkLabel(hd, text=badge_txt, font=self._fs(11), text_color=badge_color)
        badge.grid(row=0, column=1, sticky="e", padx=self._s(8))

        ctk.CTkButton(hd, text="🗑", width=self._s(30), height=self._s(28),
            font=self._fs(12), fg_color="transparent", hover_color=COLORS["red"],
            text_color=COLORS["red"], command=lambda: self._act_delete_provider(pid, label))\
            .grid(row=0, column=2, padx=self._s(4))

        body_refs = []
        def toggle():
            for w in body_refs:
                if w.winfo_ismapped(): w.grid_remove()
                else: w.grid()
        ctk.CTkButton(hd, text="▼", width=self._s(26), height=self._s(26),
            font=self._fs(10, "bold"), fg_color="transparent",
            hover_color=COLORS["card2"], text_color=COLORS["cyan"],
            command=toggle).grid(row=0, column=3)

        lbl_k = ctk.CTkLabel(card, text="Tipo:", font=self._fs(11),
            text_color=COLORS["text_dim"], anchor="w")
        lbl_k.grid(row=1, column=0, sticky="w",
                   padx=(self._s(15), self._s(5)), pady=self._s(3))
        body_refs.append(lbl_k)

        kind_menu = ctk.CTkOptionMenu(card,
            values=["openai", "gemini", "anthropic", "ollama"],
            font=self._fs(12), height=self._s(30),
            fg_color=COLORS["card2"], button_color=COLORS["purple"],
            dropdown_fg_color=COLORS["card2"], dropdown_hover_color=COLORS["purple"])
        kind_menu.grid(row=1, column=1, columnspan=3, sticky="w",
                       padx=self._s(5), pady=self._s(3))
        kind_menu.set(kind); body_refs.append(kind_menu)

        lbl_e = ctk.CTkLabel(card, text="Endpoint:", font=self._fs(11),
            text_color=COLORS["text_dim"], anchor="w")
        lbl_e.grid(row=2, column=0, sticky="w",
                   padx=(self._s(15), self._s(5)), pady=self._s(3))
        body_refs.append(lbl_e)
        ep_entry = ctk.CTkEntry(card, font=self._fs(12), height=self._s(30),
            fg_color=COLORS["card2"], border_color=COLORS["border"],
            placeholder_text="https://api.ejemplo.com/v1/chat/completions")
        ep_entry.grid(row=2, column=1, columnspan=3, sticky="ew",
                      padx=self._s(5), pady=self._s(3))
        if endpoint: ep_entry.insert(0, endpoint)
        body_refs.append(ep_entry)

        lbl_m = ctk.CTkLabel(card, text="Modelo:", font=self._fs(11),
            text_color=COLORS["text_dim"], anchor="w")
        lbl_m.grid(row=3, column=0, sticky="w",
                   padx=(self._s(15), self._s(5)), pady=self._s(3))
        body_refs.append(lbl_m)
        model_entry = ctk.CTkEntry(card, font=self._fs(12), height=self._s(30),
            fg_color=COLORS["card2"], border_color=COLORS["border"],
            placeholder_text="nombre-del-modelo")
        model_entry.grid(row=3, column=1, columnspan=3, sticky="ew",
                         padx=self._s(5), pady=self._s(3))
        if model: model_entry.insert(0, model)
        body_refs.append(model_entry)

        lbl_a = ctk.CTkLabel(card, text="API Key:", font=self._fs(11),
            text_color=COLORS["text_dim"], anchor="w")
        lbl_a.grid(row=4, column=0, sticky="w",
                   padx=(self._s(15), self._s(5)), pady=self._s(3))
        body_refs.append(lbl_a)

        kr = ctk.CTkFrame(card, fg_color="transparent")
        kr.grid(row=4, column=1, columnspan=3, sticky="ew",
                padx=self._s(5), pady=self._s(3))
        kr.grid_columnconfigure(0, weight=1); body_refs.append(kr)

        key_entry = ctk.CTkEntry(kr, font=self._fs(12), height=self._s(30),
            fg_color=COLORS["card2"], border_color=COLORS["border"],
            placeholder_text="(pega la clave aquí)", show="*")
        key_entry.grid(row=0, column=0, sticky="ew")
        if api_key: key_entry.insert(0, api_key)
        def toggle_show(): key_entry.configure(show="" if key_entry.cget("show") else "*")
        ctk.CTkButton(kr, text="👁", width=self._s(32), height=self._s(30),
            font=self._fs(12), fg_color=COLORS["card2"],
            hover_color=COLORS["purple"], text_color=COLORS["cyan"],
            command=toggle_show).grid(row=0, column=1, padx=(self._s(4), 0))

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.grid(row=5, column=0, columnspan=4, sticky="ew",
                     padx=self._s(15), pady=(self._s(6), self._s(6)))
        body_refs.append(btn_row)

        def get_vals():
            return (kind_menu.get(), ep_entry.get().strip(),
                    model_entry.get().strip(), key_entry.get().strip(),
                    lbl_entry.get().strip() or pid)
        def on_save():
            k, ep, m, key, lbl = get_vals()
            AIStore.update(pid, label=lbl, kind=k, endpoint=ep, model=m, api_key=key)
            self._log(f"Guardado: {lbl}", "ok")
            badge.configure(text="💾 guardado", text_color=COLORS["yellow"])
        def on_test():
            k, ep, m, key, lbl = get_vals()
            if k != "ollama" and not key:
                badge.configure(text="⚠ Falta API Key", text_color=COLORS["yellow"]); return
            if not ep:
                badge.configure(text="⚠ Falta endpoint", text_color=COLORS["yellow"]); return
            badge.configure(text="⏳ probando...", text_color=COLORS["text_dim"])
            self._log(f"Probando {lbl}...", "info")
            def done(res):
                ok, msg = res; ts = datetime.now().strftime("%d/%m %H:%M")
                AIStore.update(pid, label=lbl, kind=k, endpoint=ep, model=m,
                               api_key=key, last_test={"ok": ok, "msg": msg, "ts": ts})
                badge.configure(text=(f"✓ {ts}" if ok else f"✗ {ts}"),
                                text_color=(COLORS["green"] if ok else COLORS["red"]))
                self._log(f"{lbl}: {msg}", "ok" if ok else "err")
            self._run_async(lambda: AIClient.test(k, ep, key, m), done)
        def on_activate():
            k, ep, m, key, lbl = get_vals()
            if k != "ollama" and not key:
                badge.configure(text="⚠ Falta API Key", text_color=COLORS["yellow"]); return
            AIStore.update(pid, label=lbl, kind=k, endpoint=ep, model=m, api_key=key)
            AIStore.set_active(pid)
            self._log(f"Activo: {lbl}", "ok")
            self._show_page("ai")

        ctk.CTkButton(btn_row, text="🔍 Probar", width=self._s(95), height=self._s(30),
            font=self._fs(12, "bold"), fg_color=COLORS["cyan"],
            hover_color=COLORS["blue"], text_color=COLORS["bg"],
            command=on_test).pack(side="left", padx=(0, self._s(6)))
        ctk.CTkButton(btn_row, text="💾 Guardar", width=self._s(95), height=self._s(30),
            font=self._fs(12, "bold"), fg_color=COLORS["card2"],
            hover_color=COLORS["purple"], text_color=COLORS["text"],
            command=on_save).pack(side="left", padx=(0, self._s(6)))
        ctk.CTkButton(btn_row, text="✓ Activar", width=self._s(95), height=self._s(30),
            font=self._fs(12, "bold"), fg_color=COLORS["green"],
            hover_color=COLORS["purple"], text_color=COLORS["bg"],
            command=on_activate).pack(side="left")

        self._ai_status[pid] = badge

    def _act_add_provider(self):
        try:
            pid = f"custom_{int(time.time())}"
            AIStore.update(pid, label=f"Mi IA {pid[-4:]}", kind="openai",
                endpoint="", model="", api_key="", custom=True, last_test=None)
            self._log(f"Añadida nueva tarjeta: {pid}.", "ok")
            self._show_page("ai")
        except Exception as e:
            import traceback
            self._log(f"❌ Error al añadir IA: {e}", "err")
            traceback.print_exc()

    def _act_delete_provider(self, pid, label):
        if not messagebox.askyesno("Eliminar",
            f"¿Eliminar '{label}'? (no se puede deshacer)"): return
        AIStore.remove(pid)
        self._log(f"Eliminado: {label}", "warn")
        self._show_page("ai")

    def _act_ai_diag(self):
        pid, cfg = AIStore.get_active()
        if not pid:
            self._log("Activa primero un proveedor.", "warn"); return
        k   = cfg.get("kind", "openai"); ep  = cfg.get("endpoint", "")
        key = cfg.get("api_key", "");    m   = cfg.get("model", "")
        lbl = cfg.get("label", pid)
        self._log(f"Consultando {lbl} ({m})...", "info")
        info = SystemInfo.get_info()
        summary = (f"OS: {info['os']}, CPU: {info['cpu_usage']}%, "
                   f"RAM: {info['ram_usage']}% ({info['ram_free_gb']} GB libres de "
                   f"{info['ram_total_gb']} GB), Disco: {info['disk_usage']}%")
        self._run_async(lambda: AIClient.diagnose(k, ep, key, m, summary),
            lambda r: self._log("\n" + str(r), "ok"))
>>>>>>> Stashed changes


# =========================================================
# MAIN
# =========================================================
def main():
<<<<<<< Updated upstream
=======
    if request_admin_elevation():
        sys.exit(0)
>>>>>>> Stashed changes
    app = AvizorApp()
    app.mainloop()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
<<<<<<< Updated upstream
        sys.exit(0)
=======
        sys.exit(0)
>>>>>>> Stashed changes
