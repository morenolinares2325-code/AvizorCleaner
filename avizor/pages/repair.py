"""Rendimiento, red y diagnóstico."""

from tkinter import simpledialog

import customtkinter as ctk

from .. import system as s
from .. import ui


class PerfPage(ui.Page):
    title = "Rendimiento"
    subtitle = "Ajustes y reparaciones. Crea antes un punto de restauración."

    def build(self):
        run = self.app.run
        ui.action_row(self.frame, "Punto de restauración", "Permite volver atrás si un ajuste no te convence.",
                      "Crear", lambda: run("Punto de restauración", s.RestorePoint.create, self.app.result), "ok")
        ui.section(self.frame, "Perfiles de un clic")
        for name, desc, fn in [
            ("Juegos", "Máximo rendimiento, sin GameDVR ni telemetría.", s.PerformancePresets.apply_gaming),
            ("Trabajo", "Plan equilibrado y servicios sobrantes desactivados.", s.PerformancePresets.apply_work),
            ("Batería", "Plan de ahorro de energía y menos servicios de fondo.", s.PerformancePresets.apply_battery),
        ]:
            ui.action_row(self.frame, name, desc, "Aplicar", lambda n=name, f=fn, d=desc: self.preset(n, d, f))

        ui.section(self.frame, "Ajustes")
        for name, desc, text, fn in [
            ("Plan Máximo rendimiento", "Activa el plan de energía Ultimate.", "Activar", s.PerformanceTweaks.enable_ultimate),
            ("Optimizar SSD (TRIM)", "Envía TRIM a la unidad C:.", "Ejecutar", s.PerformanceTweaks.run_trim),
            ("Pila TCP", "Ajuste automático recomendado.", "Aplicar", s.PerformanceTweaks.optimize_tcp),
            ("Desactivar GameDVR", "Quita la grabación en segundo plano de Xbox.", "Desactivar", s.GamingTweaks.disable_gamedvr),
            ("Desactivar telemetría", "Detiene los servicios de recogida de datos.", "Desactivar", s.PerformanceTweaks.disable_telemetry),
            ("Restaurar telemetría", "Deshace el ajuste anterior.", "Restaurar", s.PerformanceTweaks.restore_telemetry),
        ]:
            ui.action_row(self.frame, name, desc, text, lambda n=name, f=fn: run(n, f, self.app.result))

        ui.section(self.frame, "Reparación y estado")
        for name, desc, fn in [
            ("Comprobar archivos de Windows (SFC)", "Tarda varios minutos. Requiere administrador.", s.RepairManager.run_sfc),
            ("Reparar imagen de Windows (DISM)", "Necesita internet. Requiere administrador.", s.RepairManager.run_dism),
        ]:
            ui.action_row(self.frame, name, desc, "Ejecutar", lambda n=name, f=fn: run(n, f, self.app.result))
        ui.action_row(self.frame, "Salud de los discos (S.M.A.R.T.)", "Lo que informa cada unidad.", "Consultar",
                      lambda: run("S.M.A.R.T.", s.RepairManager.check_smart, self.smart))
        ui.action_row(self.frame, "Windows Update", "Busca actualizaciones pendientes.", "Comprobar",
                      lambda: run("Windows Update", s.WindowsUpdateStatus.get_status, lambda r: self.app.log(r, "ok")))

    def preset(self, name, desc, fn):
        if self.app.confirm(f"Perfil {name}", f"{desc}\n\nCambia ajustes y servicios de Windows. ¿Aplicar?"):
            self.app.run(f"Perfil {name}", fn, lambda r: self.app.log(f"Perfil {name}:\n{r}", "ok"))

    def smart(self, disks):
        self.app.log("\n".join(
            f"{d.get('FriendlyName', '?')}  ·  {d.get('HealthStatus', '?')}  ·  {d.get('OperationalStatus', '?')}"
            for d in disks) or "No se pudo obtener información de los discos.", "ok" if disks else "warn")


class NetworkPage(ui.Page):
    title = "Red y DNS"
    subtitle = "Comprueba la conexión y cambia los DNS."

    def build(self):
        run = self.app.run
        ui.action_row(self.frame, "Diagnóstico de conexión", "IP local, IP pública y latencia.", "Comprobar",
                      lambda: run("Diagnóstico de red", self.diagnose, lambda r: self.app.log(r, "ok")), "primary")
        ui.action_row(self.frame, "Test de velocidad", "Descarga, subida y ping. Unos 30 segundos.", "Medir",
                      lambda: run("Test de velocidad", s.NetworkManager.speedtest, self.speed))
        ui.action_row(self.frame, "Vaciar caché DNS", "Útil si una web no carga.", "Vaciar",
                      lambda: run("Vaciar DNS", s.NetworkManager.flush_dns,
                                  lambda ok: self.app.result((ok, "Caché DNS vaciada." if ok else "No se pudo vaciar."))))
        ui.section(self.frame, "Servidores DNS")
        self.adapter = ctk.CTkOptionMenu(self.frame, values=s.NetworkManager.adapters(), width=300,
                                         fg_color=ui.CARD2, button_color=ui.LINE)
        self.adapter.pack(anchor="w", pady=(0, 10))
        ui.action_row(self.frame, "Usar DNS de Cloudflare", "1.1.1.1 y 1.0.0.1 en el adaptador elegido.", "Aplicar",
                      lambda: self.dns(s.NetworkManager.set_fast_dns))
        ui.action_row(self.frame, "Volver a DNS automático", "Los que entrega tu router.", "Restaurar",
                      lambda: self.dns(s.NetworkManager.reset_dns))

    def dns(self, fn):
        adapter = self.adapter.get()
        self.app.run("Cambiar DNS", lambda: fn(adapter), self.app.result)

    @staticmethod
    def diagnose():
        n = s.NetworkManager
        return (f"IP local {n.local_ip()}  ·  IP pública {n.public_ip()}\n"
                f"Ping Google {n.ping('8.8.8.8')} ms  ·  Cloudflare {n.ping('1.1.1.1')} ms")

    def speed(self, r):
        if r.get("success"):
            self.app.log(f"Descarga {r['download']} Mbps  ·  subida {r['upload']} Mbps  ·  ping {r['ping']} ms", "ok")
        else:
            self.app.log(f"Test de velocidad: {r.get('error')}", "err")


class DiagnosePage(ui.Page):
    title = "Diagnóstico"
    subtitle = "Errores recientes y servicios de Windows."

    def build(self):
        ui.action_row(self.frame, "Errores de los últimos 7 días", "Del registro de eventos de Windows.", "Consultar",
                      lambda: self.app.run("Leer errores", s.EventLogAnalyzer.get_errors,
                                           lambda r: self.app.log(r, "ok")), "primary")
        ui.section(self.frame, "Servicios")
        self.tree = ui.table(self.frame, [("name", "Servicio", 180, False), ("desc", "Para qué es", 260, True),
                                          ("state", "Estado", 110, False), ("start", "Inicio", 110, False)], 12)
        bar = ctk.CTkFrame(self.frame, fg_color="transparent")
        bar.pack(fill="x")
        for text, mode, kind in [("Automático", "auto", "ok"), ("Manual", "manual", "ghost"),
                                 ("Desactivar", "disabled", "danger")]:
            ui.button(bar, text, lambda m=mode: self.change(m), kind).pack(side="left", padx=(0, 8))
        self.load()

    def load(self):
        def work():
            return [(n, d, *s.ServiceManager.get_status(n)) for n, d in s.ServiceManager.SAFE_SERVICES.items()]
        self.app.run("Leer servicios", work, self.paint)

    def paint(self, rows):
        if not self.alive():
            return
        states = {"running": "En marcha", "stopped": "Parado", "no-existe": "No instalado"}
        starts = {"auto": "Automático", "manual": "Manual", "disabled": "Desactivado"}
        self.tree.delete(*self.tree.get_children())
        for name, desc, state, start in rows:
            self.tree.insert("", "end", iid=name, values=(name, desc, states.get(state, state), starts.get(start, start)))

    def change(self, mode):
        name = ui.selected(self.tree)
        if not name:
            return self.app.log("Selecciona un servicio de la lista.", "warn")
        self.app.result(s.ServiceManager.set_start_type(name, mode))
        self.load()
