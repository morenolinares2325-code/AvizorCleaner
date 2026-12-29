import customtkinter as ctk
import psutil

from .. import system as s
from .. import ui


class RamPage(ui.Page):
    title = "Memoria RAM"
    subtitle = "Mira qué consume memoria y libérala."
    interval = 2000

    def build(self):
        row = ctk.CTkFrame(self.frame, fg_color="transparent")
        row.pack(fill="x", pady=(0, 14))
        self.phys = ui.metric(row, "RAM física", 0, 2, accent=ui.PURPLE)
        self.swap = ui.metric(row, "Archivo de paginación", 1, 2, accent=ui.MAGENTA)

        box = ui.card(self.frame, accent=ui.PURPLE)
        self.graph = ui.Graph(box, [ui.PURPLE], height=110)
        self.graph.pack(fill="x", padx=18, pady=14)

        opt = ui.card(self.frame, accent=ui.OK)
        opt.grid_columnconfigure(0, weight=1)
        ui.label(opt, "Optimizar memoria", 15, weight="bold").grid(row=0, column=0, sticky="w", padx=18, pady=(12, 0))
        self.hint = ui.label(opt, "Recorta procesos y vacía cachés. Con administrador hace efecto completo.", 12, ui.DIM)
        self.hint.grid(row=1, column=0, sticky="w", padx=18, pady=(0, 6))
        self.auto = ctk.CTkSwitch(opt, text="Automático cuando pase del 85 %", font=ui.font(12),
                                  command=lambda: setattr(self.app, "ram_auto", bool(self.auto.get())))
        self.auto.grid(row=2, column=0, sticky="w", padx=18, pady=(0, 12))
        if self.app.ram_auto:
            self.auto.select()
        ui.button(opt, "Optimizar ahora", self.optimize, width=160, height=42).grid(row=0, column=1, rowspan=3, padx=18)

        ui.section(self.frame, "Consumo por aplicación  ·  selecciona una para cerrarla")
        self.tree = ui.table(self.frame, [("name", "Aplicación", 260, True), ("ram", "Memoria", 120, False),
                                          ("n", "Procesos", 90, False), ("pct", "% del total", 100, False)])
        bar = ctk.CTkFrame(self.frame, fg_color="transparent")
        bar.pack(fill="x")
        ui.button(bar, "Cerrar aplicación", self.close, "danger", 170).pack(side="left")
        ui.button(bar, "Forzar cierre (árbol)", self.kill, "ghost", 170).pack(side="left", padx=8)
        self.apps = {}

    def tick(self):
        mem, swap = psutil.virtual_memory(), psutil.swap_memory()
        self.phys(mem.percent, f"{s.human(mem.available)} libres de {s.human(mem.total)}")
        self.swap(swap.percent, f"{s.human(swap.used)} de {s.human(swap.total)}")
        self.graph.push(mem.percent)

        keep = ui.selected(self.tree)
        top = s.top_apps()
        self.apps = {a["name"]: a for a in top}
        self.tree.delete(*self.tree.get_children())
        for a in top:
            self.tree.insert("", "end", iid=a["name"], values=(
                a["name"], s.human(a["rss"]), len(a["pids"]), f"{a['rss'] * 100 / mem.total:.1f} %"))
        if keep in self.apps:
            self.tree.selection_set(keep)

    def optimize(self):
        self.app.run("Optimizar RAM", s.optimize_ram_real, self.optimized)

    def optimized(self, r):
        note = " Sin administrador solo se recortan tus procesos." if r["needs_admin"] else ""
        self.app.log(f"{r['trimmed']} procesos recortados, {r['freed_mb']} MB liberados "
                     f"({r['before_gb']} → {r['after_gb']} GB).{note}", "ok")

    def close(self):
        name = ui.selected(self.tree)
        if not name:
            return self.app.log("Selecciona una aplicación de la lista.", "warn")
        if self.app.confirm("Cerrar aplicación", f"¿Cerrar {name}? Perderás lo que no hayas guardado."):
            self.app.result(s.close_app(name))

    def kill(self):
        name = ui.selected(self.tree)
        if not name:
            return self.app.log("Selecciona una aplicación de la lista.", "warn")
        if name.lower() in s.PROTECTED:
            return self.app.log(f"{name} es un proceso esencial de Windows.", "warn")
        if not self.app.confirm("Forzar cierre", f"¿Forzar el cierre de {name} y sus subprocesos?"):
            return
        pids = list(self.apps[name]["pids"])

        def work():
            done = sum(1 for pid in pids if psutil.pid_exists(pid) and s.ProcessKiller.kill_tree(pid)[0])
            return (done > 0, f"{name}: cierre forzado ({done}).")
        self.app.run("Forzar cierre", work, self.app.result)
