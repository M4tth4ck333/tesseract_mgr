from __future__ import annotations

import datetime
from typing import Any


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
        snap = emulator.snapshot()
        ticks = float(snap.get("tick_count", getattr(emulator, "tick_count", 0)))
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
            utc_dt=utc_dt,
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
        weight = 1.0 if halted else min(1.0, (ticks % 64) / 64.0)
        item = {
            "id": vm_name,
            "cell_id": "isa2risc_rv",
            "orm_model": "CodeAnalysisReport",
            "weight": weight,
            "pc": pc,
            "ticks": ticks,
            "halted": halted,
        }
        rec = self.converter.convert_item(
            item=item,
            index=index,
            ipv8_addr=self.ipv8_addr,
            utc_dt=utc_dt,
        )
        return self.converter.to_orm_payload(rec)
