import os
import sys
import tkinter as tk
from tkinter import ttk
import datetime
from typing import Any
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from db_manager_updated import DBManager
from plugin_manager import PluginManager
from plugins.gui_stream_base import apply_dark_theme
from flask import jsonify, request
from json2orm_3d_gamaqr_indexhash import Json2Orm3DGamaQRIndexHash, build_utc_seed

def dom_mod2_3_to_3d_records(
    dom_root: dict[str, Any],
    converter: Json2Orm3DGamaQRIndexHash,
    ipv8_addr: str | None = None,
    utc_dt: datetime.datetime | None = None,
) -> list[dict[str, Any]]:
    """Wandelt ausgewählte DOM-Knoten (step % 3 == 2) in 3D-/GamaQR-/Seed-Payloads um."""
    selected = collect_mod2_3_nodes(dom_root)
    records: list[dict[str, Any]] = []

    for idx, entry in enumerate(selected):
        qr_idx = int(entry.get("qr_anchor_index", 0))
        depth = int(entry.get("depth", 0))
        weight = min(1.0, max(0.05, (depth + 1) / 10.0))

        item = {
            "id": entry["id"],
            "cell_id": f"QR-0{qr_idx + 1}:{entry['tag']}",
            "orm_model": "NodeGraphNode",
            "weight": weight,
            "step": entry["step"],
            "depth": depth,
            "qr_anchor_index": qr_idx,
            "attrs": entry.get("attrs", {}),
        }
        rec = converter.convert_item(
            item=item,
            index=idx,
            ipv8_addr=ipv8_addr,
            utc_dt=utc_dt,
        )
        records.append(converter.to_orm_payload(rec))

    return records
def collect_mod2_3_nodes(node: dict, step: int = 0, depth: int = 0, max_depth: int = 32, visited: set | None = None, out: list | None = None) -> list[dict]:
    if visited is None:
        visited = set()
    if out is None:
        out = []

    node_id = str(node.get("id") or f"dom_{depth}_{step}")
    if depth > max_depth or node_id in visited:
        return out

    visited.add(node_id)
    if step % 3 == 2:
        out.append(
            {
                "step": step,
                "depth": depth,
                "id": node_id,
                "tag": str(node.get("tag") or "node"),
                "qr_anchor_index": (step // 3) % 6,
                "attrs": node.get("attrs", {}),
            }
        )

    next_step = step + 1
    for child in node.get("children") or []:
        collect_mod2_3_nodes(child, step=next_step, depth=depth + 1, max_depth=max_depth, visited=visited, out=out)
        next_step += 1

    return out

class MetavisualizerApp:
    """
    Hauptanwendung des Tesseract Metavisualizers.
    Verwaltet GUI-Tabs, Plugins, zentrale DB-Anbindung und den Einstieg
    in die 3D-Multicell-Visualisierung (PyOpenGL, XAI, AR, MetaKernel, Qiskit).
    """

    def __init__(self, root: tk.Tk, db_manager: DBManager | None = None):
        self.root = root
        self.root.title("Tesseract Metavisualizer")
        self.root.geometry("1120x780")

        apply_dark_theme(self.root)

        self.db_manager = db_manager if db_manager is not None else DBManager()
        self.plugin_manager = PluginManager()

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.placeholder_labels: dict[str, tk.Label] = {}
        self._create_tabs()
        self._load_and_integrate_plugins()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # Optional: Regelmäßiges Update für Plugins/Streams aktivieren
        # self.root.after(5000, self._periodic_plugin_update)

    def _create_placeholder_tab(self, key: str, tab_title: str, heading: str, subtitle: str) -> ttk.Frame:
        frame = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(frame, text=tab_title)

        header = tk.Label(
            frame,
            text=heading,
            foreground="#00FFCC",
            background="#222222",
            font=("Consolas", 15, "bold"),
        )
        header.pack(pady=(45, 10))

        body = tk.Label(
            frame,
            text=subtitle,
            foreground="#00FF00",
            background="#222222",
            font=("Consolas", 11),
            wraplength=860,
            justify="center",
        )
        body.pack(pady=8)
        self.placeholder_labels[key] = body
        return frame

    def _create_tabs(self):
        """Erstellt die Grund-Tabs im Metavisualizer."""
        # 1. 3D-DOM-Multicell / OSI & Knotentheorie (PyOpenGL + XAI + AR + Qiskit-Hook)
        self.overview_frame = self._create_placeholder_tab(
            key="overview",
            tab_title="3D Multicell / OSI",
            heading="PyOpenGL 3D-DOM-Multicell-Visualizer (XAI / AR / Knotentheorie)",
            subtitle=(
                "Geplant: 3D-Multicells & Röhren (Traffic-Raten aus etherape, Scan-Treffer aus zmap), "
                "XAI-Attributionen, AR-Overlay, MetaKernel-Multipath (IPv8 + base64XCRC64.md5%UTC.seed) "
                "und Qiskit-Subgraph-Analyse."
            ),
        )

        # 2. Netzwerk-Scans (zmap / etherape / IPv8)
        self.scan_frame = self._create_placeholder_tab(
            key="scans",
            tab_title="Netzwerk-Scans",
            heading="Netzwerk-Scans & Live-Telemetrie",
            subtitle=(
                "Steuerung und Korrelation von zmap-Scans, etherape-Flüssen und IPv8-Endpunkten "
                "über den MetaKernel-Gateway."
            ),
        )

        # 3. Modul-Manager
        self.module_frame = self._create_placeholder_tab(
            key="modules",
            tab_title="Modul-Manager",
            heading="Modul- & Plugin-Verwaltung",
            subtitle="Verwaltung der Tesseract-Module, Solver-Backends (klassisch / Qiskit) und Plugins.",
        )

        # 4. System-Log (Jan's Eye Reports wird dynamisch als weiterer Tab ergänzt)
        self.log_frame = self._create_placeholder_tab(
            key="logs",
            tab_title="System-Log",
            heading="System-Logs & Stream-Status",
            subtitle="Anzeige von System-, Multipath- und Seed-Logs.",
        )

    def _attach_db_manager(self, plugin):
        """Reicht die zentrale DBManager-Instanz an ein Plugin weiter, falls unterstützt."""
        if hasattr(plugin, "set_db_manager") and callable(plugin.set_db_manager):
            plugin.set_db_manager(self.db_manager)
        elif hasattr(plugin, "db_manager"):
            plugin.db_manager = self.db_manager

    def _load_and_integrate_plugins(self):
        """Lädt Plugins und integriert ihre GUIs als neue Tabs."""
        self.plugin_manager.load_plugins()

        jan_eye_viewer_plugin = self.plugin_manager.get_plugin("Jan's Eye Reports")
        if jan_eye_viewer_plugin:
            self._attach_db_manager(jan_eye_viewer_plugin)
            plugin_gui_frame = jan_eye_viewer_plugin.create_gui(self.notebook)
            self.notebook.add(plugin_gui_frame, text=jan_eye_viewer_plugin.name)
            jan_eye_viewer_plugin.run()
            print(f"'{jan_eye_viewer_plugin.name}' Plugin-Tab hinzugefügt und gestartet.")
        else:
            print(
                "WARNUNG: 'Jan's Eye Reports' Plugin nicht gefunden. "
                "Stellen Sie sicher, dass 'plugins/jan_eye_report_viewer.py' existiert."
            )

    def _periodic_plugin_update(self):
        """Führt regelmäßige Updates für aktive Plugins aus."""
        for plugin in getattr(self.plugin_manager, "plugins", {}).values():
            if hasattr(plugin, "periodic_update") and callable(plugin.periodic_update):
                plugin.periodic_update()
        self.root.after(5000, self._periodic_plugin_update)

    def on_close(self):
        """Beendet Plugins sauber und schließt das Hauptfenster."""
        plugins = getattr(self.plugin_manager, "plugins", {})
        if isinstance(plugins, dict):
            for plugin in plugins.values():
                if hasattr(plugin, "stop") and callable(plugin.stop):
                    try:
                        plugin.stop()
                    except Exception as exc:
                        print(f"WARNUNG beim Stoppen von Plugin '{getattr(plugin, 'name', plugin)}': {exc}")
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = MetavisualizerApp(root)
    root.mainloop()    
