from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from flask import Blueprint, current_app, jsonify, request

from .converter import Json2Orm3DGamaQRIndexHash, build_utc_seed
from .dom_mod3 import dom_mod2_3_to_3d_records
from .emulation_bridge import SpatialEmulationBridge

scene_bp = Blueprint("scene", __name__, url_prefix="/api")


def _parse_utc_param(raw_utc: str | None) -> datetime.datetime:
    if not raw_utc:
        return datetime.datetime.now(datetime.timezone.utc)
    normalized = raw_utc.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    parsed = datetime.datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=datetime.timezone.utc)
    return parsed.astimezone(datetime.timezone.utc)


def _get_converter() -> Json2Orm3DGamaQRIndexHash:
    converter = current_app.config.get("SCENE_CONVERTER") or current_app.config.get("CONVERTER_3D")
    if isinstance(converter, Json2Orm3DGamaQRIndexHash):
        return converter
    converter = Json2Orm3DGamaQRIndexHash()
    current_app.config["SCENE_CONVERTER"] = converter
    return converter


def _default_scene_json_path() -> Path:
    configured = current_app.config.get("SCENE_DEFAULT_PATH")
    if configured:
        return Path(configured)
    return Path(__file__).resolve().parents[2] / "api" / "scene" / "3d.json"


def _load_default_scene_config() -> dict[str, Any]:
    path = _default_scene_json_path()
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _default_dom_root(scene_config: dict[str, Any]) -> dict[str, Any]:
    db_manager = current_app.config.get("DB_MANAGER")
    if db_manager is not None and hasattr(db_manager, "get_dom_tree"):
        tree = db_manager.get_dom_tree()
        if isinstance(tree, dict):
            return tree

    config_dom = scene_config.get("dom_root")
    if isinstance(config_dom, dict):
        return config_dom

    return {
        "id": "root",
        "tag": "document",
        "children": [
            {"id": "n1", "tag": "section", "children": []},
            {"id": "n2", "tag": "mesh", "children": []},
            {"id": "n3", "tag": "kernel", "children": []},
        ],
    }


@scene_bp.get("/scene/3d")
def get_scene_3d():
    ipv8_filter = request.args.get("ipv8", type=str)
    if ipv8_filter is not None:
        ipv8_filter = ipv8_filter.strip()
        if not ipv8_filter:
            return jsonify({"error": "Query-Parameter 'ipv8' darf nicht leer sein."}), 400

    try:
        utc_dt = _parse_utc_param(request.args.get("utc", type=str))
    except ValueError:
        return jsonify({"error": "Ungültiger 'utc'-Parameter (ISO-8601 erwartet)."}), 400

    limit = request.args.get("limit", default=250, type=int)
    offset = request.args.get("offset", default=0, type=int)
    if limit is None or offset is None or limit < 1 or limit > 2000 or offset < 0:
        return jsonify({"error": "Ungültige Pagination ('limit' 1..2000, 'offset' >= 0)."}), 400

    scene_config = _load_default_scene_config()
    converter = _get_converter()
    bridge = SpatialEmulationBridge(converter=converter, ipv8_addr=ipv8_filter)

    dom_records = dom_mod2_3_to_3d_records(
        dom_root=_default_dom_root(scene_config),
        converter=converter,
        ipv8_addr=ipv8_filter,
        utc_dt=utc_dt,
    )

    records: list[dict[str, Any]] = list(dom_records)

    emulator = current_app.config.get("ACTIVE_EMULATOR")
    if emulator is not None:
        records.append(
            bridge.record_from_emulator(
                emulator=emulator,
                index=len(records),
                utc_dt=utc_dt,
            )
        )

    rv_state = current_app.config.get("ACTIVE_RV_STATE")
    if isinstance(rv_state, dict):
        records.append(
            bridge.record_from_rv_vm(
                vm_name=str(rv_state.get("vm_name", "rv32_core")),
                pc=int(rv_state.get("pc", 0)),
                ticks=int(rv_state.get("ticks", 0)),
                halted=bool(rv_state.get("halted", False)),
                index=len(records),
                utc_dt=utc_dt,
            )
        )

    if ipv8_filter:
        records = [
            r for r in records
            if r.get("ipv8_addr") == ipv8_filter or ipv8_filter in str(r)
        ]

    total = len(records)
    page = records[offset : offset + limit]

    seed_payload = build_utc_seed(
        records=page,
        ipv8_addr=ipv8_filter,
        utc_dt=utc_dt,
    )

    qiskit_hook = current_app.config.get(
        "QISKIT_HOOK_STATUS",
        scene_config.get("qiskit_hook", {"enabled": False, "subgraph_nodes": 0}),
    )

    return jsonify(
        {
            "utc": utc_dt.isoformat(),
            "ipv8_filter": ipv8_filter,
            "pagination": {"total": total, "offset": offset, "limit": limit},
            "scene_defaults_loaded": bool(scene_config),
            "seed": seed_payload,
            "qiskit_hook": qiskit_hook,
            "records": page,
        }
    )
