"""
algoritmo_genetico.py
══════════════════════════════════════════════════════════════
Motor del Algoritmo Genético completo.

Ciclo (según diagrama de tu profesor - diapositiva 2):
  Inicialización + Parametrización
        ↓
  Evaluación del Fitness
        ↓
  ┌→ Reproducción (parejas → cruza → mutación)
  │       ↓
  │  Evaluación del Fitness (descendientes)
  │       ↓
  │     Poda
  │       ↓
  └── ¿Continuar? (generaciones)
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import random
from dataclasses import dataclass, field
from typing import List, Callable, Optional

from individuo   import Individuo
from modelado    import evaluar, evaluar_poblacion
from formar_parejas import formar_parejas
from cruza       import cruzar
from mutacion    import mutar_poblacion
from poda        import podar


@dataclass
class Parametros:
    """Parámetros del algoritmo genético."""
    tam_poblacion   : int   = 30
    n_generaciones  : int   = 100
    p_cruza         : float = 0.8
    p_mut_individuo : float = 0.3
    p_mut_gen       : float = 0.1
    n_clientes      : int   = 5
    semilla         : Optional[int] = None


@dataclass
class Estadisticas:
    """Registro histórico de cada generación."""
    mejor_fitness  : List[float] = field(default_factory=list)
    peor_fitness   : List[float] = field(default_factory=list)
    prom_fitness   : List[float] = field(default_factory=list)
    mejor_frescura : List[float] = field(default_factory=list)
    mejor_distancia: List[float] = field(default_factory=list)


class AlgoritmoGenetico:
    """Clase principal del AG."""

    def __init__(self, params: Parametros,
                 callback_generacion: Optional[Callable] = None):
        self.params = params
        self.callback = callback_generacion   # para actualizar la UI
        self.stats    = Estadisticas()
        self.poblacion: List[Individuo] = []
        self.mejor_global: Optional[Individuo] = None
        self.generacion_actual = 0
        self._ejecutando = False

    # ── Inicialización ─────────────────────────────────────
    def inicializar(self) -> None:
        if self.params.semilla is not None:
            random.seed(self.params.semilla)

        self.stats    = Estadisticas()
        self.generacion_actual = 0
        self.mejor_global = None

        self.poblacion = [
            Individuo.aleatorio(self.params.n_clientes)
            for _ in range(self.params.tam_poblacion)
        ]
        evaluar_poblacion(self.poblacion)
        self._actualizar_mejor()

    # ── Ciclo principal ────────────────────────────────────
    def ejecutar(self) -> None:
        self._ejecutando = True
        self.inicializar()

        for gen in range(self.params.n_generaciones):
            if not self._ejecutando:
                break

            self.generacion_actual = gen + 1

            # 1. Formar parejas
            parejas = formar_parejas(self.poblacion, self.params.p_cruza)

            # 2. Cruza → descendientes
            descendientes: List[Individuo] = []
            for i, j in parejas:
                h1, h2 = cruzar(self.poblacion[i], self.poblacion[j])
                descendientes.extend([h1, h2])

            # 3. Mutación de descendientes
            mutar_poblacion(descendientes,
                            self.params.p_mut_individuo,
                            self.params.p_mut_gen)

            # 4. Evaluar descendientes
            evaluar_poblacion(descendientes)

            # 5. Poda
            self.poblacion, mejor, peor, prom = podar(
                self.poblacion, descendientes, self.params.tam_poblacion
            )

            # 6. Actualizar estadísticas
            self.stats.mejor_fitness.append(mejor.fitness)
            self.stats.peor_fitness.append(peor.fitness)
            self.stats.prom_fitness.append(prom)
            self.stats.mejor_frescura.append(mejor.frescura_final)
            self.stats.mejor_distancia.append(mejor.distancia_total)

            self._actualizar_mejor()

            # 7. Notificar UI si hay callback
            if self.callback:
                self.callback(gen + 1, mejor, self.stats)

        self._ejecutando = False

    def detener(self) -> None:
        self._ejecutando = False

    def _actualizar_mejor(self) -> None:
        candidato = min(self.poblacion, key=lambda i: i.fitness)
        if self.mejor_global is None or candidato.fitness < self.mejor_global.fitness:
            self.mejor_global = candidato.clonar()

    def mejor(self) -> Optional[Individuo]:
        return self.mejor_global