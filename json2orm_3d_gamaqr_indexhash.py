import base64
import datetime
import hashlib
import json
import math
from dataclasses import dataclass, field
from typing import Any


def _crc64_ecma(data: bytes) -> str:
    poly = 0x42F0E1EBA9EA3693
    crc = 0xFFFFFFFFFFFFFFFF
    for byte in data:
        crc ^= byte << 56
        for _ in range(8):
            if crc & (1 << 63):
                crc = ((crc << 1) ^ poly) & 0xFFFFFFFFFFFFFFFF
            else:
                crc = (crc << 1) & 0xFFFFFFFFFFFFFFFF
    crc ^= 0xFFFFFFFFFFFFFFFF
    return f"{crc:016x}"


def build_utc_seed(payload: Any, utc_dt: datetime.datetime | None = None) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    b64_part = base64.urlsafe_b64encode(canonical).decode("ascii").rstrip("=")
    crc_part = _crc64_ecma(canonical)
    md5_part = hashlib.md5(canonical).hexdigest()
    now_utc = utc_dt or datetime.datetime.now(datetime.timezone.utc)
    utc_str = now_utc.astimezone(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{b64_part}X{crc_part}.{md5_part}%{utc_str}.seed"


@dataclass
class Spatial3DRecord:
    node_id: str
    cell_id: str
    coords_3d: tuple[float, float, float]
    weight: float
    gamma_value: float
    gamaqr_code: str
    index_hash: str
    seed: str
    ipv8_addr: str | None = None
    orm_model: str = "CodeAnalysisReport"
    meta: dict[str, Any] = field(default_factory=dict)


class Json2Orm3DGamaQRIndexHash:
    """
    Konvertiert JSON/Telemetrie-Daten in ORM-kompatible 3D-Records inkl.
    Gamma-quantisiertem QR/Code-Deskriptor (gamaqr), IndexHash und UTC-Seed.
    """

    def __init__(self, gamma: float = 0.65, grid_size: int = 5) -> None:
        self.gamma = max(0.05, gamma)
        self.grid_size = max(3, grid_size)

    def gamma_quantize(self, value: float, levels: int = 16) -> tuple[float, int]:
        clamped = max(0.0, min(1.0, float(value)))
        curved = clamped ** self.gamma
        q_idx = min(levels - 1, int(round(curved * (levels - 1))))
        return curved, q_idx

    def _build_gamaqr(self, node_id: str, cell_id: str, q_idx: int, coords: tuple[float, float, float]) -> str:
        """Kompakter, deterministischer GamaQR-Signaturstring (auch für QR-/AR-Overlay nutzbar)."""
        raw = f"{cell_id}:{node_id}:g{self.gamma:.2f}:q{q_idx:02x}:{coords[0]:.2f},{coords[1]:.2f},{coords[2]:.2f}"
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12].upper()
        return f"GQR-{self.grid_size}x{self.grid_size}-Q{q_idx:02d}-{digest}"

    def _default_coords(self, key: str, index: int) -> tuple[float, float, float]:
        angle = index * 2.399963229728653  # Goldener Winkel für gleichmäßige 3D-Verteilung
        radius = 1.2 + 0.35 * math.sqrt(index + 1)
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        y = ((index % self.grid_size) - (self.grid_size - 1) / 2.0) * 0.75
        return (round(x, 4), round(y, 4), round(z, 4))

    def convert_item(
        self,
        item: dict[str, Any],
        index: int = 0,
        ipv8_addr: str | None = None,
        utc_dt: datetime.datetime | None = None,
    ) -> Spatial3DRecord:
        node_id = str(item.get("id") or item.get("node_id") or f"node_{index}")
        cell_id = str(item.get("cell_id") or item.get("issue_type") or "default_cell")
        orm_model = str(item.get("orm_model") or "CodeAnalysisReport")

        raw_coords = item.get("coords_3d")
        if isinstance(raw_coords, (list, tuple)) and len(raw_coords) == 3:
            coords_3d = (float(raw_coords[0]), float(raw_coords[1]), float(raw_coords[2]))
        else:
            coords_3d = self._default_coords(node_id, index)

        weight = float(item.get("weight", 0.5))
        gamma_val, q_idx = self.gamma_quantize(weight)
        gamaqr_code = self._build_gamaqr(node_id, cell_id, q_idx, coords_3d)

        index_payload = {
            "idx": index,
            "node_id": node_id,
            "cell_id": cell_id,
            "coords_3d": coords_3d,
            "gamaqr": gamaqr_code,
            "ipv8": ipv8_addr,
        }
        index_hash = hashlib.blake2b(
            json.dumps(index_payload, sort_keys=True).encode("utf-8"),
            digest_size=12,
        ).hexdigest()

        seed = build_utc_seed(
            {
                "node_id": node_id,
                "cell_id": cell_id,
                "index_hash": index_hash,
                "gamaqr": gamaqr_code,
                "weight": round(weight, 6),
                "gamma_value": round(gamma_val, 6),
            },
            utc_dt=utc_dt,
        )

        return Spatial3DRecord(
            node_id=node_id,
            cell_id=cell_id,
            coords_3d=coords_3d,
            weight=weight,
            gamma_value=gamma_val,
            gamaqr_code=gamaqr_code,
            index_hash=index_hash,
            seed=seed,
            ipv8_addr=ipv8_addr,
            orm_model=orm_model,
            meta={k: v for k, v in item.items() if k not in {"id", "node_id", "cell_id", "coords_3d", "weight", "orm_model"}},
        )

    def to_orm_payload(self, record: Spatial3DRecord) -> dict[str, Any]:
        """Liefert ein direkt persistier- bzw. serialisierbares ORM-/JSON-Dictionary."""
        return {
            "node_id": record.node_id,
            "cell_id": record.cell_id,
            "orm_model": record.orm_model,
            "coords_3d": list(record.coords_3d),
            "weight": record.weight,
            "gamma_value": record.gamma_value,
            "gamaqr_code": record.gamaqr_code,
            "index_hash": record.index_hash,
            "seed": record.seed,
            "ipv8_addr": record.ipv8_addr,
            "meta": record.meta,
        }
