from .ai import AIPage
from .clean import CleanPage
from .duplicates import DuplicatesPage
from .home import HomePage, MonitorPage
from .memory import RamPage
from .programs import ProgramsPage
from .repair import DiagnosePage, NetworkPage, PerfPage

NAV = [
    ("Inicio", [("home", "Resumen"), ("monitor", "Monitor en vivo")]),
    ("Limpiar", [("cleaner", "Limpieza"), ("duplicates", "Archivos duplicados")]),
    ("Acelerar", [("ram", "Memoria RAM"), ("programs", "Programas e inicio"),
                  ("perf", "Rendimiento")]),
    ("Reparar", [("network", "Red y DNS"), ("diagnose", "Diagnóstico")]),
    ("Asistente", [("ai", "Asistente IA")]),
]

PAGES = {"home": HomePage, "monitor": MonitorPage, "cleaner": CleanPage,
         "duplicates": DuplicatesPage, "ram": RamPage,
         "programs": ProgramsPage, "perf": PerfPage, "network": NetworkPage,
         "diagnose": DiagnosePage, "ai": AIPage}
