"""
cruza.py
══════════════════════════════════════════════════════════════
Procedimiento: UN PUNTO DE CRUZA (adaptado para cromosoma mixto)
(diapositiva 10 de tu profesor)

El cromosoma tiene 3 genes de naturaleza distinta:
  · s_order → PERMUTACIÓN  (no se puede hacer corte simple sin romper validez)
  · r_path  → lista entera  (corte simple funciona)
  · w_load  → lista float   (corte simple funciona)

Estrategia por gen:
─────────────────────────────────────────────────────────────
① s_order  → OX (Order Crossover)
   - Elegir un segmento aleatorio [a, b] del padre A
   - Copiar ese segmento al hijo en la misma posición
   - Rellenar los restantes con el orden del padre B
   → Garantiza que el hijo sea una permutación válida

② r_path   → Un punto de cruza simple (como la diapositiva)
   - Generar punto l ~ U(0, len-2)
   - Hijo1 = padreA[:l] + padreB[l:]
   - Hijo2 = padreB[:l] + padreA[l:]

③ w_load   → Un punto de cruza simple (mismo punto l que r_path)
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import random
from typing import List, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from individuo import Individuo

from individuo import Individuo


# ── OX para s_order ────────────────────────────────────────
def _ox_crossover(padre_a: List[int], padre_b: List[int]
                  ) -> Tuple[List[int], List[int]]:
    """
    Order Crossover (OX).
    Produce dos hijos que son permutaciones válidas.
    """
    n = len(padre_a)
    a, b = sorted(random.sample(range(n), 2))

    def _construir(p1: List[int], p2: List[int]) -> List[int]:
        hijo = [None] * n
        # Copiar segmento de p1
        hijo[a:b+1] = p1[a:b+1]
        segmento = set(p1[a:b+1])
        # Rellenar con orden de p2
        pos = (b + 1) % n
        for gen in p2[b+1:] + p2[:b+1]:
            if gen not in segmento:
                hijo[pos] = gen
                pos = (pos + 1) % n
        return hijo

    hijo1 = _construir(padre_a, padre_b)
    hijo2 = _construir(padre_b, padre_a)
    return hijo1, hijo2


# ── Cruza simple para listas homogéneas ────────────────────
def _cruza_simple(lista_a: list, lista_b: list, punto: int
                  ) -> Tuple[list, list]:
    """Un punto de cruza. Retorna dos hijos."""
    h1 = lista_a[:punto] + lista_b[punto:]
    h2 = lista_b[:punto] + lista_a[punto:]
    return h1, h2


# ── Función principal ──────────────────────────────────────
def cruzar(padre_a: "Individuo", padre_b: "Individuo"
           ) -> Tuple["Individuo", "Individuo"]:
    """
    Cruza dos individuos y retorna dos hijos.

    Args:
        padre_a, padre_b : individuos progenitores

    Returns:
        Tupla con los dos individuos hijo.
    """
    n = padre_a.n_clientes()
    tramos = n - 1

    # ① Cruza de secuencia (OX)
    s1, s2 = _ox_crossover(padre_a.s_order, padre_b.s_order)

    # ② Punto de cruza para r_path y w_load  l ∈ [0, tramos-2]
    if tramos > 1:
        l = random.randint(0, tramos - 2)
    else:
        l = 0

    r1, r2 = _cruza_simple(padre_a.r_path, padre_b.r_path, l)
    w1, w2 = _cruza_simple(padre_a.w_load, padre_b.w_load, l)

    hijo_a = Individuo(s_order=s1, r_path=r1, w_load=w1)
    hijo_b = Individuo(s_order=s2, r_path=r2, w_load=w2)

    return hijo_a, hijo_b