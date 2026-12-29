import customtkinter as ctk

from .. import system as s
from .. import ui


class CleanPage(ui.Page):
    title = "Limpieza"
    subtitle = "Primero analiza, marca lo que quieras borrar y después limpia."

    def build(self):
        top = ui.card(self.frame, accent=ui.CYAN)
        top.grid_columnconfigure(0, weight=1)
        self.total = ui.label(top, "Sin analizar", 24, weight="bold")
        self.total.grid(row=0, column=0, sticky="w", padx=18, pady=14)
        ui.button(top, "1 · Analizar", self.scan, "ghost", 140, 40).grid(row=0, column=1, padx=6)
        self.clean_btn = ui.button(top, "2 · Limpiar", self.clean, "primary", 140, 40)
        self.clean_btn.grid(row=0, column=2, padx=(0, 16))
        self.clean_btn.configure(state="disabled")

        ages = ctk.CTkFrame(top, fg_color="transparent")
        ages.grid(row=1, column=0, columnspan=3, sticky="w", padx=18, pady=(0, 14))
        ui.label(ages, "Borrar temporales con más de:", 12, ui.DIM).pack(side="left", padx=(0, 10))
        self.ages = {"24 horas": 24, "7 días": 168, "Todo": 0}
        self.age = ctk.CTkSegmentedButton(ages, values=list(self.ages), font=ui.font(12),
                                          command=lambda _v: self.age_changed(),
                                          fg_color=ui.CARD2, selected_color=ui.ACCENT,
                                          selected_hover_color=ui.ACCENT_HOVER,
                                          unselected_color=ui.CARD2, unselected_hover_color=ui.LINE)
        self.age.set("24 horas")
        self.age.pack(side="left")

        self.sizes = {}
        self.checks, self.labels = {}, {}
        for key, (name, desc, default, admin) in s.Cleaner.CATEGORIES.items():
            c = ui.card(self.frame, pad=False)
            c.pack(fill="x", pady=(0, 6))
            c.grid_columnconfigure(1, weight=1)
            var = ctk.BooleanVar(value=default)
            ctk.CTkCheckBox(c, text="", variable=var, width=24, command=self.update_total)\
                .grid(row=0, column=0, rowspan=2, padx=(16, 6))
            ui.label(c, name + ("   (admin)" if admin and not s.is_admin() else ""), 14, weight="bold")\
                .grid(row=0, column=1, sticky="w", pady=(8, 0))
            ui.label(c, desc, 12, ui.DIM).grid(row=1, column=1, sticky="w", pady=(0, 8))
            self.labels[key] = ui.label(c, "—", 14, ui.DIM)
            self.labels[key].grid(row=0, column=2, rowspan=2, padx=18)
            self.checks[key] = var

        ui.section(self.frame, "Herramientas")
        ui.action_row(self.frame, "Archivos grandes", "Los 20 de más de 100 MB en tu carpeta de usuario.",
                      "Buscar", self.big_files)
        ui.action_row(self.frame, "Componentes antiguos de Windows Update", "Limpieza DISM. Tarda varios minutos.",
                      "Limpiar", lambda: self.app.run("Limpieza DISM", s.DeepCleaner.clean_windows_update, self.app.result))
        ui.action_row(self.frame, "Reconstruir caché de fuentes e iconos",
                      "Para iconos borrosos. Reinicia el Explorador de Windows.", "Reconstruir", self.rebuild)

    def age_changed(self):
        if self.sizes:
            self.scan()

    def scan(self):
        self.total.configure(text="Analizando…")
        age = self.ages[self.age.get()]
        self.app.run("Analizar limpieza",
                     lambda: {k: s.Cleaner.scan(k, age) for k in s.Cleaner.CATEGORIES}, self.scanned)

    def scanned(self, sizes):
        if not self.alive():
            return
        self.sizes = sizes
        for key, (count, size) in sizes.items():
            self.labels[key].configure(text=f"{s.human(size)}  ·  {count}", text_color=ui.TEXT if count else ui.DIM)
        self.clean_btn.configure(state="normal")
        self.update_total()

    def update_total(self):
        if self.sizes:
            size = sum(self.sizes[k][1] for k, v in self.checks.items() if v.get())
            self.total.configure(text=f"{s.human(size)} para liberar")

    def clean(self):
        keys = [k for k, v in self.checks.items() if v.get() and self.sizes[k][0]]
        if not keys:
            return self.app.log("No hay nada marcado que limpiar.", "warn")
        lines = "\n".join(f"• {s.Cleaner.CATEGORIES[k][0]}: {self.sizes[k][0]} elementos" for k in keys)
        if "downloads" in keys:
            names = [p for p, _ in s.old_downloads()]
            lines += "\n\nDescargas que irán a la Papelera:\n" + "\n".join(
                "   " + n.replace("\\", "/").split("/")[-1] for n in names[:12])
            if len(names) > 12:
                lines += f"\n   … y {len(names) - 12} más"
        if not self.app.confirm("Confirmar limpieza", f"Se va a limpiar:\n\n{lines}\n\n¿Continuar?"):
            return

        age = self.ages[self.age.get()]

        def work():
            # la Papelera se vacía antes de mandar allí las descargas, para que sigan siendo recuperables
            order = sorted(keys, key=lambda k: (k == "downloads", k != "recycle"))
            return [(k, *s.Cleaner.clean(k, age)) for k in order]
        self.app.run("Limpieza", work, self.cleaned)

    def cleaned(self, results):
        freed = 0
        for key, count, size in results:
            freed += size
            self.app.log(f"{s.Cleaner.CATEGORIES[key][0]}: {count} elementos.", "ok")
        self.app.log(f"Espacio liberado: {s.human(freed)}. Lo que está en uso no se borra.", "ok")
        if self.alive():
            self.scan()

    def big_files(self):
        self.app.run("Buscar archivos grandes", lambda: s.BigFilesFinder.find(limit=20, min_mb=100), self.show_big)

    def show_big(self, files):
        self.app.log("\n".join(f"{s.human(size):>10}  {path}" for path, size in files)
                     or "No hay archivos de más de 100 MB.", "ok")

    def rebuild(self):
        if not self.app.confirm("Reconstruir cachés", "El escritorio se reiniciará unos segundos. ¿Continuar?"):
            return

        def work():
            return (True, s.CacheRebuilder.rebuild_font_cache()[1] + " " + s.CacheRebuilder.rebuild_icon_cache()[1])
        self.app.run("Reconstruir cachés", work, self.app.result)
