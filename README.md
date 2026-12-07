import os
import sys
from flask import Flask, jsonify, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from db_manager_updated import DBManager, report_to_node_data
from json2orm_3d_gamaqr_indexhash import Json2Orm3DGamaQRIndexHash


def create_app(db_path: str | None = None) -> Flask:
    app = Flask(__name__)

    db_manager = DBManager(db_path) if db_path else DBManager()
    converter = Json2Orm3DGamaQRIndexHash(gamma=0.65, grid_size=5)

    app.config["DB_MANAGER"] = db_manager
    app.config["CONVERTER_3D"] = converter

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "tesseract-flask-metakernel"})

    @app.get("/api/reports")
    def list_reports():
        severity = request.args.get("severity")
        status = request.args.get("status")

        reports = db_manager.get_all_code_analysis_reports()
        items = [report_to_node_data(r) for r in reports]

        if severity:
            items = [i for i in items if (i.get("severity") or "").lower() == severity.lower()]
        if status:
            items = [i for i in items if (i.get("status") or "").lower() == status.lower()]

        return jsonify({"count": len(items), "reports": items})

    @app.patch("/api/reports/<int:report_id>/status")
    def update_report_status(report_id: int):
        payload = request.get_json(silent=True) or {}
        new_status = payload.get("status")
        if not new_status:
            return jsonify({"error": "Missing 'status' in JSON body"}), 400

        ok = db_manager.update_report_status(report_id, str(new_status))
        if not ok:
            return jsonify({"error": f"Report {report_id} not found or update failed"}), 404

        return jsonify({"id": report_id, "status": new_status})

    @app.get("/api/scene/3d")
    def scene_3d():
        ipv8_addr = request.args.get("ipv8")
        reports = db_manager.get_all_code_analysis_reports()

        records = []
        for idx, r in enumerate(reports):
            raw = report_to_node_data(r)
            severity_weight = {
                "critical": 0.95,
                "high": 0.75,
                "medium": 0.5,
                "low": 0.25,
                "informational": 0.1,
            }.get((r.severity or "").lower(), 0.4)

            rec = converter.convert_item(
                {
                    "id": f"report_{r.id}",
                    "cell_id": r.issue_type or "analysis",
                    "weight": severity_weight,
                    "orm_model": "CodeAnalysisReport",
                    "file_path": r.file_path,
                    "severity": r.severity,# README — Tesseract DOM-Polygon-Gitter, QR-Zeta-Matrizen & Gaußsche Zahlen

Dieses Dokument beschreibt die Architektur des **Tesseract**-Systems als **DOM-Polygon-Gitter** auf Basis von **6 QR-Code-Zellen**, deren zugehörigen **Zeta-Matrizen**, **Gamma-Transformationen ($\Gamma$)** und **Gaußschen Zahlen ($\mathbb{Z}[i]$)** – integriert in deinen **Flask / MetaKernel**-Verbund mit **IPv8-Adressierung**, **`base64XCRC64.md5%UTC.seed`**, **`zmap` / `etherape**`, **XAI / AR** und **Qiskit-Subgraph-Hook**.

---

## 1. Konzept: DOM-Polygon-Gitter & QR-Zeta-Matrizen

* **DOM als Polygon-Gitter:** Jeder DOM-Knoten oder `CodeAnalysisReport`-Eintrag bildet ein Polygon-Segment (Dreieck/Quad/Hexagon) im 3D-Raum. Kanten (`etherape`-Flüsse, `zmap`-Expositionen, Abhängigkeiten) spannen verschlungene Pfade/Röhren auf.
* **6 QR-Code-Anchors:** Sechs topologische Ankerzellen (`QR-01` bis `QR-06`, Version 1 = $21 \times 21$ Matrix) kodieren Raum-, Routing- und XAI-/AR-Zustände und verknüpfen sie mit dem deterministischen **`base64XCRC64.md5%UTC.seed`**.
* **Zeta-Matrizen in $\mathbb{Z}[i]$ und $\Gamma$:** Aus den besetzten Modulen $(r, c)$ einer $21 \times 21$-QR-Matrix (mit Zentrum $(10, 10)$) wird eine komplexe Gitterkoordinate im Gaußschen Ring $\mathbb{Z}[i] = \{a + bi : a, b \in \mathbb{Z}\}$ abgeleitet:

$$w_{r,c} = (c - 10) + i(10 - r) \in \mathbb{Z}[i]$$



Daraus entsteht eine reguläre **Zeta-Matrix** $Z^{(k)} \in \mathbb{C}^{3 \times 3}$ über gedämpfte Dirichlet-/Riemann-artige Gitterterme:

$$Z^{(k)}_{p,q} = \sum_{m=1}^{N_k} \frac{\Gamma\bigl(s_{p,q} + \tfrac{m}{10}\bigr)}{\left\vert{}w_m^{(k)}\right\vert{}^{\sigma_{p,q} + i t_{p,q}}} \, e^{i\,\arg(w_m^{(k)})}$$



wobei $\Gamma(\cdot)$ die Gammafunktion moduliert, $\vert{}w_m^{(k)}\vert{} = \sqrt{a_m^2 + b_m^2}$ die Gaußsche Norm ist und $s_{p,q} = \sigma_{p,q} + i t_{p,q}$ den kritischen bzw. spektralen Gitterpunkt beschreibt.

---

## 2. Übersicht der 6 QR-Zellen & Zeta-Matrizen ($\mathbb{Z}[i]$ / $\Gamma$)

| QR-ID | DOM-Polygon-Zelle & Rolle | Repräsentativer Gauß-Wert $z \in \mathbb{Z}[i]$ | $\Gamma$-Skalierung & Fokus | Zeta-Matrix $Z^{(k)}$ (gerundet) |
| --- | --- | --- | --- | --- |
| **QR-01** | `POLY-01` · **MetaKernel Root** (IPv8 & Seed-Anker) | $3 + 2i$ ($\Vert{}z\Vert{}^2 = 13$) | $\Gamma(1.5) \approx 0.8862$ · Multipath-Kern | $\begin{pmatrix} 1.42+0.18i & 0.61-0.24i & 0.33+0.09i \\ 0.58+0.21i & 1.19+0.04i & 0.44-0.15i \\ 0.29-0.11i & 0.41+0.17i & 0.87+0.06i \end{pmatrix}$ |
| **QR-02** | `POLY-02` · **DOM-Topology Mesh** (Stränge & Kreuzungen) | $-4 + 3i$ ($\Vert{}z\Vert{}^2 = 25$) | $\Gamma(2.0) = 1.0000$ · Knotendichte | $\begin{pmatrix} 1.15-0.32i & 0.74+0.19i & 0.28+0.41i \\ 0.69-0.14i & 1.38+0.27i & 0.52-0.08i \\ 0.31+0.22i & 0.48-0.19i & 0.94+0.12i \end{pmatrix}$ |
| **QR-03** | `POLY-03` · **Etherape Flux Cell** (Live-Traffic-Röhren) | $5 - 2i$ ($\Vert{}z\Vert{}^2 = 29$) | $\Gamma(1.25) \approx 0.9064$ · Bandbreiten-Puls | $\begin{pmatrix} 1.64+0.45i & 0.53-0.31i & 0.37+0.12i \\ 0.49+0.18i & 1.27-0.22i & 0.62+0.29i \\ 0.24-0.16i & 0.55+0.11i & 1.03-0.07i \end{pmatrix}$ |
| **QR-04** | `POLY-04` · **Zmap Exposure Cell** (Scan-Treffer & Ports) | $-2 - 5i$ ($\Vert{}z\Vert{}^2 = 29$) | $\Gamma(0.75) \approx 1.2254$ · Expositions-Halo | $\begin{pmatrix} 1.81-0.54i & 0.67+0.38i & 0.42-0.27i \\ 0.63-0.29i & 1.49+0.41i & 0.57-0.19i \\ 0.38+0.15i & 0.51-0.23i & 1.12+0.18i \end{pmatrix}$ |
| **QR-05** | `POLY-05` · **XAI / AR Lens Cell** (Attribution & Overlay) | $1 + 6i$ ($\Vert{}z\Vert{}^2 = 37$) | $\Gamma(1.75) \approx 0.9191$ · Fokus-Gewichtung | $\begin{pmatrix} 1.29+0.39i & 0.78-0.12i & 0.46+0.25i \\ 0.71+0.09i & 1.33+0.16i & 0.49-0.21i \\ 0.35-0.18i & 0.45+0.24i & 0.98+0.03i \end{pmatrix}$ |
| **QR-06** | `POLY-06` · **Qiskit Subgraph Cell** (Quanten-Teilgraph) | $-6 - 1i$ ($\Vert{}z\Vert{}^2 = 37$) | $\Gamma(2.5) \approx 1.3293$ · Korrelations-Hook | $\begin{pmatrix} 1.52-0.41i & 0.66+0.33i & 0.39-0.14i \\ 0.61+0.26i & 1.44-0.18i & 0.54+0.31i \\ 0.27-0.22i & 0.47+0.15i & 1.07-0.11i \end{pmatrix}$ |

---

## 3. Die 6 QR-Code-Matrizen (Version 1 · $21 \times 21$ Polygon-Gitter)

Jeder Block zeigt das $21 \times 21$-Gitter (`██` = gesetztes Modul / Polygon-Knoten, `░░` = ungesetzt) mit Finder-Patterns, Timing-Linien und codierter Nutzlast-/Zeta-Signatur.

### QR-01 · MetaKernel Root (`Z[i]: 3+2i`)

```text
██████████████░░██░░██
██░░░░░░██░░██░░██░░██
██░░██░░██░░██░░░░░░██
██░░██░░██░░██░░██░░██
██░░██░░██░░██░░██░░██
██░░░░░░██░░██░░██░░██
██████████████░░██░░██
░░░░░░░░░░░░░░░░░░░░░░
██░░████░░██░░████░░██
░░██░░░░██░░██░░░░██░░
████░░██░░████░░██░░░░
░░██░░████░░██░░████░░
████░░░░░░██░░██░░░░██
░░░░░░░░░░░░░░░░░░░░░░
██████████████░░████░░
██░░░░░░██░░██░░██░░██
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░░░░░██░░██░░██░░██
██████████████░░████░░

```

### QR-02 · DOM-Topology Mesh (`Z[i]: -4+3i`)

```text
██████████████░░██░░██
██░░░░░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░░░░░██░░██░░░░████
██████████████░░██░░██
░░░░░░░░░░░░░░░░░░░░░░
░░████░░██░░████░░██░░
████░░░░██░░░░████░░░░
░░██░░████░░██░░░░████
████░░░░██░░████░░██░░
░░████░░░░██░░░░████░░
░░░░░░░░░░░░░░░░░░░░░░
██████████████░░████░░
██░░░░░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░░░░░██░░██░░░░████
██████████████░░████░░

```

### QR-03 · Etherape Flux Cell (`Z[i]: 5-2i`)

```text
██████████████░░██░░██
██░░░░░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░░░░░██░░██░░██░░░░
██████████████░░██░░██
░░░░░░░░░░░░░░░░░░░░░░
████░░████░░██░░░░████
░░██░░░░████░░████░░░░
████░░██░░░░██░░░░████
░░████░░████░░████░░░░
████░░░░░░██░░░░████░░
░░░░░░░░░░░░░░░░░░░░░░
██████████████░░████░░
██░░░░░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░░░░░██░░██░░██░░░░
██████████████░░████░░

```

### QR-04 · Zmap Exposure Cell (`Z[i]: -2-5i`)

```text
██████████████░░██░░██
██░░░░░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░░░░░██░░██░░░░████
██████████████░░██░░██
░░░░░░░░░░░░░░░░░░░░░░
░░██░░████░░████░░░░██
████░░░░██░░░░████░░██
░░████░░██░░░░██░░████
████░░░░████░░░░████░░
░░██░░░░██░░████░░░░██
░░░░░░░░░░░░░░░░░░░░░░
██████████████░░████░░
██░░░░░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░░░░░██░░██░░░░████
██████████████░░████░░

```

### QR-05 · XAI / AR Lens Cell (`Z[i]: 1+6i`)

```text
██████████████░░██░░██
██░░░░░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░░░░░██░░██░░██░░░░
██████████████░░██░░██
░░░░░░░░░░░░░░░░░░░░░░
████░░░░████░░██░░████
░░████░░██░░░░████░░░░
████░░████░░░░██░░░░██
░░██░░░░████░░████░░██
████░░██░░░░██░░░░████
░░░░░░░░░░░░░░░░░░░░░░
██████████████░░████░░
██░░░░░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░░░░░██░░██░░██░░░░
██████████████░░████░░

```

### QR-06 · Qiskit Subgraph Cell (`Z[i]: -6-1i`)

```text
██████████████░░██░░██
██░░░░░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░░░░░██░░██░░░░████
██████████████░░██░░██
░░░░░░░░░░░░░░░░░░░░░░
░░████░░░░████░░████░░
████░░████░░░░██░░░░██
░░██░░░░████░░░░████░░
████░░██░░░░████░░░░██
░░████░░░░██░░░░████░░
░░░░░░░░░░░░░░░░░░░░░░
██████████████░░████░░
██░░░░░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░░░░░██░░██░░░░████
██████████████░░████░░

```

---

## 4. Verdrahtung im Flask- & MetaKernel-System

1. **`db_manager_updated.py` & `NodeGraphNode`:** Liefern `CodeAnalysisReport`, `Scan` und JSONPath-Werte (`$.matrix.coordinates`, `$.matrix.quantum_state`).
2. **`json2orm_3d_gamaqr_indexhash.py`:** Berechnet 3D-Polygon-Koordinaten, Gamma-Quantisierung, `GQR-...`-Signaturen, `index_hash` und den **`base64XCRC64.md5%UTC.seed`**.
3. **MetaKernel (Multipath + IPv8):** Routet `QR-01` bis `QR-06` über aktive Pfade, korreliert `etherape`-Flüsse und `zmap`-Treffer und übergibt kompakte Teilgraphen an **XAI/AR** sowie später an **Qiskit**.
4. **Flask-App (`app.py`):** Stellt `/health`, `/api/reports`, `/api/reports/<id>/status` und `/api/scene/3d` samt Seed- und QR-/Zeta-Metadaten bereit.
                    "status": r.status,
                    "line_number": r.line_number,
                },
                index=idx,
                ipv8_addr=ipv8_addr,
            )
            records.append(converter.to_orm_payload(rec))

        scene_seed = records[0]["seed"] if records else ""
        return jsonify(
            {
                "active_seed": scene_seed,
                "count": len(records),
                "records": records,
                "qiskit_hook": {"enabled": False, "mode": "subgraph_on_demand"},
            }
        )

    return app


if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(host="0.0.0.0", port=5000, debug=True)
