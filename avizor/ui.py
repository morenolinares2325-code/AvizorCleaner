"""Tema y componentes comunes de la interfaz."""

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

BG, SIDE, CARD, CARD2, LINE = "#0b0f17", "#0e131d", "#141b28", "#1c2536", "#232e42"
TEXT, DIM = "#e8edf6", "#8592a8"
ACCENT, ACCENT_HOVER = "#2f81f7", "#1f6feb"
OK, WARN, BAD = "#34d399", "#fbbf24", "#f87171"


def font(size, weight="normal"):
    return ctk.CTkFont(family="Segoe UI", size=size, weight=weight)


def level_color(pct):
    return OK if pct < 60 else WARN if pct <= 80 else BAD


def card(parent, pad=True, **kw):
    f = ctk.CTkFrame(parent, corner_radius=14, fg_color=CARD, border_width=1,
                     border_color=kw.pop("border", LINE), **kw)
    if pad:
        f.pack(fill="x", pady=(0, 14))
    return f


def label(parent, text="", size=13, color=TEXT, weight="normal", **kw):
    return ctk.CTkLabel(parent, text=text, font=font(size, weight), text_color=color, **kw)


def button(parent, text, command, kind="primary", width=130, height=34):
    colors = {"primary": (ACCENT, ACCENT_HOVER, "#ffffff"),
              "ghost": (CARD2, LINE, TEXT),
              "danger": ("#3a1d24", "#5a2630", "#ffb4bd"),
              "ok": ("#12392c", "#18513e", "#8ff0cb")}[kind]
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=height,
                         corner_radius=8, fg_color=colors[0], hover_color=colors[1],
                         text_color=colors[2], font=font(13, "bold"))


def action_row(parent, title, desc, text, command, kind="ghost"):
    c = card(parent, pad=False)
    c.pack(fill="x", pady=(0, 8))
    c.grid_columnconfigure(0, weight=1)
    label(c, title, 14, weight="bold", anchor="w").grid(row=0, column=0, sticky="w", padx=18, pady=(11, 0))
    label(c, desc, 12, DIM, anchor="w").grid(row=1, column=0, sticky="w", padx=18, pady=(0, 11))
    button(c, text, command, kind).grid(row=0, column=1, rowspan=2, padx=16)
    return c


def section(parent, text):
    label(parent, text.upper(), 11, DIM, "bold", anchor="w").pack(fill="x", pady=(8, 8))


def metric(parent, title, column, columns=3):
    parent.grid_columnconfigure(column, weight=1, uniform="metric")
    c = card(parent, pad=False)
    c.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 6,
                                                     0 if column == columns - 1 else 6))
    label(c, title.upper(), 11, DIM, "bold").pack(anchor="w", padx=18, pady=(14, 0))
    value = label(c, "--", 32, weight="bold")
    value.pack(anchor="w", padx=18)
    bar = ctk.CTkProgressBar(c, height=6, fg_color=CARD2)
    bar.pack(fill="x", padx=18, pady=4)
    bar.set(0)
    sub = label(c, "", 11, DIM)
    sub.pack(anchor="w", padx=18, pady=(0, 12))

    def update(pct, text):
        color = level_color(pct)
        value.configure(text=f"{pct:.0f}%", text_color=color)
        bar.configure(progress_color=color)
        bar.set(min(pct, 100) / 100)
        sub.configure(text=text)
    return update


class Graph(tk.Canvas):
    """Gráfica de líneas 0-100 sin dependencias."""

    def __init__(self, parent, series, points=60, height=150):
        super().__init__(parent, height=height, bg=CARD, highlightthickness=0)
        self.colors = series
        self.points = points
        self.data = [[] for _ in series]
        self.bind("<Configure>", lambda _e: self.draw())

    def push(self, *values):
        for serie, value in zip(self.data, values):
            serie.append(value)
            del serie[:-self.points]
        self.draw()

    def draw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        for pct in (25, 50, 75):
            y = h - h * pct / 100
            self.create_line(0, y, w, y, fill=LINE, dash=(2, 4))
            self.create_text(4, y - 7, text=f"{pct}%", fill=DIM, anchor="w", font=("Segoe UI", 8))
        step = w / (self.points - 1)
        for serie, color in zip(self.data, self.colors):
            offset = self.points - len(serie)
            xy = []
            for i, v in enumerate(serie):
                xy += [(offset + i) * step, h - 2 - (h - 4) * min(v, 100) / 100]
            if len(serie) > 1:
                self.create_line(*xy, fill=color, width=2)


def table(parent, columns, height=10, selectmode="browse", tree_title=None):
    """Tabla oscura. columns = [(clave, título, ancho, se_estira)].

    Con tree_title la primera columna es un árbol desplegable.
    """
    style = ttk.Style()
    style.theme_use("clam")
    scale = ctk.ScalingTracker.get_widget_scaling(parent)
    style.configure("Av.Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                    rowheight=int(28 * scale), borderwidth=0, font=("Segoe UI", 10))
    style.configure("Av.Treeview.Heading", background=CARD2, foreground=DIM, borderwidth=0,
                    font=("Segoe UI", 10, "bold"), padding=6)
    style.map("Av.Treeview", background=[("selected", ACCENT_HOVER)])
    style.map("Av.Treeview.Heading", background=[("active", LINE)])
    style.layout("Av.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    box = card(parent)
    tree = ttk.Treeview(box, columns=[c[0] for c in columns],
                        show="tree headings" if tree_title else "headings",
                        height=height, style="Av.Treeview", selectmode=selectmode)
    if tree_title:
        tree.heading("#0", text=tree_title, anchor="w")
        tree.column("#0", width=420, stretch=True)
    for key, title, width, stretch in columns:
        tree.heading(key, text=title, anchor="w")
        tree.column(key, width=width, stretch=stretch, anchor="w")
    scroll = ctk.CTkScrollbar(box, command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y", padx=(0, 6), pady=8)
    tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
    return tree


def selected(tree):
    sel = tree.selection()
    return sel[0] if sel else None


class Page:
    """Base de cada pantalla."""
    title = ""
    subtitle = ""
    interval = 0  # ms entre refrescos; 0 = sin refresco

    def __init__(self, app, frame):
        self.app = app
        self.frame = frame

    def alive(self):
        return bool(self.frame.winfo_exists())

    def build(self):
        raise NotImplementedError

    def tick(self):
        pass
