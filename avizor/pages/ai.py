import time
from datetime import datetime

import customtkinter as ctk

from .. import system as s
from .. import ui


class AIPage(ui.Page):
    title = "Asistente IA"
    subtitle = "Un diagnóstico de tu equipo con la IA que prefieras."
    selected = None

    def build(self):
        store = s.AIStore.load()
        providers = store["providers"]
        active = store.get("active")
        if AIPage.selected not in providers:
            AIPage.selected = active if active in providers else next(iter(providers), None)

        top = ui.card(self.frame, border=ui.ACCENT)
        top.grid_columnconfigure(0, weight=1)
        ui.label(top, "Diagnóstico del equipo", 15, weight="bold").grid(row=0, column=0, sticky="w", padx=18, pady=(12, 0))
        ui.label(top, f"IA activa: {providers[active].get('label', active)}" if active in providers
                 else "Configura una IA abajo y pulsa «Activar».", 12, ui.DIM)\
            .grid(row=1, column=0, sticky="w", padx=18, pady=(0, 12))
        ui.button(top, "Pedir diagnóstico", self.diagnose, width=170, height=40).grid(row=0, column=1, rowspan=2, padx=18)

        row = ctk.CTkFrame(self.frame, fg_color="transparent")
        row.pack(fill="x", pady=(0, 10))
        self.names = {f"{p.get('label', k)}{'  ●' if k == active else ''}": k for k, p in providers.items()}
        menu = ctk.CTkOptionMenu(row, values=list(self.names), width=280, height=34, command=self.pick,
                                 fg_color=ui.CARD2, button_color=ui.LINE)
        menu.pack(side="left")
        ui.button(row, "Añadir IA", self.add, "ghost").pack(side="left", padx=8)
        ui.button(row, "Eliminar", self.delete, "danger", 100).pack(side="left")
        if not AIPage.selected:
            return
        menu.set(next(n for n, k in self.names.items() if k == AIPage.selected))

        cfg = providers[AIPage.selected]
        form = ui.card(self.frame)
        form.grid_columnconfigure(1, weight=1)
        self.fields = {}
        for i, (key, text) in enumerate([("label", "Nombre"), ("kind", "Tipo"), ("endpoint", "Dirección (endpoint)"),
                                         ("model", "Modelo"), ("api_key", "Clave API")]):
            ui.label(form, text, 12, ui.DIM).grid(row=i, column=0, sticky="w", padx=18, pady=6)
            if key == "kind":
                w = ctk.CTkOptionMenu(form, values=["openai", "gemini", "anthropic", "ollama"],
                                      fg_color=ui.CARD2, button_color=ui.LINE)
                w.set(cfg.get(key, "openai"))
                w.grid(row=i, column=1, sticky="w", padx=(0, 18), pady=6)
            else:
                w = ctk.CTkEntry(form, height=32, fg_color=ui.CARD2, border_color=ui.LINE,
                                 show="•" if key == "api_key" else "")
                w.insert(0, cfg.get(key, ""))
                w.grid(row=i, column=1, sticky="ew", padx=(0, 18), pady=6)
            self.fields[key] = w
        last = cfg.get("last_test")
        if last:
            ui.label(form, f"Última prueba {last['ts']}: {last['msg'][:90]}", 11, ui.OK if last["ok"] else ui.BAD)\
                .grid(row=5, column=0, columnspan=2, sticky="w", padx=18)
        bar = ctk.CTkFrame(form, fg_color="transparent")
        bar.grid(row=6, column=0, columnspan=2, sticky="w", padx=18, pady=(8, 14))
        ui.button(bar, "Probar", self.test, "ghost").pack(side="left")
        ui.button(bar, "Guardar", self.save, "ghost").pack(side="left", padx=8)
        ui.button(bar, "Activar", self.activate, "ok").pack(side="left")
        ui.label(self.frame, "La clave se guarda en tu PC, en ai_providers.json. No subas ese archivo a GitHub.",
                 11, ui.DIM, anchor="w").pack(fill="x")

    def values(self):
        return {k: w.get().strip() for k, w in self.fields.items()}

    def pick(self, name):
        AIPage.selected = self.names[name]
        self.app.show("ai")

    def add(self):
        pid = f"custom_{int(time.time())}"
        s.AIStore.update(pid, label="Mi IA", kind="openai", endpoint="", model="", api_key="", last_test=None)
        AIPage.selected = pid
        self.app.show("ai")

    def delete(self):
        pid = AIPage.selected
        if pid and self.app.confirm("Eliminar", "¿Eliminar esta IA y su clave?"):
            s.AIStore.remove(pid)
            AIPage.selected = None
            self.app.show("ai")

    def save(self):
        s.AIStore.update(AIPage.selected, **self.values())
        self.app.log("Configuración guardada.", "ok")

    def usable(self, v):
        if v["kind"] != "ollama" and not v["api_key"]:
            self.app.log("Falta la clave API.", "warn")
            return False
        return True

    def activate(self):
        v = self.values()
        if self.usable(v):
            s.AIStore.update(AIPage.selected, **v)
            s.AIStore.set_active(AIPage.selected)
            self.app.log(f"IA activa: {v['label']}", "ok")
            self.app.show("ai")

    def test(self):
        v, pid = self.values(), AIPage.selected
        if not self.usable(v):
            return

        def done(res):
            ok, msg = res
            s.AIStore.update(pid, **v, last_test={"ok": ok, "msg": msg, "ts": f"{datetime.now():%d/%m %H:%M}"})
            self.app.log(f"{v['label']}: {msg}", "ok" if ok else "err")
            if self.app.page_name == "ai":
                self.app.show("ai")
        self.app.run("Probar IA", lambda: s.AIClient.test(v["kind"], v["endpoint"], v["api_key"], v["model"]), done)

    def diagnose(self):
        _pid, cfg = s.AIStore.get_active()
        if not cfg:
            return self.app.log("Activa primero una IA.", "warn")

        def work():
            i = s.SystemInfo.get_info()
            summary = (f"SO: {i['os']}, CPU: {i['cpu_usage']}%, RAM: {i['ram_usage']}% "
                       f"({i['ram_free_gb']} GB libres de {i['ram_total_gb']} GB), Disco: {i['disk_usage']}%. "
                       "Responde en español.")
            return s.AIClient.diagnose(cfg.get("kind", "openai"), cfg.get("endpoint", ""),
                                       cfg.get("api_key", ""), cfg.get("model", ""), summary)
        self.app.run("Diagnóstico IA", work, lambda r: self.app.log(str(r), "ok"))
