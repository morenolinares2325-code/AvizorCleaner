"""Buscador de archivos repetidos."""

import os
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

from .. import system as s
from .. import ui


class DuplicatesPage(ui.Page):
    title = "Archivos duplicados"
    subtitle = "Busca copias idénticas. Lo que marques va a la Papelera, nunca se borra directamente."
    folder = os.path.expanduser("~")
    groups = []

    def build(self):
        top = ui.card(self.frame, accent=ui.MAGENTA)
        top.grid_columnconfigure(0, weight=1)
        self.where = ui.label(top, f"Carpeta: {DuplicatesPage.folder}", 13, anchor="w")
        self.where.grid(row=0, column=0, sticky="w", padx=18, pady=(14, 0))
        self.summary = ui.label(top, "Sin buscar todavía.", 12, ui.DIM, anchor="w")
        self.summary.grid(row=1, column=0, sticky="w", padx=18, pady=(2, 14))
        ui.button(top, "Cambiar carpeta", self.pick_folder, "ghost").grid(row=0, column=1, rowspan=2, padx=6)
        ui.button(top, "Buscar", self.search, width=120, height=40).grid(row=0, column=2, rowspan=2, padx=(0, 16))

        size_row = ctk.CTkFrame(self.frame, fg_color="transparent")
        size_row.pack(fill="x", pady=(0, 10))
        ui.label(size_row, "Ignorar archivos de menos de:", 12, ui.DIM).pack(side="left", padx=(0, 10))
        self.sizes = {"1 MB": 1, "10 MB": 10, "100 MB": 100}
        self.min_size = ctk.CTkSegmentedButton(
            size_row, values=list(self.sizes), font=ui.font(12),
            fg_color=ui.CARD2, selected_color=ui.ACCENT, selected_hover_color=ui.ACCENT_HOVER,
            unselected_color=ui.CARD2, unselected_hover_color=ui.LINE)
        self.min_size.set("10 MB")
        self.min_size.pack(side="left")

        self.tree = ui.table(
            self.frame,
            [("size", "Tamaño", 110, False), ("date", "Modificado", 140, False), ("where", "Carpeta", 320, True)],
            height=14, selectmode="extended", tree_title="Archivo")
        bar = ctk.CTkFrame(self.frame, fg_color="transparent")
        bar.pack(fill="x")
        ui.button(bar, "Marcar todas menos la más antigua", self.mark_copies, "ghost", 290).pack(side="left")
        ui.button(bar, "Enviar a la Papelera", self.delete, "danger", 200).pack(side="left", padx=8)
        ui.label(self.frame, "En cada grupo, la primera línea es la copia más antigua. "
                             "Siempre se conserva al menos una copia.", 11, ui.DIM, anchor="w").pack(fill="x", pady=(8, 0))
        self.rows = {}
        if DuplicatesPage.groups:
            self.paint(DuplicatesPage.groups)

    def pick_folder(self):
        chosen = filedialog.askdirectory(initialdir=DuplicatesPage.folder, parent=self.app)
        if chosen:
            DuplicatesPage.folder = os.path.normpath(chosen)
            self.where.configure(text=f"Carpeta: {DuplicatesPage.folder}")

    def search(self):
        folder, mb = DuplicatesPage.folder, self.sizes[self.min_size.get()]
        self.summary.configure(text="Buscando… en carpetas grandes puede tardar un par de minutos.")
        self.app.run("Buscar duplicados", lambda: s.find_duplicates(folder, mb), self.found)

    def found(self, groups):
        DuplicatesPage.groups = groups
        waste = sum(g["waste"] for g in groups)
        self.app.log(f"Duplicados: {len(groups)} grupo(s), {s.human(waste)} recuperables.", "ok")
        if self.alive():
            self.paint(groups)

    def paint(self, groups):
        waste = sum(g["waste"] for g in groups)
        self.summary.configure(
            text=f"{len(groups)} grupo(s) de copias  ·  {s.human(waste)} recuperables" if groups
            else "No se han encontrado archivos repetidos con ese tamaño mínimo.")
        self.tree.delete(*self.tree.get_children())
        self.rows = {}
        for gi, g in enumerate(groups):
            name = os.path.basename(g["paths"][0])
            parent = self.tree.insert(
                "", "end", iid=f"g{gi}", open=gi < 3,
                text=f"{name}   ·   {len(g['paths'])} copias   ·   sobran {s.human(g['waste'])}",
                values=(s.human(g["size"]), "", ""))
            for fi, path in enumerate(g["paths"]):
                iid = f"f{gi}-{fi}"
                self.rows[iid] = (gi, path)
                try:
                    when = f"{datetime.fromtimestamp(os.path.getmtime(path)):%d/%m/%Y}"
                except OSError:
                    when = "—"
                self.tree.insert(parent, "end", iid=iid,
                                 text=("más antigua · " if fi == 0 else "copia · ") + os.path.basename(path),
                                 values=(s.human(g["size"]), when, os.path.dirname(path)))

    def mark_copies(self):
        self.tree.selection_set([iid for iid in self.rows if not iid.endswith("-0")])

    def delete(self):
        chosen = [iid for iid in self.tree.selection() if iid in self.rows]
        if not chosen:
            return self.app.log("Marca los archivos que quieras quitar.", "warn")
        per_group = {}
        for iid in chosen:
            gi, path = self.rows[iid]
            per_group.setdefault(gi, []).append(path)
        for gi, paths in per_group.items():
            if len(paths) == len(DuplicatesPage.groups[gi]["paths"]):
                return self.app.log(
                    f"En «{os.path.basename(paths[0])}» has marcado todas las copias. "
                    "Deja al menos una sin marcar.", "warn")
        paths = [p for group in per_group.values() for p in group]
        freed = sum(DuplicatesPage.groups[gi]["size"] * len(ps) for gi, ps in per_group.items())
        if not self.app.confirm(
                "Enviar a la Papelera",
                f"Se enviarán {len(paths)} archivo(s) a la Papelera ({s.human(freed)}).\n"
                "Podrás recuperarlos desde allí.\n\n¿Continuar?"):
            return
        self.app.run("Enviar a la Papelera", lambda: s.send_to_recycle_bin(paths), self.deleted)

    def deleted(self, moved):
        self.app.log(f"{moved} archivo(s) en la Papelera.", "ok" if moved else "warn")
        if self.alive():
            self.search()
