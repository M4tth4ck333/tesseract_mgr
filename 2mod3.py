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
    """
    Rekursive Traversierung eines DOM-/Graph-Knotens mit Trigger bei (step % 3 == 2).
    Erwartet Knoten im Format: {"id": str, "tag": str, "attrs": dict, "children": list[dict]}.
    """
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

    # Trigger exakt bei 2 modulo 3
    if residue == 2:
        hits.append(
            DomMod3Hit(
                step=step,
                depth=depth,
                node_id=node_id,
                tag=tag,
                mod3_residue=residue,
                payload={
                    "attrs": node.get("attrs", {}),
                    "qr_anchor_index": (step // 3) % 6,  # Zuordnung auf 1 der 6 QR-Zellen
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
