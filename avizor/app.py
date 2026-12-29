"""Ventana principal: navegación, registro de actividad y tareas en segundo plano."""

import os
import queue
import sys
import threading
import time
from datetime import datetime
from tkinter import messagebox

import customtkinter as ctk
import psutil

from . import APP_NAME, __version__, ui
from . import system as sys_
from .pages import NAV, PAGES

HISTORY_FILE = os.path.join(sys_.REPORTS_DIR, "historial.log")


class AvizorApp(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=ui.BG)
        ctk.set_appearance_mode("dark")
        self.title(f"{APP_NAME} {__version__}")
        self.geometry("1240x820")
        self.minsize(1040, 680)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.page = None
        self.page_name = ""
        self._job = None
        self._results = queue.Queue()
        self._busy = set()
        self.scale = 1.0
        self.ram_auto = False
        self._last_auto = 0

        self._build_sidebar()
        self._build_main()
        self.show("home")
        self.after(80, self._pump)
        self.after(30000, self._watch_ram)

    # ---------------- estructura ----------------
    def _build_sidebar(self):
        side = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=ui.SIDE)
        side.grid(row=0, column=0, sticky="nsew")
        side.grid_propagate(False)
        side.pack_propagate(False)
        brand = ctk.CTkFrame(side, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(22, 0))
        ui.label(brand, "◆", 19, ui.CYAN, "bold").pack(side="left", padx=(0, 6))
        ui.label(brand, "AvizorCleaner", 19, weight="bold").pack(side="left")
        ui.label(side, f"Versión {__version__}", 11, ui.DIM).pack(anchor="w", padx=22, pady=(0, 6))

        bottom = ctk.CTkFrame(side, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=14, pady=14)
        admin = sys_.is_admin()
        ui.label(bottom, "● Administrador" if admin else "● Sin permisos de administrador",
                 11, ui.OK if admin else ui.WARN).pack(anchor="w", pady=(0, 6))
        if not admin and os.name == "nt":
            ui.button(bottom, "Reiniciar como admin", self._elevate, "ghost", 190, 30).pack(pady=(0, 8))
        zoom = ctk.CTkFrame(bottom, fg_color="transparent")
        zoom.pack(anchor="w")
        ui.button(zoom, "A−", lambda: self._zoom(-0.1), "ghost", 40, 28).pack(side="left")
        ui.button(zoom, "A+", lambda: self._zoom(0.1), "ghost", 40, 28).pack(side="left", padx=6)

        nav = ctk.CTkScrollableFrame(side, fg_color="transparent")
        nav.pack(fill="both", expand=True, padx=4)
        self.nav = {}
        for group, items in NAV:
            ui.label(nav, group.upper(), 10, ui.DIM, "bold", anchor="w", height=18)\
                .pack(fill="x", padx=12, pady=(8, 1))
            for key, text in items:
                b = ctk.CTkButton(nav, text=text, anchor="w", height=30, corner_radius=8,
                                  font=ui.font(13), fg_color="transparent",
                                  hover_color=ui.CARD2, text_color=ui.TEXT,
                                  command=lambda k=key: self.show(k))
                b.pack(fill="x", padx=4, pady=1)
                self.nav[key] = b

    def _build_main(self):
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=1, sticky="nsew", padx=22, pady=16)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(main, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.h_title = ui.label(head, "", 27, weight="bold")
        self.h_title.pack(anchor="w")
        self.h_sub = ui.label(head, "", 13, ui.DIM)
        self.h_sub.pack(anchor="w")

        self.container = ctk.CTkFrame(main, fg_color="transparent")
        self.container.grid(row=1, column=0, sticky="nsew")

        log = ui.card(main, pad=False, accent=ui.CYAN)
        log.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        bar = ctk.CTkFrame(log, fg_color="transparent")
        bar.pack(fill="x", padx=14, pady=6)
        ui.label(bar, "ACTIVIDAD", 11, ui.mix(ui.CYAN, ui.TEXT, 0.35), "bold").pack(side="left")
        self.busy_label = ui.label(bar, "", 11, ui.ACCENT)
        self.busy_label.pack(side="left", padx=10)
        self.log_toggle = ui.button(bar, "Ocultar", self._toggle_log, "ghost", 80, 24)
        self.log_toggle.pack(side="right")
        self.log_box = ctk.CTkTextbox(log, height=96, fg_color=ui.BG, text_color=ui.TEXT,
                                      font=ctk.CTkFont(family="Consolas", size=12), wrap="none")
        self.log_box.pack(fill="x", padx=12, pady=(0, 10))
        self.log_box.configure(state="disabled")

    def _toggle_log(self):
        if self.log_box.winfo_ismapped():
            self.log_box.pack_forget()
            self.log_toggle.configure(text="Mostrar")
        else:
            self.log_box.pack(fill="x", padx=12, pady=(0, 10))
            self.log_toggle.configure(text="Ocultar")

    def _zoom(self, delta):
        self.scale = min(1.4, max(0.8, round(self.scale + delta, 1)))
        ctk.set_widget_scaling(self.scale)
        self.show(self.page_name)

    def _elevate(self):
        if sys_.request_admin_elevation():
            self.destroy()

    # ---------------- navegación ----------------
    def show(self, name):
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        for key, b in self.nav.items():
            active = key == name
            b.configure(fg_color=ui.CYAN if active else "transparent",
                        text_color=ui.BG if active else ui.TEXT,
                        hover_color=ui.ACCENT_HOVER if active else ui.CARD2)
        for w in self.container.winfo_children():
            w.destroy()
        cls = PAGES[name]
        frame = ctk.CTkScrollableFrame(self.container, fg_color="transparent")
        frame.pack(fill="both", expand=True)
        self.page_name = name
        self.page = cls(self, frame)
        self.h_title.configure(text=cls.title)
        self.h_sub.configure(text=cls.subtitle)
        self.page.build()
        if cls.interval:
            self._tick()

    def _tick(self):
        try:
            self.page.tick()
        except Exception as e:
            self.log(f"Error al refrescar: {e}", "err")
        self._job = self.after(self.page.interval, self._tick)

    # ---------------- actividad y tareas ----------------
    def log(self, message, level="info"):
        mark = {"info": "·", "ok": "✓", "warn": "!", "err": "✗"}[level]
        line = f"{datetime.now():%H:%M:%S}  {mark}  {message}\n"
        self.log_box.configure(state="normal")
        self.log_box.insert("end", line)
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        if level != "info":
            try:
                with open(HISTORY_FILE, "a", encoding="utf-8") as f:
                    f.write(f"{datetime.now():%d/%m/%Y} {line}")
            except OSError:
                pass

    def result(self, res):
        """Muestra un resultado (ok, mensaje)."""
        self.log(res[1], "ok" if res[0] else "warn")

    def run(self, name, work, done=None):
        """Ejecuta work() en segundo plano; done(resultado) vuelve al hilo de la ventana."""
        if name in self._busy:
            self.log(f"«{name}» ya está en marcha.", "warn")
            return
        self._busy.add(name)
        self._show_busy()

        def worker():
            try:
                self._results.put((name, done, work(), None))
            except Exception as e:
                self._results.put((name, done, None, e))
        threading.Thread(target=worker, daemon=True).start()

    def _show_busy(self):
        self.busy_label.configure(text="⏳ " + ", ".join(sorted(self._busy)) if self._busy else "")

    def _pump(self):
        while not self._results.empty():
            name, done, value, error = self._results.get()
            self._busy.discard(name)
            self._show_busy()
            try:
                if error:
                    self.log(f"{name}: {error}", "err")
                elif done:
                    done(value)
            except Exception as e:
                self.log(f"{name}: {e}", "err")
        self.after(80, self._pump)

    def confirm(self, title, message):
        return messagebox.askyesno(title, message, parent=self)

    def _watch_ram(self):
        pct = psutil.virtual_memory().percent
        if self.ram_auto and pct > 85 and time.time() - self._last_auto > 300:
            self._last_auto = time.time()
            self.run("Optimizar RAM (automático)", sys_.optimize_ram_real,
                     lambda r: self.log(f"RAM al {pct:.0f}%: liberados {r['freed_mb']} MB.", "ok"))
        self.after(30000, self._watch_ram)


def main():
    if sys_.request_admin_elevation():
        sys.exit(0)
    AvizorApp().mainloop()
