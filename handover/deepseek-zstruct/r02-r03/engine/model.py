"""ZSTRUCT R0.2 — Data model untuk 2D frame analysis."""
from dataclasses import dataclass, field
from typing import List, Literal

SupportType = Literal['fixed', 'pin', 'roller']
ElementType = Literal['beam', 'col']


@dataclass
class Node:
    id: int
    x: float
    y: float


@dataclass
class Element:
    id: int
    n1: int
    n2: int
    type: ElementType
    E: float
    A: float
    I: float
    w: float = 0.0
    # atribut internal (diisi solver)
    _L: float = 0.0
    _dof: list = field(default_factory=list)
    _T: object = None
    _k_loc: object = None
    _fef_local: object = None
    _f_local: object = None
    _u_local: object = None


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
    _nodal_loads: dict = field(default_factory=dict)  # {node_id: (Fx, Fy, Mz)}

    def node_by_id(self, nid: int) -> Node:
        for n in self.nodes:
            if n.id == nid:
                return n
        raise KeyError(f"Node {nid} tidak ditemukan")

    def add_nodal_load(self, node_id: int, Fx=0.0, Fy=0.0, Mz=0.0):
        """Tambahkan beban titik di node (kN, kN, kN·m)."""
        prev = self._nodal_loads.get(node_id, (0.0, 0.0, 0.0))
        self._nodal_loads[node_id] = (
            prev[0] + Fx, prev[1] + Fy, prev[2] + Mz
        )

    def validate(self):
        if not self.nodes:
            raise ValueError("Model tidak punya node")
        ids = {n.id for n in self.nodes}
        if len(ids) != len(self.nodes):
            raise ValueError("Ada node dengan id duplikat")
        for el in self.elements:
            if el.n1 not in ids or el.n2 not in ids:
                raise ValueError(f"Element {el.id} merujuk node yang tidak ada")
            if el.n1 == el.n2:
                raise ValueError(f"Element {el.id} punya node awal = node akhir")
            n1 = self.node_by_id(el.n1)
            n2 = self.node_by_id(el.n2)
            if abs(n1.x - n2.x) < 1e-9 and abs(n1.y - n2.y) < 1e-9:
                raise ValueError(f"Element {el.id} panjang nol")
        for sup in self.supports:
            if sup.node not in ids:
                raise ValueError(f"Support merujuk node {sup.node} yang tidak ada")
        if len(self.supports) == 0:
            raise ValueError("Model tidak punya tumpuan (tidak stabil)")
