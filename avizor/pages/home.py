import os

import customtkinter as ctk
import psutil

from .. import system as s
from .. import ui


def open_path(app, path):
    app.log(f"Guardado en: {path}", "ok")
    if os.name == "nt":
        os.startfile(path)


class HomePage(ui.Page):
    title = "Resumen"
    subtitle = "Cómo está tu PC ahora y qué conviene hacer."
    interval = 2000
    last = None  # último análisis

    def build(self):
        hero = ui.card(self.frame, accent=ui.CYAN)
        hero.grid_columnconfigure(1, weight=1)
        self.ring = ui.Ring(hero)
        self.ring.grid(row=0, column=0, rowspan=2, padx=(20, 18), pady=18)
        self.status = ui.label(hero, "Salud del sistema", 21, weight="bold")
        self.status.grid(row=0, column=1, sticky="sw")
        self.detail = ui.label(hero, "Pulsa «Analizar PC» para buscar problemas.", 13, ui.DIM)
        self.detail.grid(row=1, column=1, sticky="nw")
        ui.button(hero, "Analizar PC", self.analyze, width=170, height=46)\
            .grid(row=0, column=2, rowspan=2, padx=22)

        row = ctk.CTkFrame(self.frame, fg_color="transparent")
        row.pack(fill="x", pady=(0, 14))
        self.cpu = ui.metric(row, "CPU", 0, accent=ui.CYAN)
        self.ram = ui.metric(row, "RAM", 1, accent=ui.PURPLE)
        self.disk = ui.metric(row, "Disco", 2, accent=ui.MAGENTA)
        psutil.cpu_percent()

        self.findings = ctk.CTkFrame(self.frame, fg_color="transparent", height=1)
        self.findings.pack(fill="x")
        if HomePage.last:
            self.paint(HomePage.last)

        ui.section(self.frame, "Informes")
        bar = ctk.CTkFrame(self.frame, fg_color="transparent")
        bar.pack(fill="x")
        ui.button(bar, "Informe HTML", lambda: self.app.run(
            "Informe HTML", s.HTMLReport.generate, self.report_done), "ghost").pack(side="left")
        ui.button(bar, "Informe JSON", lambda: self.app.run(
            "Informe JSON", s.ReportGenerator.generate, self.report_done), "ghost").pack(side="left", padx=8)

    def report_done(self, result):
        if isinstance(result, tuple):
            ok, path = result
            if not ok:
                return self.app.log(path, "err")
        else:
            path = result
        open_path(self.app, path)

    def tick(self):
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        self.cpu(cpu, f"{psutil.cpu_count()} núcleos")
        self.ram(mem.percent, f"{s.human(mem.available)} libres de {s.human(mem.total)}")
        self.disk(disk.percent, f"{s.human(disk.free)} libres de {s.human(disk.total)}")
        health = s.HealthAnalyzer.calculate(
            {"cpu_usage": cpu, "ram_usage": mem.percent, "disk_usage": disk.percent})
        self.ring.set(health["score"], health["color"])
        self.status.configure(text=f"Salud: {health['status']}", text_color=health["color"])

    def analyze(self):
        self.detail.configure(text="Analizando…")
        self.app.run("Analizar PC", s.analyze_pc, self.done)

    def done(self, data):
        HomePage.last = data
        self.app.log(f"Análisis terminado: {len(data['findings'])} aviso(s).", "ok")
        if self.alive():
            self.paint(data)

    def paint(self, data):
        for w in self.findings.winfo_children():
            w.destroy()
        n = len(data["findings"])
        self.detail.configure(text=f"Último análisis: {n} aviso(s)." if n else "Último análisis: todo en orden.")
        if not n:
            return
        ui.section(self.findings, "Qué conviene hacer")
        for level, title, detail, page in data["findings"]:
            c = ui.card(self.findings, pad=False, border=ui.BAD if level == "bad" else ui.LINE)
            c.pack(fill="x", pady=(0, 8))
            c.grid_columnconfigure(1, weight=1)
            ui.label(c, "●", 18, ui.BAD if level == "bad" else ui.WARN)\
                .grid(row=0, column=0, rowspan=2, padx=(18, 10))
            ui.label(c, title, 14, weight="bold").grid(row=0, column=1, sticky="w", pady=(10, 0))
            ui.label(c, detail, 12, ui.DIM).grid(row=1, column=1, sticky="w", pady=(0, 10))
            if page:
                ui.button(c, "Solucionar", lambda p=page: self.app.show(p), "ghost")\
                    .grid(row=0, column=2, rowspan=2, padx=16)


class MonitorPage(ui.Page):
    title = "Monitor en vivo"
    subtitle = "Último minuto de actividad."
    interval = 1000

    def build(self):
        row = ctk.CTkFrame(self.frame, fg_color="transparent")
        row.pack(fill="x", pady=(0, 14))
        self.cpu = ui.metric(row, "CPU", 0, 2, accent=ui.CYAN)
        self.ram = ui.metric(row, "RAM", 1, 2, accent=ui.OK)
        box = ui.card(self.frame, accent=ui.CYAN)
        ui.label(box, "CPU (cian)  ·  RAM (verde)", 11, ui.DIM, "bold").pack(anchor="w", padx=18, pady=(12, 4))
        self.graph = ui.Graph(box, [ui.CYAN, ui.OK], height=190)
        self.graph.pack(fill="x", padx=18, pady=(0, 14))
        io = ui.card(self.frame)
        self.io = ui.label(io, "Midiendo…", 14, justify="left")
        self.io.pack(anchor="w", padx=18, pady=14)
        cores = ui.card(self.frame)
        ui.label(cores, "POR NÚCLEO", 11, ui.DIM, "bold").grid(row=0, column=0, columnspan=4, sticky="w", padx=18, pady=(12, 6))
        cores.grid_columnconfigure((1, 3), weight=1)
        self.bars = []
        for i in range(psutil.cpu_count() or 1):
            r, c = divmod(i, 2)
            ui.label(cores, f"C{i:02d}", 11, ui.DIM).grid(row=r + 1, column=c * 2, padx=(18, 8))
            bar = ctk.CTkProgressBar(cores, height=6, fg_color=ui.CARD2)
            bar.grid(row=r + 1, column=c * 2 + 1, sticky="ew", padx=(0, 18), pady=3)
            self.bars.append(bar)
        s.MonitorHelper.snapshot()

    def tick(self):
        d = s.MonitorHelper.snapshot()
        cores = d["cpu_pcts"]
        total = sum(cores) / max(len(cores), 1)
        self.cpu(total, f"{len(cores)} núcleos")
        self.ram(d["mem"].percent, f"{s.human(d['mem'].used)} en uso")
        self.graph.push(total, d["mem"].percent)
        for bar, pct in zip(self.bars, cores):
            bar.set(pct / 100)
            bar.configure(progress_color=ui.level_color(pct))
        self.io.configure(text=(
            f"Red   ↓ {d['net_down_kbs']:.0f} KB/s   ↑ {d['net_up_kbs']:.0f} KB/s\n"
            f"Disco   lectura {d['disk_read_mbs']:.1f} MB/s   escritura {d['disk_write_mbs']:.1f} MB/s"))
