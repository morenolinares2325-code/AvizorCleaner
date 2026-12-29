import customtkinter as ctk

from .. import system as s
from .. import ui


class ProgramsPage(ui.Page):
    title = "Programas e inicio"
    subtitle = "Qué arranca con Windows y qué tienes instalado."

    def build(self):
        ui.section(self.frame, "Arranque de Windows")
        self.start = ui.table(self.frame, [("name", "Programa", 220, False), ("state", "Estado", 110, False),
                                           ("scope", "Ámbito", 90, False), ("cmd", "Comando", 300, True)], 6)
        bar = ctk.CTkFrame(self.frame, fg_color="transparent")
        bar.pack(fill="x", pady=(0, 8))
        ui.button(bar, "Activar", lambda: self.toggle(True), "ok").pack(side="left")
        ui.button(bar, "Desactivar", lambda: self.toggle(False), "ghost").pack(side="left", padx=8)
        ui.button(bar, "Eliminar entrada", self.remove, "danger", 150).pack(side="left")

        ui.section(self.frame, "Programas instalados")
        self.query = ctk.StringVar()
        ctk.CTkEntry(self.frame, textvariable=self.query, height=36, fg_color=ui.CARD,
                     border_color=ui.LINE, font=ui.font(13)).pack(fill="x", pady=(0, 8))
        ui.label(self.frame, "Escribe arriba para buscar.", 11, ui.DIM, anchor="w").pack(fill="x")
        self.apps_tree = ui.table(self.frame, [("name", "Nombre", 500, True)], 10)
        ui.button(self.frame, "Desinstalar seleccionado", self.uninstall, "danger", 210).pack(anchor="w")
        self.apps, self.entries = [], []
        self.query.trace_add("write", lambda *_: self.filter())
        self.load_startup()
        self.load_apps()

    def load_startup(self):
        self.entries = s.AppManager.get_startup()
        self.start.delete(*self.start.get_children())
        for i, a in enumerate(self.entries):
            on = s.AppManager.startup_enabled(a["name"], a["scope"])
            self.start.insert("", "end", iid=str(i), values=(
                a["name"], "Activado" if on else "Desactivado", a["scope"], a["cmd"]))

    def load_apps(self):
        self.app.run("Leer programas", s.AppManager.get_installed, self.loaded)

    def loaded(self, apps):
        if self.alive():
            self.apps = apps
            self.filter()

    def filter(self):
        text = self.query.get().lower()
        self.apps_tree.delete(*self.apps_tree.get_children())
        for i, a in enumerate(self.apps):
            if text in a["name"].lower():
                self.apps_tree.insert("", "end", iid=str(i), values=(a["name"],))

    def entry(self):
        i = ui.selected(self.start)
        if i is None:
            self.app.log("Selecciona una entrada de arranque.", "warn")
            return None
        return self.entries[int(i)]

    def toggle(self, enabled):
        e = self.entry()
        if e:
            self.app.result(s.AppManager.set_startup_enabled(e["name"], e["scope"], enabled))
            self.load_startup()

    def remove(self):
        e = self.entry()
        if e and self.app.confirm("Eliminar", f"¿Eliminar «{e['name']}» del arranque? Para ocultarlo sin borrar usa «Desactivar»."):
            self.app.result(s.AppManager.remove_startup(e["name"], e["scope"]))
            self.load_startup()

    def uninstall(self):
        i = ui.selected(self.apps_tree)
        if i is None:
            return self.app.log("Selecciona un programa de la lista.", "warn")
        target = self.apps[int(i)]
        if self.app.confirm("Desinstalar", f"¿Abrir el desinstalador de «{target['name']}»?"):
            self.app.result(s.AppManager.uninstall(target["cmd"]))
