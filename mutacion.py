"""
mutacion.py
══════════════════════════════════════════════════════════════
Procedimiento: MUTACIÓN POR GEN
(diapositiva 11 de tu profesor, adaptada para cromosoma mixto)

Algoritmo para cada individuo descendiente:
  1. Generar p ~ U(0,1)
     Si p ≤ P_mut_individuo → el individuo MUTA (si no, se deja igual)

  2. Si muta, para cada "posición de gen":
       Generar p ~ U(0,1)
       Si p ≤ P_mut_gen → mutar esa posición

Mutación por tipo de gen:
─────────────────────────────────────────────────────────────
① s_order (permutación):
   → SWAP: intercambiar dos posiciones aleatorias
   → Garantiza que siga siendo permutación válida

② r_path (entero 0-2):
   → Asignar un nuevo valor aleatorio ∈ {0, 1, 2} distinto al actual

③ w_load (float 0.0-5.0):
   → Perturbación gaussiana: w += N(0, 0.5), recortado a [0, 5]
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import random
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from individuo import Individuo

from individuo import HIELO_MIN, HIELO_MAX, N_TIPOS_TRAMO


def mutar(ind: "Individuo", p_mut_individuo: float, p_mut_gen: float) -> None:
    """
    Aplica mutación in-place al individuo.

    Args:
        ind              : individuo a mutar (modificado in-place)
        p_mut_individuo  : probabilidad de que el individuo mute
        p_mut_gen        : probabilidad de que cada gen individual mute
    """
    # Paso 1: ¿muta este individuo?
    if random.uniform(0, 1) > p_mut_individuo:
        return  # no muta

    n = ind.n_clientes()
    tramos = n - 1

    # ── Paso 2a: mutar s_order (SWAP) ─────────────────────
    for i in range(n):
        if random.uniform(0, 1) <= p_mut_gen:
            j = random.randint(0, n - 1)
            ind.s_order[i], ind.s_order[j] = ind.s_order[j], ind.s_order[i]

    # ── Paso 2b: mutar r_path (cambio de tipo de tramo) ───
    for i in range(tramos):
        if random.uniform(0, 1) <= p_mut_gen:
            opciones = [t for t in range(N_TIPOS_TRAMO) if t != ind.r_path[i]]
            ind.r_path[i] = random.choice(opciones)

    # ── Paso 2c: mutar w_load (perturbación gaussiana) ────
    for i in range(tramos):
        if random.uniform(0, 1) <= p_mut_gen:
            delta = random.gauss(0, 0.5)
            ind.w_load[i] = round(
                max(HIELO_MIN, min(HIELO_MAX, ind.w_load[i] + delta)), 2
            )


def mutar_poblacion(
    descendientes: List["Individuo"],
    p_mut_individuo: float,
    p_mut_gen: float
) -> None:
    """Muta in-place toda la lista de descendientes."""
    for ind in descendientes:
        mutar(ind, p_mut_individuo, p_mut_gen)