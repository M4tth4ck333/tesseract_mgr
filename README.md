```markdown
# README — Tesseract Flask Multipath-System & 3D-DOM-Polygon-Gitter

**Tesseract** verbindet als **Flask-Service** und **MetaKernel-Multipath-Gateway** persistente Analyse- und Scan-Daten (`DBManager`, `NodeGraphNode`) mit einem **3D-DOM-Polygon-Gitter**, 
**6 QR-Code-Ankern**, **Zeta-Matrizen in $\mathbb{Z}[i]$ und $\Gamma$**, **`zmap` / `etherape`-Telemetrie**, **XAI / AR**, **PyReact** und einem **Qiskit-Subgraph-Hook** – verankert
über **IPv8-Adressierung** und deterministische **`base64XCRC64.md5%UTC.seed`**-Snapshots.

---

## 1. Systemarchitektur (Flask-Zustand)

- **Flask-App (`app.py`):** Zentraler HTTP-/JSON-Einstiegspunkt ohne Plugin-Verzeichnis oder Tkinter-Zwang. Verwaltet eine gemeinsame `DBManager`-Instanz, registriert `scene_blueprint.py` 
und liefert Reports, Status-Updates sowie 3D-/Polygon-Szenen inklusive Seed- und QR-/Zeta-Daten.
- **3D-Szenen-Blueprint (`scene_blueprint.py` + `api/scene`):** Kombiniert statische Defaults aus `api/scene`, die `2mod3.py`-Traversierung (`step % 3 == 2`) und
`SpatialEmulationBridge` (Emulator- und RISC-V-Zustände) unter `GET /api/scene/3d`.
- **Persistenz & Graph-Knoten (`db_mgr.py`):** Definiert `Scan`, `WordlistEntry`, `ExploitEntry` und `CodeAnalysisReport` über SQLAlchemy sowie `report_to_node_data()` für 
session-sichere `NodeGraphNode`-Payloads (`$.matrix.coordinates`, `$.matrix.quantum_state`) und optionale C-FFI-Brücken (`ctypes`).
- **DOM-Traversierung (`2mod3.py`):** Rekursive Traversierung (`traverse_dom_mod2_3`, `DomMod3Hit`) mit Trigger bei `step % 3 == 2` und Zuordnung auf einen der 6 QR-Anker.
- **Konverter & Signatur (`json2orm_3d_gamaqr_indexhash.py`):** Übersetzt JSON-/Telemetrie-Einträge in 3D-Koordinaten, Gamma-quantisierte `GQR-...`-Signaturen, `index_hash`
-Werte und den **`base64XCRC64.md5%UTC.seed`**.
- **MetaKernel (Multipath + IPv8):** Bündelt Streams (`zmap`, `etherape`, DOM/Reports, XAI/AR, Qiskit) über multiple Pfade und IPv8-Identitäten (`ipv8://<peer_id>/...`), reproduzierbar über
den UTC-Seed.
- **XAI, AR & Qiskit-Hook:** XAI-Attributionen und AR-Overlays heben relevante Polygon-Zellen und Stränge im Raum hervor; Qiskit greift on-demand auf kompakte Subgraphen zu.
*(Hinweis: `PyReact` ist als Frontend-/Client-Schicht vorgesehen und noch nicht direkt in `app.py` eingebettet.)*

---

## 2. DOM-Polygon-Gitter, Gaußsche Zahlen $\mathbb{Z}[i]$, $\Gamma$ & Zeta-Matrizen

Jede der **6 QR-Zellen** (`QR-01` bis `QR-06`, Nominell $21 \times 21$) dient als Polygon-Anker im DOM-Gitter. Aus besetzten Gittermodulen $(r, c)$ mit Zentrum $(10, 10)$ 
folgt die komplexe Gaußsche Koordinate $w_{r,c} = (c - 10) + i(10 - r) \in \mathbb{Z}[i]$ und daraus eine $3 \times 3$-Matrix $Z^{(k)} \in \mathbb{C}^{3 \times 3}$ mit
Gamma-Gewichtung $\Gamma(\cdot)$ *(heuristischer Raum-/Spektralkernel, kein klassischer $\zeta$-Beweis)*:

$$Z^{(k)}_{p,q} = \sum_{m=1}^{N_k} \frac{\Gamma\bigl(s_{p,q} + \tfrac{m}{10}\bigr)}{\left\vert{}w_m^{(k)}\right\vert{}^{\sigma_{p,q} + i t_{p,q}}} \, e^{i\,\arg(w_m^{(k)})}$$

| QR-ID | Polygon-Zelle & Funktion | Gauß-Anker $z \in \mathbb{Z}[i]$ | $\Gamma$-Faktor | Zeta-Matrix $Z^{(k)}$ |
| --- | --- | --- | --- | --- |
| **QR-01** | `POLY-01` · MetaKernel Root & Seed | $3 + 2i$ | $\Gamma(1.5) \approx 0.8862$ | $\begin{pmatrix} 1.42+0.18i & 0.61-0.24i & 0.33+0.09i \\ 0.58+0.21i & 1.19+0.04i & 0.44-0.15i \\ 0.29-0.11i & 0.41+0.17i & 0.87+0.06i \end{pmatrix}$ |
| **QR-02** | `POLY-02` · DOM-Graph & Stränge | $-4 + 3i$ | $\Gamma(2.0) = 1.0000$ | $\begin{pmatrix} 1.15-0.32i & 0.74+0.19i & 0.28+0.41i \\ 0.69-0.14i & 1.38+0.27i & 0.52-0.08i \\ 0.31+0.22i & 0.48-0.19i & 0.94+0.12i \end{pmatrix}$ |
| **QR-03** | `POLY-03` · Etherape Traffic-Röhren | $5 - 2i$ | $\Gamma(1.25) \approx 0.9064$ | $\begin{pmatrix} 1.64+0.45i & 0.53-0.31i & 0.37+0.12i \\ 0.49+0.18i & 1.27-0.22i & 0.62+0.29i \\ 0.24-0.16i & 0.55+0.11i & 1.03-0.07i \end{pmatrix}$ |
| **QR-04** | `POLY-04` · Zmap Scan-Exposition | $-2 - 5i$ | $\Gamma(0.75) \approx 1.2254$ | $\begin{pmatrix} 1.81-0.54i & 0.67+0.38i & 0.42-0.27i \\ 0.63-0.29i & 1.49+0.41i & 0.57-0.19i \\ 0.38+0.15i & 0.51-0.23i & 1.12+0.18i \end{pmatrix}$ |
| **QR-05** | `POLY-05` · XAI / AR Attribution | $1 + 6i$ | $\Gamma(1.75) \approx 0.9191$ | $\begin{pmatrix} 1.29+0.39i & 0.78-0.12i & 0.46+0.25i \\ 0.71+0.09i & 1.33+0.16i & 0.49-0.21i \\ 0.35-0.18i & 0.45+0.24i & 0.98+0.03i \end{pmatrix}$ |
| **QR-06** | `POLY-06` · Qiskit Subgraph-Hook | $-6 - 1i$ | $\Gamma(2.5) \approx 1.3293$ | $\begin{pmatrix} 1.52-0.41i & 0.66+0.33i & 0.39-0.14i \\ 0.61+0.26i & 1.44-0.18i & 0.54+0.31i \\ 0.27-0.22i & 0.47+0.15i & 1.07-0.11i \end{pmatrix}$ |

---

## 3. Die 6 Anker-Matrizen ($21 \times 21$)

*Hinweis: Die folgenden Blöcke sind heuristische/dekorative Anker-Masken für das Polygon-Gitter und ersetzen keine ISO/IEC-18004-konformen QR-Finder-Patterns.*

### QR-01 (`3+2i`)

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

### QR-02 (`-4+3i`)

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

### QR-03 (`5-2i`)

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

### QR-04 (`-2-5i`)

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

### QR-05 (`1+6i`)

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
██░░░░░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░██░░██░░██░░░░████
██░░██░░██░░██░░██░░░░
██░░░░░░██░░██░░░░████
██████████████░░████░░

```

### QR-06 (`-6-1i`)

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

## 4. Start & API-Endpunkte (Flask)

```bash
python app.py

```

* `GET /health` — Service-Status prüfen.
* `GET /api/reports` — `CodeAnalysisReport`-Einträge abrufen.
* Query-Parameter: `?severity=` (optional), `?status=` (optional).


* `PATCH /api/reports/<id>/status` — Status eines Reports aktualisieren (`{"status": "Open" | "Triaged" | "Resolved" | "Ignored"}`).
* `GET /api/scene/3d` — 3D-Records (DOM `mod 2/3`, optionaler Emulator- & RISC-V-State aus `SpatialEmulationBridge`) inkl. `GamaQR`, `index_hash`, `base64XCRC64.md5%UTC.seed` und
* Qiskit-Hook-Status abrufen.
* Query-Parameter: `?ipv8=` (optional, nicht-leerer Peer-Filter), `?utc=` (optional, ISO-8601-Zeitstempel), `?limit=` (optional, `1..2000`, Default `250`),
*  `?offset=` (optional, `>= 0`, Default `0`).



```
