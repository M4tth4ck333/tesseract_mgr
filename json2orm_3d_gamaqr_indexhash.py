from __future__ import annotations

import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from json2orm_3d_gamaqr_indexhash import Json2Orm3DGamaQRIndexHash


def _normalize_utc(utc_dt: datetime.datetime | None) -> datetime.datetime:
    if utc_dt is None:
        return datetime.datetime.now(datetime.timezone.utc)
    if utc_dt.tzinfo is None:
        return utc_dt.replace(tzinfo=datetime.timezone.utc)
    return utc_dt.astimezone(datetime.timezone.utc)


class SpatialEmulationBridge:
    """Verbindet Json2Orm3DGamaQRIndexHash mit EmulatorBase-Snapshots und RISC-V-Zuständen."""

    def __init__(
        self,
        converter: Json2Orm3DGamaQRIndexHash,
        ipv8_addr: str | None = None,
    ) -> None:
        self.converter = converter
        self.ipv8_addr = ipv8_addr

    def record_from_emulator(
        self,
        emulator: Any,
        index: int = 0,
        cell_id: str = "emu_state",
        utc_dt: datetime.datetime | None = None,
    ) -> dict[str, Any]:
        raw_snap = emulator.snapshot() if hasattr(emulator, "snapshot") else {}
        snap = raw_snap if isinstance(raw_snap, dict) else {}

        raw_ticks = snap.get("tick_count", getattr(emulator, "tick_count", 0))
        ticks = max(0.0, float(raw_ticks if raw_ticks is not None else 0))
        weight = min(1.0, (ticks % 100.0) / 100.0)

        item = {
            "id": snap.get("name", getattr(emulator, "name", f"emu_{index}")),
            "cell_id": cell_id,
            "orm_model": "EmulationDomRecord",
            "weight": weight,
            "snapshot": snap,
        }
        rec = self.converter.convert_item(
            item=item,
            index=index,
            ipv8_addr=self.ipv8_addr,
            utc_dt=_normalize_utc(utc_dt),
        )
        return self.converter.to_orm_payload(rec)

    def record_from_rv_vm(
        self,
        vm_name: str,
        pc: int,
        ticks: int,
        halted: bool,
        index: int = 0,
        utc_dt: datetime.datetime | None = None,
    ) -> dict[str, Any]:
        safe_ticks = max(0, int(ticks))
        weight = 1.0 if halted else min(1.0, (safe_ticks % 64) / 64.0)
        item = {
            "id": vm_name,
            "cell_id": "isa2risc_rv",
            "orm_model": "CodeAnalysisReport",
            "weight": weight,
            "pc": int(pc),
            "ticks": safe_ticks,
            "halted": bool(halted),
        }
        rec = self.converter.convert_item(
            item=item,
            index=index,
            ipv8_addr=self.ipv8_addr,
            utc_dt=_normalize_utc(utc_dt),
        )
        return self.converter.to_orm_payload(rec)
