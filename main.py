"""
main.py
══════════════════════════════════════════════════════════════
Punto de entrada del sistema TILAPIA-GENETIC-ROUTE.

Uso:
    python main.py

Estructura del proyecto:
    main.py              ← Este archivo (inicia la app)
    interfaz.py          ← Todo lo visual (CustomTkinter + Matplotlib)
    algoritmo_genetico.py ← Motor del AG (ciclo completo)
    individuo.py         ← Definición del cromosoma
    modelado.py          ← Función de aptitud / fitness
    formar_parejas.py    ← Selección de progenitores
    cruza.py             ← Operador de cruzamiento
    mutacion.py          ← Operador de mutación
    poda.py              ← Selección de supervivientes
    datos_chiapas.py     ← Base de conocimiento geográfico-climática
══════════════════════════════════════════════════════════════
"""

import sys
import os

# Asegurar que el directorio del proyecto esté en el path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from interfaz import App


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()