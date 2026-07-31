"""
interfaz.py
══════════════════════════════════════════════════════════════
Interfaz gráfica del sistema TILAPIA-GENETIC-ROUTE.
Construida con CustomTkinter + Matplotlib.
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import threading
import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from typing import Optional

from algoritmo_genetico import AlgoritmoGenetico, Parametros, Estadisticas
from individuo import Individuo
from datos_chiapas import CLIENTES, ORIGEN

# ── Tema ───────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

AZUL_AGUA  = "#00B4D8"
AZUL_PROF  = "#0077B6"
VERDE_VIVO = "#52B788"
NARANJA    = "#F4A261"
ROJO_ALGA  = "#E63946"
BG_CARD    = "#1A2332"
BG_MAIN    = "#0D1B2A"
TEXTO      = "#E0F4FF"
GRIS_SUB   = "#8EAFC2"


class App(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("🐟  TILAPIA-GENETIC-ROUTE  |  Optimización de Rutas")
        self.geometry("1350x820")
        self.configure(fg_color=BG_MAIN)
        self.resizable(True, True)

        self.ag: Optional[AlgoritmoGenetico] = None
        self._hilo: Optional[threading.Thread] = None

        self._construir_ui()

    # ══════════════════════════════════════════════════════
    #  CONSTRUCCIÓN UI
    # ══════════════════════════════════════════════════════
    def _construir_ui(self):
        # ── Header ────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=64)
        header.pack(fill="x", padx=0, pady=0)
        ctk.CTkLabel(header, text="🐟  TILAPIA-GENETIC-ROUTE",
                     font=ctk.CTkFont("Courier New", 22, "bold"),
                     text_color=AZUL_AGUA).pack(side="left", padx=24, pady=14)
        ctk.CTkLabel(header, text="Optimización VRP · Algoritmos Genéticos · Chiapas MX",
                     font=ctk.CTkFont("Courier New", 11),
                     text_color=GRIS_SUB).pack(side="left", padx=0, pady=14)
        ctk.CTkLabel(header, text="223253 · Alavazarez Hernández Miguel Ángel",
                     font=ctk.CTkFont("Courier New", 10),
                     text_color=GRIS_SUB).pack(side="right", padx=24, pady=14)

        # ── Cuerpo principal ───────────────────────────────
        cuerpo = ctk.CTkFrame(self, fg_color=BG_MAIN)
        cuerpo.pack(fill="both", expand=True, padx=12, pady=8)
        cuerpo.columnconfigure(0, weight=0, minsize=270)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        # ── Panel izquierdo (controles) ────────────────────
        self._panel_controles(cuerpo)

        # ── Panel derecho (gráficas + resultados) ──────────
        self._panel_graficas(cuerpo)

    # ── Panel de controles ─────────────────────────────────
    def _panel_controles(self, parent):
        panel = ctk.CTkScrollableFrame(parent, fg_color=BG_CARD,
                                       corner_radius=12, width=260)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0,10), pady=0)

        def titulo(text):
            ctk.CTkLabel(panel, text=text,
                         font=ctk.CTkFont("Courier New", 11, "bold"),
                         text_color=AZUL_AGUA).pack(anchor="w", padx=14, pady=(14,2))

        def separador():
            ctk.CTkFrame(panel, fg_color=AZUL_PROF, height=1).pack(
                fill="x", padx=14, pady=4)

        def slider_campo(etiqueta, desde, hasta, default, paso=1, es_float=False):
            ctk.CTkLabel(panel, text=etiqueta,
                         font=ctk.CTkFont("Courier New", 10),
                         text_color=TEXTO).pack(anchor="w", padx=16, pady=(6,0))
            var = ctk.DoubleVar(value=default)
            val_label = ctk.CTkLabel(panel, text=str(default),
                                     font=ctk.CTkFont("Courier New", 10, "bold"),
                                     text_color=NARANJA)
            val_label.pack(anchor="e", padx=16)

            def _upd(v):
                val = round(float(v), 2) if es_float else int(float(v))
                val_label.configure(text=str(val))

            sl = ctk.CTkSlider(panel, from_=desde, to=hasta, variable=var,
                               number_of_steps=int((hasta-desde)/paso),
                               button_color=AZUL_AGUA,
                               progress_color=AZUL_PROF,
                               command=_upd)
            sl.pack(fill="x", padx=16, pady=(0,4))
            return var

        # ── Parámetros del AG ──────────────────────────────
        titulo("⚙  PARÁMETROS DEL AG")
        separador()
        self.v_poblacion  = slider_campo("Tamaño de población",  10, 100, 30, 5)
        self.v_generaciones = slider_campo("Generaciones",       20, 500, 100, 10)
        self.v_pcruza     = slider_campo("P. Cruza",             0.1, 1.0, 0.8, 0.05, True)
        self.v_pmut_ind   = slider_campo("P. Mutación individuo",0.05,1.0, 0.3, 0.05, True)
        self.v_pmut_gen   = slider_campo("P. Mutación gen",      0.01,0.5, 0.1, 0.01, True)

        # ── Clientes activos ───────────────────────────────
        separador()
        titulo("📍  CLIENTES ACTIVOS")
        self.checks_clientes = []
        for nodo in CLIENTES:
            var = ctk.BooleanVar(value=True)
            cb = ctk.CTkCheckBox(panel, text=nodo.nombre,
                                 variable=var,
                                 font=ctk.CTkFont("Courier New", 10),
                                 text_color=TEXTO,
                                 checkmark_color=VERDE_VIVO,
                                 border_color=AZUL_AGUA,
                                 fg_color=AZUL_PROF)
            cb.pack(anchor="w", padx=16, pady=2)
            self.checks_clientes.append((var, nodo))

        # ── Botones ────────────────────────────────────────
        separador()
        self.btn_run = ctk.CTkButton(
            panel, text="▶  EJECUTAR",
            font=ctk.CTkFont("Courier New", 13, "bold"),
            fg_color=VERDE_VIVO, hover_color="#40916C",
            text_color="#0D1B2A", height=42,
            command=self._ejecutar)
        self.btn_run.pack(fill="x", padx=14, pady=(10,4))

        self.btn_stop = ctk.CTkButton(
            panel, text="■  DETENER",
            font=ctk.CTkFont("Courier New", 13, "bold"),
            fg_color=ROJO_ALGA, hover_color="#9D0208",
            text_color=TEXTO, height=36, state="disabled",
            command=self._detener)
        self.btn_stop.pack(fill="x", padx=14, pady=4)

        # ── Estado ────────────────────────────────────────
        separador()
        self.lbl_estado = ctk.CTkLabel(
            panel, text="Listo para ejecutar",
            font=ctk.CTkFont("Courier New", 10),
            text_color=GRIS_SUB, wraplength=230)
        self.lbl_estado.pack(padx=14, pady=6)

        self.barra = ctk.CTkProgressBar(panel, mode="determinate",
                                        progress_color=AZUL_AGUA,
                                        fg_color="#1E3A4A")
        self.barra.set(0)
        self.barra.pack(fill="x", padx=14, pady=(0,8))

    # ── Panel de gráficas ──────────────────────────────────
    def _panel_graficas(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=BG_MAIN)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.rowconfigure(0, weight=0, minsize=120)
        panel.rowconfigure(1, weight=1)
        panel.columnconfigure(0, weight=1)
        panel.columnconfigure(1, weight=1)

        # ── Tarjetas de métricas ──────────────────────────
        cards_frame = ctk.CTkFrame(panel, fg_color=BG_MAIN)
        cards_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0,8))
        for i in range(4):
            cards_frame.columnconfigure(i, weight=1)

        metricas = [
            ("🏆 Mejor Fitness",     "---", "lbl_fit"),
            ("🌡 Frescura Final",    "---", "lbl_fres"),
            ("📍 Distancia",         "---", "lbl_dist"),
            ("⚡ Generación",        "---", "lbl_gen"),
        ]
        for col, (tit, val, attr) in enumerate(metricas):
            card = ctk.CTkFrame(cards_frame, fg_color=BG_CARD, corner_radius=10)
            card.grid(row=0, column=col, sticky="ew", padx=4)
            ctk.CTkLabel(card, text=tit,
                         font=ctk.CTkFont("Courier New", 10),
                         text_color=GRIS_SUB).pack(pady=(8,0))
            lbl = ctk.CTkLabel(card, text=val,
                               font=ctk.CTkFont("Courier New", 16, "bold"),
                               text_color=AZUL_AGUA)
            lbl.pack(pady=(0,8))
            setattr(self, attr, lbl)

        # ── Gráficas Matplotlib ────────────────────────────
        self.fig = Figure(figsize=(10, 6), facecolor=BG_MAIN)
        self.fig.subplots_adjust(hspace=0.45, wspace=0.35)

        ax_kw = dict(facecolor=BG_CARD)
        self.ax_conv   = self.fig.add_subplot(2, 2, 1, **ax_kw)
        self.ax_fresh  = self.fig.add_subplot(2, 2, 2, **ax_kw)
        self.ax_ruta   = self.fig.add_subplot(2, 2, 3, **ax_kw)
        self.ax_comp   = self.fig.add_subplot(2, 2, 4, **ax_kw)

        self._estilo_axes()

        self.canvas = FigureCanvasTkAgg(self.fig, master=panel)
        self.canvas.get_tk_widget().grid(row=1, column=0, columnspan=2,
                                         sticky="nsew", padx=4, pady=4)

        # ── Detalle de la mejor ruta ────────────────────────
        self.txt_ruta = ctk.CTkTextbox(
            panel, font=ctk.CTkFont("Courier New", 10),
            fg_color=BG_CARD, text_color=TEXTO,
            height=1)
        # La ocultamos en el área de texto —la info va en ax_ruta

    def _estilo_axes(self):
        titulos = ["Convergencia del AG", "Proyección de Frescura",
                   "Mejor Ruta", "Ruta AG vs Ruta Manual"]
        ejes = [self.ax_conv, self.ax_fresh, self.ax_ruta, self.ax_comp]
        for ax, tit in zip(ejes, titulos):
            ax.set_title(tit, color=AZUL_AGUA, fontsize=9, fontweight="bold",
                         fontfamily="monospace")
            ax.tick_params(colors=GRIS_SUB, labelsize=7)
            for spine in ax.spines.values():
                spine.set_edgecolor(AZUL_PROF)
            ax.xaxis.label.set_color(GRIS_SUB)
            ax.yaxis.label.set_color(GRIS_SUB)
            ax.grid(True, color="#1E3A4A", linewidth=0.5)

    # ══════════════════════════════════════════════════════
    #  LÓGICA DE EJECUCIÓN
    # ══════════════════════════════════════════════════════
    def _ejecutar(self):
        clientes_activos = [nodo for var, nodo in self.checks_clientes if var.get()]
        if len(clientes_activos) < 2:
            self.lbl_estado.configure(text="⚠ Selecciona al menos 2 clientes",
                                       text_color=ROJO_ALGA)
            return

        from datos_chiapas import CLIENTES as TODOS
        import datos_chiapas as dc
        dc.CLIENTES = clientes_activos   # inyectar selección activa

        params = Parametros(
            tam_poblacion   = int(self.v_poblacion.get()),
            n_generaciones  = int(self.v_generaciones.get()),
            p_cruza         = round(self.v_pcruza.get(), 2),
            p_mut_individuo = round(self.v_pmut_ind.get(), 2),
            p_mut_gen       = round(self.v_pmut_gen.get(), 2),
            n_clientes      = len(clientes_activos),
        )

        self.ag = AlgoritmoGenetico(params, callback_generacion=self._cb_generacion)
        self._n_gen_total = params.n_generaciones

        self.btn_run.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.lbl_estado.configure(text="⚙ Ejecutando AG...", text_color=AZUL_AGUA)
        self.barra.set(0)
        self._limpiar_graficas()

        self._hilo = threading.Thread(target=self._hilo_ag, daemon=True)
        self._hilo.start()

    def _hilo_ag(self):
        self.ag.ejecutar()
        self.after(100, self._finalizar)

    def _detener(self):
        if self.ag:
            self.ag.detener()

    def _finalizar(self):
        self.btn_run.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.lbl_estado.configure(text="✅ AG finalizado", text_color=VERDE_VIVO)
        if self.ag and self.ag.mejor():
            self._dibujar_completo(self.ag.mejor(), self.ag.stats)

    # ── Callback cada generación (desde hilo AG) ──────────
    def _cb_generacion(self, gen: int, mejor: Individuo, stats: Estadisticas):
        self.after(0, self._actualizar_ui, gen, mejor, stats)

    def _actualizar_ui(self, gen: int, mejor: Individuo, stats: Estadisticas):
        progreso = gen / self._n_gen_total
        self.barra.set(progreso)
        self.lbl_estado.configure(
            text=f"⚙ Generación {gen} / {self._n_gen_total}")
        self.lbl_fit.configure(text=f"{mejor.fitness:.4f}")
        self.lbl_fres.configure(text=f"{mejor.frescura_final:.1f}%")
        self.lbl_dist.configure(text=f"{mejor.distancia_total:.0f} km")
        self.lbl_gen.configure(text=str(gen))

        # Actualizar gráficas en tiempo real
        if gen % 5 == 0:
            self._dibujar_convergencia(stats)
            self._dibujar_frescura(stats)
            self.canvas.draw_idle()

    # ══════════════════════════════════════════════════════
    #  GRÁFICAS
    # ══════════════════════════════════════════════════════
    def _limpiar_graficas(self):
        for ax in [self.ax_conv, self.ax_fresh, self.ax_ruta, self.ax_comp]:
            ax.cla()
        self._estilo_axes()
        self.canvas.draw_idle()

    def _dibujar_convergencia(self, stats: Estadisticas):
        ax = self.ax_conv
        ax.cla()
        ax.set_facecolor(BG_CARD)
        gens = list(range(1, len(stats.mejor_fitness) + 1))
        ax.plot(gens, stats.mejor_fitness,  color=VERDE_VIVO,  lw=1.5, label="Mejor")
        ax.plot(gens, stats.prom_fitness,   color=AZUL_AGUA,   lw=1,   label="Promedio", alpha=0.7)
        ax.plot(gens, stats.peor_fitness,   color=ROJO_ALGA,   lw=0.8, label="Peor", alpha=0.5)
        ax.set_title("Convergencia del AG", color=AZUL_AGUA, fontsize=9,
                     fontweight="bold", fontfamily="monospace")
        ax.set_xlabel("Generación", fontsize=7)
        ax.set_ylabel("Fitness", fontsize=7)
        ax.legend(fontsize=6, framealpha=0.2, labelcolor=TEXTO)
        ax.tick_params(colors=GRIS_SUB, labelsize=6)
        ax.grid(True, color="#1E3A4A", lw=0.5)
        for s in ax.spines.values(): s.set_edgecolor(AZUL_PROF)

    def _dibujar_frescura(self, stats: Estadisticas):
        ax = self.ax_fresh
        ax.cla()
        ax.set_facecolor(BG_CARD)
        gens = list(range(1, len(stats.mejor_frescura) + 1))
        ax.plot(gens, stats.mejor_frescura, color=NARANJA, lw=1.5)
        ax.axhline(90, color=VERDE_VIVO, lw=0.8, ls="--", label="Meta 90%")
        ax.fill_between(gens, stats.mejor_frescura, alpha=0.15, color=NARANJA)
        ax.set_title("Frescura Final (mejor individuo)", color=AZUL_AGUA,
                     fontsize=9, fontweight="bold", fontfamily="monospace")
        ax.set_xlabel("Generación", fontsize=7)
        ax.set_ylabel("% Frescura", fontsize=7)
        ax.set_ylim(0, 105)
        ax.legend(fontsize=6, framealpha=0.2, labelcolor=TEXTO)
        ax.tick_params(colors=GRIS_SUB, labelsize=6)
        ax.grid(True, color="#1E3A4A", lw=0.5)
        for s in ax.spines.values(): s.set_edgecolor(AZUL_PROF)

    def _dibujar_completo(self, mejor: Individuo, stats: Estadisticas):
        self._dibujar_convergencia(stats)
        self._dibujar_frescura(stats)
        self._dibujar_mapa_ruta(mejor)
        self._dibujar_comparativa(mejor)
        self.canvas.draw_idle()

    def _dibujar_mapa_ruta(self, mejor: Individuo):
        from datos_chiapas import CLIENTES, ORIGEN as ORG
        ax = self.ax_ruta
        ax.cla()
        ax.set_facecolor(BG_CARD)

        # Nodos
        xs = [ORG.lon] + [CLIENTES[i].lon for i in mejor.s_order]
        ys = [ORG.lat] + [CLIENTES[i].lat for i in mejor.s_order]

        colores_tramo = {0: AZUL_AGUA, 1: VERDE_VIVO, 2: NARANJA}

        # ── Límites del área con margen, para que el mapa base no quede pegado ──
        margen = 0.08
        x_min, x_max = min(xs) - margen, max(xs) + margen
        y_min, y_max = min(ys) - margen, max(ys) + margen
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)

        # ── Mapa base real (OpenStreetMap) ──────────────────────
        # Requiere conexión a internet. Si falla (sin internet, firewall,
        # límite de peticiones del servidor de mapas), se continúa sin
        # mapa de fondo en vez de tronar la aplicación.
        try:
            import contextily as ctx
            ctx.add_basemap(ax, crs="EPSG:4326",
                             source=ctx.providers.OpenStreetMap.Mapnik,
                             attribution=False)
        except Exception as e:
            print(f"[Aviso] No se pudo cargar el mapa base (¿sin internet?): {e}")

        # Dibujar segmentos
        for seg in range(len(mejor.s_order)):
            x1, y1 = xs[seg],   ys[seg]
            x2, y2 = xs[seg+1], ys[seg+1]
            tipo = mejor.r_path[seg] if seg < len(mejor.r_path) else 0
            ax.annotate("", xy=(x2,y2), xytext=(x1,y1),
                        arrowprops=dict(arrowstyle="->",
                                        color=colores_tramo[tipo], lw=2.2))

        # Marcadores
        ax.scatter([ORG.lon], [ORG.lat], color=ROJO_ALGA, s=90, zorder=5,
                   edgecolors="white", linewidths=0.8)
        ax.annotate(f"ORIGEN\n{ORG.nombre}", (ORG.lon, ORG.lat),
                    fontsize=5.5, color=ROJO_ALGA, fontweight="bold",
                    xytext=(3, 3), textcoords="offset points")

        for orden, idx in enumerate(mejor.s_order):
            n = CLIENTES[idx]
            ax.scatter([n.lon], [n.lat], color=AZUL_AGUA, s=60, zorder=5,
                       edgecolors="white", linewidths=0.8)
            ax.annotate(f"{orden+1}·{n.nombre.split()[0]}",
                        (n.lon, n.lat), fontsize=5.5, color=TEXTO, fontweight="bold",
                        xytext=(3, 3), textcoords="offset points")

        ax.set_title("Mejor Ruta Encontrada", color=AZUL_AGUA, fontsize=9,
                     fontweight="bold", fontfamily="monospace")
        ax.set_xlabel("Longitud", fontsize=7)
        ax.set_ylabel("Latitud", fontsize=7)
        ax.tick_params(colors=GRIS_SUB, labelsize=6)
        for s in ax.spines.values(): s.set_edgecolor(AZUL_PROF)

    def _dibujar_comparativa(self, mejor: Individuo):
        """Ruta AG vs estimación manual (orden natural de clientes)."""
        from datos_chiapas import CLIENTES
        from modelado import evaluar
        ax = self.ax_comp
        ax.cla()
        ax.set_facecolor(BG_CARD)

        # Crear individuo "manual" con orden natural y tipo libre
        from individuo import Individuo as Ind
        n = mejor.n_clientes()
        manual = Ind(
            s_order=list(range(n)),
            r_path =[0]*(n-1),
            w_load =[0.0]*(n-1)
        )
        evaluar(manual)

        categorias = ["Fitness", "Frescura %", "Dist/10 km", "Costo/50 MXN"]
        vals_ag  = [mejor.fitness * 100,
                    mejor.frescura_final,
                    mejor.distancia_total / 10,
                    mejor.costo_operativo / 50]
        vals_man = [manual.fitness * 100,
                    manual.frescura_final,
                    manual.distancia_total / 10,
                    manual.costo_operativo / 50]

        x = range(len(categorias))
        w = 0.35
        ax.bar([i - w/2 for i in x], vals_ag,  width=w, color=VERDE_VIVO,
               alpha=0.85, label="AG")
        ax.bar([i + w/2 for i in x], vals_man, width=w, color=ROJO_ALGA,
               alpha=0.85, label="Manual")

        ax.set_xticks(list(x))
        ax.set_xticklabels(categorias, fontsize=6, color=TEXTO)
        ax.set_title("AG vs Ruta Manual", color=AZUL_AGUA, fontsize=9,
                     fontweight="bold", fontfamily="monospace")
        ax.legend(fontsize=7, framealpha=0.2, labelcolor=TEXTO)
        ax.tick_params(colors=GRIS_SUB, labelsize=6)
        ax.grid(True, color="#1E3A4A", lw=0.5, axis="y")
        for s in ax.spines.values(): s.set_edgecolor(AZUL_PROF)