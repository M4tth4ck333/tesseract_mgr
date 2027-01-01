from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class DomMod3Hit:
    step: int
    depth: int
    node_id: str
    tag: str
    mod3_residue: int
    payload: dict[str, Any] = field(default_factory=dict)


def traverse_dom_mod2_3(
    node: dict[str, Any],
    step: int = 0,
    depth: int = 0,
    max_depth: int = 32,
    visited: set[str] | None = None,
    hits: list[DomMod3Hit] | None = None,
) -> list[DomMod3Hit]:
    """Rekursive Traversierung eines DOM-/Graph-Knotens mit Trigger bei (step % 3 == 2)."""
    if not isinstance(node, dict):
        return hits if hits is not None else []

    if visited is None:
        visited = set()
    if hits is None:
        hits = []

    node_id = str(node.get("id") or f"dom_{depth}_{step}")
    tag = str(node.get("tag") or "node")

    if depth > max_depth or node_id in visited:
        return hits

    visited.add(node_id)
    residue = step % 3

    if residue == 2:
        raw_attrs = node.get("attrs")
        attrs = dict(raw_attrs) if isinstance(raw_attrs, dict) else {}
        hits.append(
            DomMod3Hit(
                step=step,
                depth=depth,
                node_id=node_id,
                tag=tag,
                mod3_residue=residue,
                payload={
                    "attrs": attrs,
                    "qr_anchor_index": (step // 3) % 6,
                },
            )
        )

    children = node.get("children") or []
    next_step = step + 1
    for child in children:
        traverse_dom_mod2_3(
            node=child,
            step=next_step,
            depth=depth + 1,
            max_depth=max_depth,
            visited=visited,
            hits=hits,
        )
        next_step += 1

    return hits


def hits_to_converter_items(hits: list[DomMod3Hit]) -> list[dict[str, Any]]:
    """Mappt DomMod3Hit-Listen auf das Eingabeformat für Json2Orm3DGamaQRIndexHash."""
    items: list[dict[str, Any]] = []
    for hit in hits:
        qr_idx = int(hit.payload.get("qr_anchor_index", 0))
        weight = min(1.0, max(0.05, (hit.depth + 1) / 10.0))
        items.append(
            {
                "id": hit.node_id,
                "cell_id": f"QR-{qr_idx + 1:02d}:{hit.tag}",
                "orm_model": "NodeGraphNode",
                "weight": weight,
                "step": hit.step,
                "depth": hit.depth,
                "qr_anchor_index": qr_idx,
                "attrs": hit.payload.get("attrs", {}),
            }
        )
    return items
