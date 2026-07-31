"""
modelado.py
══════════════════════════════════════════════════════════════
Función de aptitud (fitness) para el VRP-Perecedero.

Calcula para cada individuo:
  ① E_thermal  → energía térmica acumulada  (°C·h)  — MINIMIZAR
  ② D_total    → distancia total (km)                — MINIMIZAR
  ③ Q_index    → frescura final (%)                  — MAXIMIZAR  → se convierte en (100 - Q)
  ④ C_fuel     → costo combustible (MXN)             — MINIMIZAR

Función de aptitud escalar (agregado ponderado):
  fitness = w1·E_norm + w2·D_norm + w3·(100-Q_norm) + w4·C_norm

El modelo de degradación usa una función exponencial:
  Q(t) = 100 · exp(−k · E_thermal)
  donde k = 0.003  (constante de decaimiento calibrada para tilapia)
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations
from typing import List, TYPE_CHECKING
import math

if TYPE_CHECKING:
    from individuo import Individuo

from datos_chiapas import (
    CLIENTES, ORIGEN, distancia, tiempo_horas,
    temp_tramo, CONSUMO_L100, PRECIO_COMBUSTIBLE
)

# ── Parámetros del modelo ──────────────────────────────────
K_DECAY       = 0.003   # constante de decaimiento de frescura
HORA_SALIDA   = 6.0     # hora de salida desde el origen (6 AM)

# ── Pesos de la función fitness ────────────────────────────
W_THERMAL = 0.35
W_DISTANCIA = 0.25
W_FRESCURA  = 0.30
W_COSTO     = 0.10

# ── Valores de referencia para normalización ───────────────
REF_THERMAL  = 150.0    # °C·h máximo esperado
REF_DISTANCIA = 1200.0  # km máximo esperado
REF_COSTO    = 800.0    # MXN máximo esperado


def evaluar(ind: "Individuo") -> None:
    """
    Calcula y asigna in-place todas las métricas del individuo.
    Modifica: fitness, frescura_final, distancia_total, e_thermal, costo_operativo
    """
    n = ind.n_clientes()
    ruta_ids = ind.s_order        # secuencia de índices de clientes
    tipos    = ind.r_path         # tipo de tramo por segmento
    hielos   = ind.w_load         # hielo extra por tramo (no afecta modelo base, reservado)

    hora_actual   = HORA_SALIDA
    e_thermal     = 0.0
    distancia_tot = 0.0
    costo_comb    = 0.0

    nodo_prev_id = -1  # origen = Angostura

    for i, cliente_idx in enumerate(ruta_ids):
        tipo   = tipos[i] if i < len(tipos) else 0   # tramo i: nodo_prev → cliente_idx
        nodo_dest = CLIENTES[cliente_idx]             # cliente_idx = POSICIÓN en la lista activa

        # IMPORTANTE: distancia()/tiempo_horas() usan el ID ORIGINAL del cliente
        # (el que está codificado en DIST_KM), no la posición dentro de CLIENTES.
        # Si el usuario deselecciona clientes en la GUI, CLIENTES es un subconjunto
        # y la posición ya NO coincide con el ID original — por eso se usa nodo_dest.id.
        km    = distancia(nodo_prev_id, nodo_dest.id, tipo)
        horas = tiempo_horas(nodo_prev_id, nodo_dest.id, tipo)
        temp  = temp_tramo(nodo_dest, hora_actual + horas / 2)

        # Contribución térmica del tramo (°C·h)
        # El hielo extra reduce la temperatura efectiva
        enfriamiento = hielos[i] * 0.4 if i < len(hielos) else 0.0
        temp_efectiva = max(0.0, temp - enfriamiento)
        e_tramo = temp_efectiva * horas

        e_thermal     += e_tramo
        distancia_tot += km
        costo_comb    += (km / 100.0) * CONSUMO_L100[tipo] * PRECIO_COMBUSTIBLE

        hora_actual += horas
        nodo_prev_id = nodo_dest.id   # ID real, no la posición

    # Frescura final usando modelo exponencial
    frescura = 100.0 * math.exp(-K_DECAY * e_thermal)

    # ── Normalización y fitness ────────────────────────────
    e_n = min(e_thermal   / REF_THERMAL,   1.0)
    d_n = min(distancia_tot / REF_DISTANCIA, 1.0)
    q_n = (100.0 - frescura) / 100.0          # pérdida de frescura
    c_n = min(costo_comb / REF_COSTO,      1.0)

    fitness = (W_THERMAL   * e_n  +
               W_DISTANCIA * d_n  +
               W_FRESCURA  * q_n  +
               W_COSTO     * c_n)

    # ── Asignar resultados al individuo ────────────────────
    ind.fitness         = fitness
    ind.frescura_final  = frescura
    ind.distancia_total = distancia_tot
    ind.e_thermal       = e_thermal
    ind.costo_operativo = costo_comb


def evaluar_poblacion(poblacion: List["Individuo"]) -> None:
    """Evalúa toda la población in-place."""
    for ind in poblacion:
        evaluar(ind)