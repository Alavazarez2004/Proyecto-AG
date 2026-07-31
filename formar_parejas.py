"""
formar_parejas.py
══════════════════════════════════════════════════════════════
Procedimiento: ALEATORIO CON INDIVIDUO DE MEJOR APTITUD
(exactamente como lo indica tu profesor en la diapositiva 9)

Algoritmo:
  1. Ordenar la población por fitness de MENOR a MAYOR
     (menor fitness = mejor individuo, porque minimizamos)
  2. Para cada individuo i (en orden de mejor a peor):
       - Generar p ~ U(0,1)
       - Si p ≤ P_cruza  → este individuo SE CRUZA
           · Generar j ~ U(0, i)   (un índice aleatorio entre 0 e i)
           · Almacenar la pareja (i, j)
  3. Retornar la lista de parejas [(i,j), ...]
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import random
from typing import List, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from individuo import Individuo


def formar_parejas(
    poblacion: List["Individuo"],
    p_cruza: float
) -> List[Tuple[int, int]]:
    """
    Forma las parejas para reproducción.

    Args:
        poblacion : lista de individuos YA EVALUADOS y ordenados de mejor a peor fitness
        p_cruza   : probabilidad de que un individuo participe en la cruza (P_cruza)

    Returns:
        Lista de tuplas (i, j) donde i > j, representando los índices
        en 'poblacion' de cada pareja.
    """
    # Paso 1: ordenar de mejor (menor fitness) a peor
    poblacion_ord = sorted(range(len(poblacion)),
                           key=lambda idx: poblacion[idx].fitness)

    parejas: List[Tuple[int, int]] = []

    # Paso 2: recorrer cada individuo en orden
    for pos, i in enumerate(poblacion_ord):
        p = random.uniform(0, 1)
        if p <= p_cruza:
            # j es un índice aleatorio entre 0 y pos (posición actual)
            # garantiza que j tenga mejor o igual aptitud que i
            j_pos = random.randint(0, pos)
            j = poblacion_ord[j_pos]
            if i != j:  # evitar auto-cruce
                parejas.append((i, j))

    return parejas