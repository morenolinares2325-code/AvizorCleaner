"""Tema y componentes comunes de la interfaz."""

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

# --- paleta: neón sobre fondo oscuro
BG, SIDE, CARD, CARD2, LINE = "#070a11", "#0a0f18", "#111926", "#18212f", "#243146"
TEXT, DIM = "#e9eef7", "#7f8da6"
CYAN, MAGENTA, PURPLE = "#22d3ee", "#ff3d9a", "#a855f7"
OK, WARN, BAD = "#2ee6a8", "#fbbf24", "#ff5c7a"
ACCENT, ACCENT_HOVER = CYAN, "#67e8f9"


def mix(color, other, amount):
    """Mezcla dos colores. amount=0 deja `color`; amount=1 devuelve `other`."""
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def font(size, weight="normal"):
    return ctk.CTkFont(family="Segoe UI", size=size, weight=weight)


def level_color(pct):
    return OK if pct < 60 else WARN if pct <= 80 else BAD


def card(parent, pad=True, accent=None, **kw):
    """Tarjeta con borde. Con `accent` el borde toma ese color de neón."""
    border = kw.pop("border", None) or (mix(accent, LINE, 0.55) if accent else LINE)
    f = ctk.CTkFrame(parent, corner_radius=14, fg_color=CARD, border_width=1,
                     border_color=border, **kw)
    if pad:
        f.pack(fill="x", pady=(0, 14))
    return f


def glow_card(parent, accent, radius=16):
    """Tarjeta con halo de neón alrededor. Devuelve (halo, contenido)."""
    halo = ctk.CTkFrame(parent, corner_radius=radius, fg_color=mix(accent, BG, 0.22))
    inner = ctk.CTkFrame(halo, corner_radius=radius - 2, fg_color=CARD,
                         border_width=1, border_color=mix(accent, LINE, 0.4))
    inner.pack(fill="both", expand=True, padx=2, pady=2)
    return halo, inner


def label(parent, text="", size=13, color=TEXT, weight="normal", **kw):
    return ctk.CTkLabel(parent, text=text, font=font(size, weight), text_color=color, **kw)


def underline(parent, accent, width=30):
    """Pequeña barra de neón bajo un título."""
    bar = ctk.CTkFrame(parent, height=3, width=width, corner_radius=2, fg_color=accent)
    bar.pack_propagate(False)
    return bar


def button(parent, text, command, kind="primary", width=130, height=34):
    colors = {"primary": (CYAN, ACCENT_HOVER, BG),
              "ghost": (CARD2, mix(CYAN, CARD2, 0.35), TEXT),
              "danger": (mix(BAD, CARD, 0.65), BAD, "#ffd9e0"),
              "ok": (mix(OK, CARD, 0.7), OK, "#caffe9")}[kind]
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=height,
                         corner_radius=9, fg_color=colors[0], hover_color=colors[1],
                         text_color=colors[2], font=font(13, "bold"),
                         border_width=1, border_color=mix(colors[1], CARD, 0.55))


def action_row(parent, title, desc, text, command, kind="ghost"):
    c = card(parent, pad=False)
    c.pack(fill="x", pady=(0, 8))
    c.grid_columnconfigure(0, weight=1)
    label(c, title, 14, weight="bold", anchor="w").grid(row=0, column=0, sticky="w", padx=18, pady=(11, 0))
    label(c, desc, 12, DIM, anchor="w").grid(row=1, column=0, sticky="w", padx=18, pady=(0, 11))
    button(c, text, command, kind).grid(row=0, column=1, rowspan=2, padx=16)
    return c


def section(parent, text, accent=CYAN):
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(fill="x", pady=(10, 8))
    bar = ctk.CTkFrame(row, width=3, height=14, corner_radius=2, fg_color=accent)
    bar.pack(side="left", padx=(0, 8))
    bar.pack_propagate(False)
    label(row, text.upper(), 11, mix(accent, TEXT, 0.35), "bold").pack(side="left")


def metric(parent, title, column, columns=3, accent=CYAN):
    """Tarjeta de métrica con halo. Devuelve la función que la actualiza."""
    parent.grid_columnconfigure(column, weight=1, uniform="metric")
    halo, c = glow_card(parent, accent)
    halo.grid(row=0, column=column, sticky="nsew",
              padx=(0 if column == 0 else 6, 0 if column == columns - 1 else 6))
    label(c, title.upper(), 11, mix(accent, TEXT, 0.2), "bold").pack(anchor="w", padx=18, pady=(14, 5))
    underline(c, accent).pack(anchor="w", padx=18)
    value = label(c, "--", 32, weight="bold")
    value.pack(anchor="w", padx=18, pady=(6, 0))
    bar = ctk.CTkProgressBar(c, height=7, corner_radius=4, fg_color=mix(CARD2, BG, 0.4))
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


class Ring(tk.Canvas):
    """Anillo de progreso con brillo, para la puntuación de salud."""

    def __init__(self, parent, size=132, caption="SALUD"):
        scale = ctk.ScalingTracker.get_widget_scaling(parent)
        self.px = int(size * scale)
        super().__init__(parent, width=self.px, height=self.px, bg=CARD, highlightthickness=0)
        self.caption = caption
        self.value, self.color = 0, CYAN

    def set(self, value, color):
        self.value, self.color = value, color
        self.draw()

    def draw(self):
        self.delete("all")
        p = self.px
        box = (p * 0.12, p * 0.12, p * 0.88, p * 0.88)
        self.create_oval(*box, outline=mix(LINE, CARD, 0.25), width=max(2, int(p * 0.05)))
        extent = -359.9 * max(self.value, 0.5) / 100
        for width, fade in ((0.115, 0.80), (0.08, 0.45), (0.05, 0.0)):
            self.create_arc(*box, start=90, extent=extent, style="arc",
                            outline=mix(self.color, CARD, fade), width=max(2, int(p * width)))
        self.create_text(p / 2, p / 2 - p * 0.03, text=str(round(self.value)),
                         fill=self.color, font=("Segoe UI", int(p * 0.25), "bold"))
        self.create_text(p / 2, p / 2 + p * 0.19, text=self.caption,
                         fill=DIM, font=("Segoe UI", max(7, int(p * 0.075)), "bold"))


class Graph(tk.Canvas):
    """Gráfica de líneas 0-100 con trazo de neón."""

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
            self.create_line(0, y, w, y, fill=mix(LINE, CARD, 0.35), dash=(2, 5))
            self.create_text(4, y - 7, text=f"{pct}%", fill=DIM, anchor="w", font=("Segoe UI", 8))
        step = w / (self.points - 1)
        for serie, color in zip(self.data, self.colors):
            if len(serie) < 2:
                continue
            offset = self.points - len(serie)
            xy = []
            for i, v in enumerate(serie):
                xy += [(offset + i) * step, h - 2 - (h - 4) * min(v, 100) / 100]
            for width, fade in ((7, 0.84), (4, 0.55), (2, 0.0)):
                self.create_line(*xy, fill=mix(color, CARD, fade), width=width, smooth=True)


def table(parent, columns, height=10, selectmode="browse", tree_title=None):
    """Tabla oscura. columns = [(clave, título, ancho, se_estira)].

    Con tree_title la primera columna es un árbol desplegable.
    """
    style = ttk.Style()
    style.theme_use("clam")
    scale = ctk.ScalingTracker.get_widget_scaling(parent)
    style.configure("Av.Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                    rowheight=int(28 * scale), borderwidth=0, font=("Segoe UI", 10))
    style.configure("Av.Treeview.Heading", background=CARD2, foreground=mix(CYAN, TEXT, 0.4),
                    borderwidth=0, font=("Segoe UI", 10, "bold"), padding=6)
    style.map("Av.Treeview", background=[("selected", mix(CYAN, CARD, 0.55))],
              foreground=[("selected", TEXT)])
    style.map("Av.Treeview.Heading", background=[("active", LINE)])
    style.layout("Av.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    box = card(parent, accent=CYAN)
    tree = ttk.Treeview(box, columns=[c[0] for c in columns],
                        show="tree headings" if tree_title else "headings",
                        height=height, style="Av.Treeview", selectmode=selectmode)
    if tree_title:
        tree.heading("#0", text=tree_title, anchor="w")
        tree.column("#0", width=420, stretch=True)
    for key, title, width, stretch in columns:
        tree.heading(key, text=title, anchor="w")
        tree.column(key, width=width, stretch=stretch, anchor="w")
    scroll = ctk.CTkScrollbar(box, command=tree.yview, button_color=mix(CYAN, CARD2, 0.5))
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
