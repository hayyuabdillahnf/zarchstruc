"""ZSTRUCT R0.2 — Data model untuk 2D frame analysis."""
from dataclasses import dataclass, field
from typing import List, Optional, Literal

SupportType = Literal['fixed', 'pin', 'roller']
ElementType = Literal['beam', 'col']


@dataclass
class Node:
    id: int
    x: float          # m
    y: float          # m


@dataclass
class Element:
    id: int
    n1: int
    n2: int
    type: ElementType
    E: float          # kPa
    A: float          # m²
    I: float          # m⁴
    w: float = 0.0    # UDL lokal y, kN/m (negatif = ke bawah)


@dataclass
class Support:
    node: int
    type: SupportType


@dataclass
class FrameModel:
    nodes: List[Node] = field(default_factory=list)
    elements: List[Element] = field(default_factory=list)
    supports: List[Support] = field(default_factory=list)
    meta: dict = field(default_factory=dict)

    def node_by_id(self, nid: int) -> Node:
        for n in self.nodes:
            if n.id == nid:
                return n
        raise KeyError(f"Node {nid} tidak ditemukan")

    def validate(self):
        """Cek konsistensi model sebelum solve."""
        ids = {n.id for n in self.nodes}
        for el in self.elements:
            if el.n1 not in ids or el.n2 not in ids:
                raise ValueError(f"Element {el.id} merujuk node yang tidak ada")
            if el.n1 == el.n2:
                raise ValueError(f"Element {el.id} punya node awal = node akhir")
        for sup in self.supports:
            if sup.node not in ids:
                raise ValueError(f"Support merujuk node {sup.node} yang tidak ada")
        if len(self.supports) == 0:
            raise ValueError("Model tidak punya tumpuan (tidak stabil)")
