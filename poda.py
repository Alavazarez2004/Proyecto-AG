"""
poda.py
══════════════════════════════════════════════════════════════
Procedimiento: UN SOLO EJEMPLAR, LOS MEJORES
(diapositiva 12 de tu profesor)

Algoritmo:
  1. Combinar la población actual + lista de descendientes
  2. Calcular la aptitud de cada individuo  (ya evaluados)
  3. Mantener un solo ejemplar en caso de individuos repetidos
     → se usa la clave() del Individuo para detectar duplicados
  4. Eliminar sobrantes tomando en cuenta el tamaño máximo
     → se conservan los de MENOR fitness (mejores)
  5. Siempre se conserva el mejor individuo (elitismo implícito
     al ordenar por fitness antes de truncar)
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations
from typing import List, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from individuo import Individuo


def podar(
    poblacion: List["Individuo"],
    descendientes: List["Individuo"],
    tam_max: int
) -> Tuple[List["Individuo"], "Individuo", "Individuo", float]:
    """
    Realiza la poda y retorna la nueva generación.

    Args:
        poblacion     : individuos de la generación actual (ya evaluados)
        descendientes : nuevos individuos (ya evaluados)
        tam_max       : tamaño máximo permitido de la población

    Returns:
        nueva_poblacion : lista podada de tamaño ≤ tam_max
        mejor           : individuo con menor fitness
        peor            : individuo con mayor fitness
        promedio        : promedio de fitness de la nueva población
    """
    # Paso 1: combinar
    combinados = poblacion + descendientes

    # Paso 2: ordenar por fitness (menor = mejor)
    combinados.sort(key=lambda ind: ind.fitness)

    # Paso 3: eliminar duplicados (mantener primer ejemplar = el mejor fitness)
    vistos = set()
    sin_duplicados: List["Individuo"] = []
    for ind in combinados:
        k = ind.clave()
        if k not in vistos:
            vistos.add(k)
            sin_duplicados.append(ind)

    # Paso 4: truncar al tamaño máximo  (los mejores quedan primero)
    nueva_poblacion = sin_duplicados[:tam_max]

    # Paso 5: estadísticas
    mejor    = nueva_poblacion[0]
    peor     = nueva_poblacion[-1]
    promedio = sum(i.fitness for i in nueva_poblacion) / len(nueva_poblacion)

    return nueva_poblacion, mejor, peor, promedio