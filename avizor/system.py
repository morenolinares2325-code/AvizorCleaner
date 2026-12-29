"""Lógica del sistema de AvizorCleaner (sin interfaz)."""

import hashlib
import os, re, stat, sys, json, time, socket, platform, tempfile
import subprocess, threading, ctypes
from datetime import datetime

import psutil

try:
    import requests
except ImportError:
    requests = None

from . import __version__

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
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        os.makedirs(base, exist_ok=True)
        probe = os.path.join(base, ".avizor_probe")
        with open(probe, "w") as f:
            f.write("1")
        os.remove(probe)
        return base
    except Exception:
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
    if os.name == "nt":
        kw["creationflags"] = CREATE_NO_WINDOW
        kw["encoding"] = "oem"
        kw["errors"] = "replace"
    else:
        kw["text"] = True
    try:
        r = subprocess.run(**kw)
        return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()
    except subprocess.TimeoutExpired:
        return -1, "", "Timeout."
    except Exception as e:
        return -1, "", str(e)


# =========================================================
# SYSTEM INFO
# =========================================================
class SystemInfo:
    @staticmethod
    def get_info():
        vm   = psutil.virtual_memory()
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        return {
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
        }


class HealthAnalyzer:
    @staticmethod
    def calculate(info):
        """100 = sin problemas. Solo resta lo que pasa de un umbral razonable."""
        penalty = (max(0, info["cpu_usage"] - 50) * 0.6
                   + max(0, info["ram_usage"] - 60) * 1.0
                   + max(0, info["disk_usage"] - 70) * 1.2)
        score = max(0, min(100, round(100 - penalty)))
        if score >= 80:
            return {"score": score, "status": "Excelente", "color": "#34d399"}
        if score >= 60:
            return {"score": score, "status": "Aceptable", "color": "#fbbf24"}
        return {"score": score, "status": "Necesita atención", "color": "#f87171"}


# =========================================================
# LIMPIEZA
# =========================================================
def _is_link(path):
    """Enlace o unión (junction) de Windows: nunca se atraviesa."""
    if os.path.islink(path):
        return True
    try:
        return bool(getattr(os.lstat(path), "st_file_attributes", 0) & 0x400)
    except OSError:
        return True


def _iter_files(folder, min_age_hours=0):
    if not folder or not os.path.isdir(folder) or _is_link(folder):
        return
    cutoff = time.time() - min_age_hours * 3600
    own = getattr(sys, "_MEIPASS", None)  # carpeta temporal del propio .exe
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs
                   if not _is_link(os.path.join(root, d))
                   and os.path.join(root, d) != own]
        for name in files:
            path = os.path.join(root, name)
            try:
                st = os.lstat(path)
            except OSError:
                continue
            if not min_age_hours or st.st_mtime < cutoff:
                yield path, st.st_size


def _browser_cache_dirs():
    local = os.environ.get("LOCALAPPDATA", "")
    if not local:
        return []
    found = []
    for base in (r"Google\Chrome\User Data", r"Microsoft\Edge\User Data",
                 r"BraveSoftware\Brave-Browser\User Data"):
        root = os.path.join(local, base)
        if os.path.isdir(root):
            for prof in os.listdir(root):
                if prof == "Default" or prof.startswith("Profile "):
                    for sub in ("Cache", "Code Cache", "GPUCache"):
                        found.append(os.path.join(root, prof, sub))
    firefox = os.path.join(local, r"Mozilla\Firefox\Profiles")
    if os.path.isdir(firefox):
        found += [os.path.join(firefox, p, "cache2") for p in os.listdir(firefox)]
    return found


def _win(*parts):
    if os.name != "nt":
        return []
    return [os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), *parts)]


def old_downloads(days=30):
    folder = os.path.join(os.path.expanduser("~"), "Downloads")
    exts = {".exe", ".msi", ".iso", ".zip", ".rar", ".7z"}
    cutoff = time.time() - days * 86400
    found = []
    if os.path.isdir(folder):
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            try:
                if (os.path.isfile(path)
                        and os.path.splitext(name)[1].lower() in exts
                        and os.path.getmtime(path) < cutoff):
                    found.append((path, os.path.getsize(path)))
            except OSError:
                pass
    return found


def send_to_recycle_bin(paths):
    """Manda archivos a la Papelera (recuperables). Devuelve cuántos se movieron."""
    if os.name != "nt" or not paths:
        return 0

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", ctypes.c_void_p), ("wFunc", ctypes.c_uint),
                    ("pFrom", ctypes.c_void_p), ("pTo", ctypes.c_void_p),
                    ("fFlags", ctypes.c_ushort), ("fAborted", ctypes.c_int),
                    ("hNameMappings", ctypes.c_void_p),
                    ("lpszTitle", ctypes.c_wchar_p)]

    moved = 0
    for path in paths:
        buf = ctypes.create_unicode_buffer(path + "\0")  # lista con doble nulo
        op = SHFILEOPSTRUCTW()
        op.wFunc = 3  # borrar
        op.pFrom = ctypes.cast(buf, ctypes.c_void_p)
        op.fFlags = 0x40 | 0x10 | 0x4 | 0x400  # con deshacer, sin diálogos
        if (ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) == 0
                and not op.fAborted):
            moved += 1
    return moved


def recycle_bin_info():
    """(elementos, bytes) que hay en la Papelera."""
    if os.name != "nt":
        return 0, 0

    class SHQUERYRBINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_ulong), ("i64Size", ctypes.c_longlong),
                    ("i64NumItems", ctypes.c_longlong)]

    info = SHQUERYRBINFO()
    info.cbSize = ctypes.sizeof(info)
    if ctypes.windll.shell32.SHQueryRecycleBinW(None, ctypes.byref(info)) != 0:
        return 0, 0
    return info.i64NumItems, info.i64Size


class Cleaner:
    # clave: (nombre, descripción, marcada por defecto, requiere admin)
    CATEGORIES = {
        "temp":      ("Archivos temporales", "Carpeta TEMP de tu usuario.", True, False),
        "browsers":  ("Caché de navegadores", "Chrome, Edge, Brave y Firefox. Ciérralos antes.", True, False),
        "shaders":   ("Caché de shaders DirectX", "Windows y los juegos la regeneran.", True, False),
        "wintemp":   ("Temporales de Windows", "Carpeta Windows\\Temp.", True, True),
        "recycle":   ("Papelera de reciclaje", "Se vacía definitivamente.", False, False),
        "logs":      ("Registros de Windows", "Windows\\Logs. Útiles si estás investigando un fallo.", False, True),
        "dumps":     ("Volcados de errores", "Minidumps de pantallazos azules.", False, True),
        "prefetch":  ("Prefetch", "El primer arranque de cada programa irá más lento.", False, True),
        "downloads": ("Instaladores antiguos en Descargas", "Más de 30 días. Van a la Papelera y se pueden recuperar.", False, False),
    }

    @staticmethod
    def files(key, temp_age=24):
        local = os.environ.get("LOCALAPPDATA", "")
        if key == "downloads":
            yield from old_downloads()
            return
        folders, age = {
            "temp": ([tempfile.gettempdir()], temp_age),
            "browsers": (_browser_cache_dirs(), 0),
            "shaders": ([os.path.join(local, "D3DSCache")] if local else [], 0),
            "wintemp": (_win("Temp"), temp_age),
            "logs": (_win("Logs"), 0),
            "dumps": (_win("Minidump"), 0),
            "prefetch": (_win("Prefetch"), 0),
        }[key]
        for folder in folders:
            yield from _iter_files(folder, age)

    @staticmethod
    def scan(key, temp_age=24):
        if key == "recycle":
            return recycle_bin_info()
        count = total = 0
        for _path, size in Cleaner.files(key, temp_age):
            count += 1
            total += size
        return count, total

    @staticmethod
    def clean(key, temp_age=24):
        """Limpia la categoría y devuelve (archivos, bytes liberados)."""
        if key == "recycle":
            count, size = recycle_bin_info()
            ok, _ = Cleaner.clean_recycle()
            return (count, size) if ok else (0, 0)
        files = list(Cleaner.files(key, temp_age))
        if key == "downloads":
            # siguen ocupando sitio hasta vaciar la Papelera
            return send_to_recycle_bin([p for p, _ in files]), 0
        count = total = 0
        for path, size in files:
            try:
                os.remove(path)
                count += 1
                total += size
            except OSError:
                pass  # en uso o sin permiso
        return count, total

    @staticmethod
    def scan_temp():
        count, total = Cleaner.scan("temp")
        return {"files": count, "size_mb": round(total / (1024 * 1024), 2)}

    @staticmethod
    def clean_recycle():
        if os.name != "nt":
            return False, "Solo Windows."
        if ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 7) == 0:
            return True, "Papelera vaciada."
        return False, "La Papelera ya estaba vacía o no se pudo vaciar."

    @staticmethod
    def delete_in(folder):
        count = 0
        for path, _ in _iter_files(folder):
            try:
                os.remove(path)
                count += 1
            except OSError:
                pass
        return count


class DeepCleaner:
    @staticmethod
    def clean_windows_update():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        code, out, err = run_hidden(["dism.exe","/online","/cleanup-image",
                                     "/startcomponentcleanup"], timeout=1800)
        return (True, "OK.") if code == 0 else (False, f"Error: {err or out or code}")


# =========================================================
# REPARACIÓN
# =========================================================
class RepairManager:
    @staticmethod
    def run_sfc():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        code, out, err = run_hidden(["sfc", "/scannow"], timeout=1800)
        return (True, "SFC completado.") if code == 0 else (False, f"SFC con observaciones: {err or out}")

    @staticmethod
    def run_dism():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        code, out, err = run_hidden(["DISM", "/Online", "/Cleanup-Image", "/RestoreHealth"], timeout=1800)
        return (True, "Imagen reparada.") if code == 0 else (False, f"Error: {err or out}")

    @staticmethod
    def check_smart():
        if os.name != "nt": return []
        cmd = ("Get-PhysicalDisk | Select-Object FriendlyName,MediaType,"
               "HealthStatus,OperationalStatus | ConvertTo-Json")
        code, out, _ = run_hidden(["powershell","-NoProfile","-NonInteractive","-Command",cmd], timeout=25)
        if code != 0 or not out: return []
        try:
            d = json.loads(out)
            return [d] if isinstance(d, dict) else d
        except Exception: return []


# =========================================================
# RENDIMIENTO
# =========================================================
class PerformanceTweaks:
    @staticmethod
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
        return True, "Telemetría desactivada."

    @staticmethod
    def restore_telemetry():
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        code, out, err = run_hidden(["sc", "config", "DiagTrack", "start=", "auto"])
        run_hidden(["sc", "config", "dmwappushservice", "start=", "demand"])
        run_hidden(["sc", "start", "DiagTrack"])
        return (True, "Telemetría restaurada.") if code == 0 else (False, err or out)


# =========================================================
# PROGRAMAS
# =========================================================
class AppManager:
    @staticmethod
    def get_installed():
        if os.name != "nt": return []
        import winreg
        res = []
        paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
        for root, p in paths:
            try:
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
        keys = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", "Usuario"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run", "Sistema"),
        ]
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

    _APPROVED = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run"

    @staticmethod
    def startup_enabled(name, scope):
        if os.name != "nt": return True
        import winreg
        root = winreg.HKEY_CURRENT_USER if scope == "Usuario" else winreg.HKEY_LOCAL_MACHINE
        try:
            with winreg.OpenKey(root, AppManager._APPROVED) as k:
                data, _ = winreg.QueryValueEx(k, name)
            return not (data and data[0] & 1)
        except OSError:
            return True

    @staticmethod
    def set_startup_enabled(name, scope, enabled):
        if os.name != "nt": return False, "Solo Windows."
        if scope != "Usuario" and not is_admin():
            return False, "Requiere Administrador para las entradas de Sistema."
        import winreg
        root = winreg.HKEY_CURRENT_USER if scope == "Usuario" else winreg.HKEY_LOCAL_MACHINE
        try:
            with winreg.CreateKeyEx(root, AppManager._APPROVED, 0, winreg.KEY_SET_VALUE) as k:
                data = bytes([2 if enabled else 3]) + bytes(11)
                winreg.SetValueEx(k, name, 0, winreg.REG_BINARY, data)
            return True, f"'{name}' {'activado' if enabled else 'desactivado'} en el arranque."
        except OSError as e:
            return False, str(e)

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

    @staticmethod
    def ping(host="8.8.8.8"):
        try:
            cmd = (["ping","-n","1","-w","2000",host] if os.name == "nt"
                   else ["ping","-c","1",host])
            code, out, _e = run_hidden(cmd, timeout=6)
            if code != 0: return -1
            m = re.search(r"[=<]\s*([\d.,]+)\s*ms", out)
            return float(m.group(1).replace(",", ".")) if m else -1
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
        code, _o, _e = run_hidden(cmd, timeout=15)
        return code == 0

    @staticmethod
    def adapters():
        up = [n for n, s in psutil.net_if_stats().items()
              if s.isup and not n.lower().startswith(("loopback", "lo"))]
        return up or ["Wi-Fi", "Ethernet"]

    @staticmethod
    def reset_dns(adapter):
        if os.name != "nt": return False, "Solo Windows."
        if not is_admin(): return False, "Requiere Administrador."
        code, out, err = run_hidden(["netsh", "interface", "ip", "set", "dns", f"name={adapter}", "dhcp"])
        return (True, "DNS en automático.") if code == 0 else (False, err or out)

    @staticmethod
    def set_fast_dns(adapter="Wi-Fi", primary="1.1.1.1", secondary="1.0.0.1"):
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
# =========================================================
class ReportGenerator:
    @staticmethod
    def generate():
        info = SystemInfo.get_info()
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
                   "model": "claude-haiku-5-5", "free": False},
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


def resolve_model(kind, api_key, model):
    """Si el modelo es 'auto' en Gemini, elige uno disponible."""
    if kind != "gemini" or model not in ("", "auto") or requests is None:
        return model
    try:
        r = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                         params={"key": api_key}, timeout=10)
        names = [m["name"].replace("models/", "") for m in r.json().get("models", [])
                 if "generateContent" in m.get("supportedGenerationMethods", [])]
        flash = sorted((n for n in names if re.fullmatch(r"gemini-[\d.]+-flash", n)), reverse=True)
        return (flash or names or [model])[0]
    except Exception:
        return model


class AIClient:
    @staticmethod
    def test(kind, endpoint, api_key, model):
        if requests is None: return False, "Falta 'requests'."
        if not endpoint: return False, "Falta endpoint."
        model = resolve_model(kind, api_key, model)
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
        model = resolve_model(kind, api_key, model)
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
        deleted = Cleaner.delete_in(os.path.join(local, "FontCache")) if local else 0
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
        }
        if MonitorHelper._last_net:
            result["net_down_kbs"] = (net.bytes_recv - MonitorHelper._last_net.bytes_recv) / dt / 1024
            result["net_up_kbs"]   = (net.bytes_sent - MonitorHelper._last_net.bytes_sent) / dt / 1024
        if MonitorHelper._last_disk and disk:
            result["disk_read_mbs"]  = (disk.read_bytes - MonitorHelper._last_disk.read_bytes)  / dt / (1024*1024)
            result["disk_write_mbs"] = (disk.write_bytes - MonitorHelper._last_disk.write_bytes) / dt / (1024*1024)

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
            msg = (str(ev.get("Message") or "").splitlines() or [""])[0][:80]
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
        if os.name != "nt": return "no-existe", ""
        try:
            s = psutil.win_service_get(name)
            start = {"automatic": "auto", "manual": "manual", "disabled": "disabled"}
            return s.status(), start.get(s.start_type(), s.start_type())
        except Exception:
            return "no-existe", ""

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
            run_hidden(["powercfg","/setactive","SCHEME_MAX"], timeout=10)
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
<div class="footer">AvizorCleaner Pro v{__version__} · {info['hostname']}</div>
</body></html>"""

        fn = os.path.join(REPORTS_DIR, f"report_{int(time.time())}.html")
        with open(fn, "w", encoding="utf-8") as f:
            f.write(html)
        return fn


# =========================================================
# GUI


PROTECTED = {"system", "registry", "smss.exe", "csrss.exe", "wininit.exe",
             "winlogon.exe", "services.exe", "lsass.exe", "svchost.exe",
             "explorer.exe", "dwm.exe", "memory compression", "memcompression"}


def top_apps(limit=25):
    """Consumo de RAM agrupado por aplicación."""
    groups = {}
    for p in psutil.process_iter(["pid", "name", "memory_info"]):
        mem = p.info["memory_info"]
        if not mem or not p.info["name"]:
            continue
        g = groups.setdefault(p.info["name"], {"name": p.info["name"], "rss": 0, "pids": []})
        g["rss"] += mem.rss
        g["pids"].append(p.info["pid"])
    return sorted(groups.values(), key=lambda g: g["rss"], reverse=True)[:limit]


def close_app(name):
    """Cierra una aplicación entera, salvo procesos esenciales y la propia app."""
    if name.lower() in PROTECTED:
        return False, f"{name} es un proceso esencial de Windows."
    mine = {os.getpid()} | {p.pid for p in psutil.Process().parents()}
    closed = 0
    for p in psutil.process_iter(["pid", "name"]):
        if p.info["name"] == name and p.info["pid"] not in mine:
            try:
                p.terminate()
                closed += 1
            except psutil.Error:
                pass
    if closed:
        return True, f"{name}: {closed} proceso(s) cerrado(s)."
    return False, f"No se pudo cerrar {name}."


def human(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit in ("B", "KB") else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def analyze_pc():
    """Revisión rápida. Devuelve hallazgos: (nivel, título, detalle, página)."""
    info = SystemInfo.get_info()
    found = []
    junk = sum(Cleaner.scan(k)[1] for k, v in Cleaner.CATEGORIES.items() if v[2])
    if junk > 500 * 1024**2:
        found.append(("warn", f"{human(junk)} de archivos que se pueden limpiar",
                      "Temporales y cachés.", "cleaner"))
    _, rec = recycle_bin_info()
    if rec > 1024**3:
        found.append(("warn", f"La Papelera ocupa {human(rec)}", "Revísala y vacíala.", "cleaner"))
    if info["disk_usage"] > 85:
        found.append(("bad", f"Disco al {info['disk_usage']:.0f}%",
                      f"Quedan {info['disk_free_gb']} GB libres.", "cleaner"))
    if info["ram_usage"] > 80:
        found.append(("bad", f"RAM al {info['ram_usage']:.0f}%",
                      "Cierra las aplicaciones que más consumen.", "ram"))
    startup = [a for a in AppManager.get_startup()
               if AppManager.startup_enabled(a["name"], a["scope"])]
    if len(startup) > 8:
        found.append(("warn", f"{len(startup)} programas arrancan con Windows",
                      "Desactivar algunos acelera el inicio.", "programs"))
    days = (time.time() - psutil.boot_time()) / 86400
    if days > 7:
        found.append(("warn", f"{days:.0f} días sin reiniciar",
                      "Reinicia el equipo cuando puedas.", None))
    return {"info": info, "findings": found, "health": HealthAnalyzer.calculate(info), "junk": junk}



# =========================================================
# ARCHIVOS DUPLICADOS
# =========================================================
DUP_SKIP = {"AppData", "node_modules", "__pycache__", "venv", "env",
            "site-packages", "OneDriveTemp", "Windows", "Program Files",
            "Program Files (x86)", "ProgramData", "$Recycle.Bin"}


def protected_path(path):
    """Carpetas del sistema y la propia app: nunca se ofrecen para borrar."""
    low = os.path.abspath(path).lower() + os.sep
    bases = [os.environ.get(v, "") for v in
             ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData")]
    bases.append(APP_DIR)
    return any(b and low.startswith(os.path.abspath(b).lower() + os.sep) for b in bases)


def _digest(path, limit=0):
    h = hashlib.blake2b(digest_size=16)
    with open(path, "rb") as f:
        if limit:
            h.update(f.read(limit))
        else:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
    return h.digest()


def find_duplicates(folder=None, min_mb=1, max_groups=300):
    """Archivos con contenido idéntico, del grupo que más espacio malgasta al que menos.

    Compara en tres pasos (tamaño, primeros 64 KB y archivo entero) para no
    dar por repetidos dos archivos que solo se parecen.
    """
    folder = folder or os.path.expanduser("~")
    min_size = max(1, int(min_mb * 1024 * 1024))
    by_size = {}
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs
                   if d not in DUP_SKIP and not d.startswith(".")
                   and not _is_link(os.path.join(root, d))
                   and not protected_path(os.path.join(root, d))]
        for name in files:
            path = os.path.join(root, name)
            try:
                st = os.lstat(path)
            except OSError:
                continue
            if stat.S_ISREG(st.st_mode) and st.st_size >= min_size:
                by_size.setdefault(st.st_size, []).append(path)

    groups = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        starts = {}
        for path in paths:
            try:
                starts.setdefault(_digest(path, 65536), []).append(path)
            except OSError:
                pass
        for same_start in starts.values():
            if len(same_start) < 2:
                continue
            whole = {}
            for path in same_start:
                try:
                    whole.setdefault(_digest(path), []).append(path)
                except OSError:
                    pass
            for copies in whole.values():
                if len(copies) > 1:
                    copies.sort(key=lambda p: os.path.getmtime(p))
                    groups.append({"size": size, "paths": copies,
                                   "waste": size * (len(copies) - 1)})
    groups.sort(key=lambda g: g["waste"], reverse=True)
    return groups[:max_groups]
