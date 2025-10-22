# -*- coding: utf-8 -*-
"""
Ejercicio 4: Optimización de rutas de entrega con búsqueda en árbol (branch & bound).
- Dado un depósito y N puntos de entrega, encuentra la ruta mínima
  que parte del depósito, visita todos los puntos y vuelve al depósito.
- Genera un árbol de búsqueda de permutaciones y poda usando "branch & bound".

Ejecuta:
    python ej4_rutas_entrega.py
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Tuple
import math


Point = Tuple[float, float]


@dataclass
class Instance:
    depot: str
    coords: Dict[str, Point]  # nombre -> (x, y)

    def dist(self, a: str, b: str) -> float:
        ax, ay = self.coords[a]
        bx, by = self.coords[b]
        return math.hypot(ax - bx, ay - by)

    def deliveries(self) -> List[str]:
        return [k for k in self.coords.keys() if k != self.depot]


@dataclass
class SearchState:
    path: List[str]     # secuencia visitada (comienza en depot)
    cost: float         # costo acumulado
    remaining: List[str]  # aún por visitar


def lower_bound(inst: Instance, state: SearchState) -> float:
    """
    Cota inferior simple para branch & bound:
    - costo actual +
    - mínima distancia desde el último nodo a alguno sin visitar +
    - suma de los mínimos emparejamientos (una heurística muy barata) +
    - volver al depósito desde el más cercano.
    Es muy simple pero suficiente para podar mucho en instancias pequeñas.
    """
    if not state.remaining:
        # Solo queda volver al depósito
        return state.cost + inst.dist(state.path[-1], inst.depot)

    # min desde el actual a algún restante
    current = state.path[-1]
    min_to_next = min(inst.dist(current, r) for r in state.remaining)

    # min entrar y salir de cada restante (doble mínima arista aproximada)
    # (heurística barata; en problemas grandes conviene MST/1-Tree)
    connect_cost = 0.0
    for r in state.remaining:
        # coste estimado para "entrar o salir" de r con su vecino más cercano
        neighs = [inst.dist(r, other) for other in inst.coords if other != r]
        connect_cost += min(neighs)

    # volver al depósito (estimación usando el restante más cercano al depósito)
    min_back = min(inst.dist(r, inst.depot) for r in state.remaining)

    return state.cost + min_to_next + 0.5 * connect_cost + min_back


def branch_and_bound(inst: Instance) -> Tuple[float, List[str]]:
    best_cost = float("inf")
    best_path: List[str] = []

    start = SearchState(path=[inst.depot], cost=0.0, remaining=inst.deliveries())

    # DFS con poda
    stack = [start]
    while stack:
        state = stack.pop()

        # Poda por cota inferior
        if lower_bound(inst, state) >= best_cost:
            continue

        if not state.remaining:
            # ruta completa: volver al depósito
            final_cost = state.cost + inst.dist(state.path[-1], inst.depot)
            if final_cost < best_cost:
                best_cost = final_cost
                best_path = state.path + [inst.depot]
            continue

        # Expandir hijos (ordenados por cercanía para acelerar convergencia)
        current = state.path[-1]
        candidates = sorted(state.remaining, key=lambda r: inst.dist(current, r))
        for nxt in candidates[::-1]:  # push en orden inverso para explorar el más prometedor antes
            new_remaining = [x for x in state.remaining if x != nxt]
            step_cost = inst.dist(current, nxt)
            child = SearchState(
                path=state.path + [nxt],
                cost=state.cost + step_cost,
                remaining=new_remaining,
            )
            stack.append(child)

    return best_cost, best_path


def demo_instance() -> Instance:
    # Coordenadas de ejemplo (puedes cambiarlas por tus direcciones geocodificadas)
    coords = {
        "DEPOT": (0.0, 0.0),
        "A": (2.0, 1.0),
        "B": (3.0, 4.0),
        "C": (6.0, 1.5),
        "D": (1.0, 5.0),
    }
    return Instance(depot="DEPOT", coords=coords)


def pretty_print(cost: float, path: List[str], inst: Instance):
    print("=== Mejor ruta (branch & bound) ===")
    print(" -> ".join(path))
    print(f"Costo total (con regreso al depósito): {cost:.3f}")
    # Detalle por tramos
    tramo = 0.0
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        d = inst.dist(a, b)
        tramo += d
        print(f"  {a} -> {b}: {d:.3f}")
    assert abs(tramo - cost) < 1e-6


if __name__ == "__main__":
    inst = demo_instance()
    best_cost, best_path = branch_and_bound(inst)
    pretty_print(best_cost, best_path, inst)
