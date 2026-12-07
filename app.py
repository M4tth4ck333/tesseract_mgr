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
                    "severity": r.severity,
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
