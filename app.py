from __future__ import annotations

from typing import Any

from flask import Flask, jsonify, request

from .converter import Json2Orm3DGamaQRIndexHash
from .db_mgr import DBManager, report_to_node_data
from .scene_blueprint import scene_bp

ALLOWED_REPORT_STATUSES = {"Open", "Triaged", "Resolved", "Ignored"}


def create_app(db_path: str | None = None) -> Flask:
    app = Flask(__name__)

    db_manager = DBManager(db_path) if db_path else DBManager()
    converter = Json2Orm3DGamaQRIndexHash(gamma=0.65, grid_size=5)

    app.config["DB_MANAGER"] = db_manager
    app.config["CONVERTER_3D"] = converter
    app.config["SCENE_CONVERTER"] = converter

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "tesseract-flask-metakernel"})

    @app.get("/api/reports")
    def list_reports():
        severity = (request.args.get("severity") or "").strip().lower()
        status = (request.args.get("status") or "").strip().lower()

        reports = db_manager.get_all_code_analysis_reports()
        items: list[dict[str, Any]] = [
            report if isinstance(report, dict) else report_to_node_data(report)
            for report in reports
        ]

        if severity:
            items = [i for i in items if (i.get("severity") or "").lower() == severity]
        if status:
            items = [i for i in items if (i.get("status") or "").lower() == status]

        return jsonify({"count": len(items), "reports": items})

    @app.patch("/api/reports/<int:report_id>/status")
    def update_report_status(report_id: int):
        payload = request.get_json(silent=True) or {}
        raw_status = payload.get("status")
        if not isinstance(raw_status, str) or not raw_status.strip():
            return jsonify({"error": "Missing or invalid 'status' in JSON body"}), 400

        new_status = raw_status.strip()
        if new_status not in ALLOWED_REPORT_STATUSES:
            return jsonify({"error": "Unsupported report status"}), 400

        ok = db_manager.update_report_status(report_id, new_status)
        if not ok:
            return jsonify({"error": f"Report {report_id} not found or update failed"}), 404

        return jsonify({"id": report_id, "status": new_status})

    # /api/scene/3d wird über scene_bp bereitgestellt (DOM mod 2/3, Emulator/RISC-V & Seed)
    app.register_blueprint(scene_bp)

    return app


if __name__ == "__main__":
    flask_app = create_app()
    try:
        flask_app.run(host="0.0.0.0", port=5000, debug=True)
    finally:
        db_mgr = flask_app.config.get("DB_MANAGER")
        if db_mgr is not None and hasattr(db_mgr, "close"):
            db_mgr.close()
