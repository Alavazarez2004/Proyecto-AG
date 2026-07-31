"""
individuo.py
══════════════════════════════════════════════════════════════
Define el CROMOSOMA para el VRP-Perecedero de Tilapia.

Estructura del cromosoma (3 genes concatenados):
─────────────────────────────────────────────────────────────
  s_order : list[int]   → permutación de clientes  [C2,C0,C3,C1]
  r_path  : list[int]   → tipo de tramo entre cada par  0=libre 1=cuota 2=brecha
  w_load  : list[float] → kg de hielo extra por tramo  [0.0 … 5.0]

  len(s_order) = N_clientes
  len(r_path)  = N_clientes - 1   (tramos entre paradas)
  len(w_load)  = N_clientes - 1

Métricas calculadas al evaluar fitness:
  fitness         → valor escalar a MINIMIZAR (agregado ponderado)
  frescura_final  → % de calidad al llegar al último cliente
  distancia_total → km recorridos
  e_thermal       → energía térmica acumulada (°C·h)
  costo_operativo → litros·precio combustible
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import copy
import random
from dataclasses import dataclass, field
from typing import List

# ── Límites del gen w_load ─────────────────────────────────
HIELO_MIN = 0.0   # kg extra mínimo por tramo
HIELO_MAX = 5.0   # kg extra máximo por tramo
N_TIPOS_TRAMO = 3 # 0=libre  1=cuota  2=brecha


@dataclass
class Individuo:
    """Un cromosoma = una ruta candidata de distribución."""

    # ── Genes ──────────────────────────────────────────────
    s_order : List[int]   = field(default_factory=list)   # permutación
    r_path  : List[int]   = field(default_factory=list)   # tipo de tramo
    w_load  : List[float] = field(default_factory=list)   # hielo extra

    # ── Métricas (calculadas por modelado.py) ──────────────
    fitness         : float = float("inf")
    frescura_final  : float = 0.0
    distancia_total : float = 0.0
    e_thermal       : float = 0.0
    costo_operativo : float = 0.0

    # ── Constructor aleatorio ──────────────────────────────
    @classmethod
    def aleatorio(cls, n_clientes: int) -> "Individuo":
        """Genera un individuo completamente aleatorio válido."""
        s = list(range(n_clientes))
        random.shuffle(s)
        tramos = n_clientes - 1
        r = [random.randint(0, N_TIPOS_TRAMO - 1) for _ in range(tramos)]
        w = [round(random.uniform(HIELO_MIN, HIELO_MAX), 2) for _ in range(tramos)]
        return cls(s_order=s, r_path=r, w_load=w)

    # ── Utilidades ─────────────────────────────────────────
    def clonar(self) -> "Individuo":
        return copy.deepcopy(self)

    def n_clientes(self) -> int:
        return len(self.s_order)

    def valido(self) -> bool:
        n = self.n_clientes()
        if n < 2:
            return False
        if sorted(self.s_order) != list(range(n)):
            return False
        if len(self.r_path) != n - 1 or len(self.w_load) != n - 1:
            return False
        if any(r not in range(N_TIPOS_TRAMO) for r in self.r_path):
            return False
        if any(w < HIELO_MIN or w > HIELO_MAX for w in self.w_load):
            return False
        return True

    # Clave de identidad para detectar duplicados en la poda
    def clave(self) -> tuple:
        return (tuple(self.s_order), tuple(self.r_path),
                tuple(round(w, 1) for w in self.w_load))

    def __repr__(self) -> str:
        return (f"Individuo(orden={self.s_order}, "
                f"fitness={self.fitness:.4f}, "
                f"frescura={self.frescura_final:.1f}%)")