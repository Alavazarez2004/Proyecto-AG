"""
datos_chiapas.py
══════════════════════════════════════════════════════════════
Base de conocimiento geográfica y climática de Chiapas.

Clientes disponibles (índices):
  0 → Tuxtla Gutiérrez
  1 → San Cristóbal de Las Casas
  2 → Comitán de Domínguez
  3 → Villaflores
  4 → Tapachula

Origen fijo: Presa Angostura (índice -1, siempre primer nodo)

Tipos de tramo (r_path):
  0 = Vía libre
  1 = Autopista de cuota
  2 = Brecha / terracería
══════════════════════════════════════════════════════════════
"""

from dataclasses import dataclass
from typing import Dict, Tuple, List

# ── Nodo ──────────────────────────────────────────────────
@dataclass
class Nodo:
    id          : int
    nombre      : str
    lat         : float
    lon         : float
    demanda_kg  : float = 0.0
    temperatura : float = 28.0   # °C promedio de la zona
    region      : str   = "Valles"

# ── Clientes (el origen NO está en esta lista) ─────────────
CLIENTES: List[Nodo] = [
    Nodo(0, "Tuxtla Gutiérrez",        16.753, -93.113, demanda_kg=80, temperatura=32, region="Valles"),
    Nodo(1, "San Cristóbal de Las Casas", 16.737, -92.637, demanda_kg=60, temperatura=18, region="Montaña"),
    Nodo(2, "Comitán de Domínguez",    16.255, -92.134, demanda_kg=50, temperatura=24, region="Valles"),
    Nodo(3, "Villaflores",             16.228, -93.267, demanda_kg=45, temperatura=30, region="Valles"),
    Nodo(4, "Tapachula",               14.899, -92.263, demanda_kg=70, temperatura=35, region="Costa"),
]

ORIGEN = Nodo(-1, "Presa Angostura", 16.416, -93.034, temperatura=26, region="Valles")

# ── Distancias en km [nodo_a][nodo_b][tipo_tramo] ─────────
# tipo 0=libre  1=cuota  2=brecha
DIST_KM: Dict[Tuple[int,int,int], float] = {
    # Angostura(-1) → clientes
    (-1,0,0):148, (-1,0,1):138, (-1,0,2):175,
    (-1,1,0):210, (-1,1,1):200, (-1,1,2):250,
    (-1,2,0):300, (-1,2,1):285, (-1,2,2):345,
    (-1,3,0):120, (-1,3,1):112, (-1,3,2):148,
    (-1,4,0):430, (-1,4,1):410, (-1,4,2):495,
    # Entre clientes (simétrico)
    (0,1,0): 85,  (0,1,1): 78,  (0,1,2):102,
    (0,2,0):175,  (0,2,1):162,  (0,2,2):205,
    (0,3,0): 95,  (0,3,1): 88,  (0,3,2):118,
    (0,4,0):310,  (0,4,1):290,  (0,4,2):358,
    (1,2,0): 95,  (1,2,1): 88,  (1,2,2):114,
    (1,3,0):160,  (1,3,1):150,  (1,3,2):188,
    (1,4,0):260,  (1,4,1):245,  (1,4,2):303,
    (2,3,0):200,  (2,3,1):188,  (2,3,2):233,
    (2,4,0):210,  (2,4,1):198,  (2,4,2):248,
    (3,4,0):270,  (3,4,1):255,  (3,4,2):313,
}

# Velocidades promedio por tipo de tramo (km/h)
VELOCIDAD: Dict[int, float] = {0: 75.0, 1: 95.0, 2: 40.0}

# Consumo de combustible por tipo de tramo (L/100km)
CONSUMO_L100: Dict[int, float] = {0: 9.5, 1: 8.0, 2: 14.0}

# Precio del combustible (MXN/litro)
PRECIO_COMBUSTIBLE = 23.5

# ── Temperatura ambiente por región y hora del día ─────────
# temp_region[region][hora] → °C aproximados
TEMP_REGION: Dict[str, List[float]] = {
    "Costa"   : [29,28,27,26,26,27,29,31,33,35,36,37,37,36,35,34,33,32,31,30,30,30,29,29],
    "Valles"  : [22,21,20,19,19,20,22,25,28,31,32,32,32,31,30,29,28,27,26,25,24,23,23,22],
    "Montaña" : [14,13,12,11,11,12,13,15,17,18,19,19,18,18,17,16,16,15,15,14,14,14,14,14],
}

def distancia(a: int, b: int, tipo: int) -> float:
    """Retorna km entre nodo a y b con tipo de tramo dado. Simétrico."""
    key = (a, b, tipo)
    if key in DIST_KM:
        return DIST_KM[key]
    key2 = (b, a, tipo)
    if key2 in DIST_KM:
        return DIST_KM[key2]
    # Fallback: distancia euclidiana escalada
    return 200.0

def tiempo_horas(a: int, b: int, tipo: int) -> float:
    km = distancia(a, b, tipo)
    return km / VELOCIDAD[tipo]

def temp_tramo(nodo_destino: Nodo, hora_llegada: float) -> float:
    """Temperatura promedio en la zona del nodo destino a la hora dada."""
    h = int(hora_llegada) % 24
    return TEMP_REGION[nodo_destino.region][h]