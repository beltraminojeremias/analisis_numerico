"""Las doce figuras que acompañan el informe R2.

Este archivo se ejecuta después del cálculo y la validación de A, B y 4.
Lee datos guardados y produce PNG en imagenes/version_2_r2/figuras.
Las figuras no vuelven a calcular el seguimiento por flujo óptico.

El código dibuja al ejecutarse: no conviene importarlo como biblioteca.
Usamos ejecutar_tp4.py figuras, que comprueba antes los archivos necesarios.
Los colores y tamaños organizan la lectura; no intervienen en los resultados.
"""

from salidas_r2 import preparar_figuras, leer_cuadro, comprobar_figuras

preparar_figuras()

import json
import numpy as np
import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import tp4_analisis as tp
from tp4_revision_r2 import DATA, MEDIA

# Las figuras se producen en una carpeta propia de esta ejecución.
FIG = MEDIA / "figuras"
FIG.mkdir(exist_ok=True)
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "legend.fontsize": 8.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.18,
        "figure.dpi": 120,
        "savefig.dpi": 230,
    }
)
# analisis.npz contiene los modelos y la cinemática de R2; el CSV
# original aporta las dos series de rapidez del diagnóstico.
a = np.load(DATA / "analisis.npz")
t = a["time"]
xy = a["xyz"][:, :2]
z = a["xyz"][:, 2]
d = np.genfromtxt(
    tp.DATA_DIR / "trayectoria_y_reconstrucciones.csv", delimiter=",", names=True
)
sat = cv2.cvtColor(cv2.imread(str(tp.MAP_PATH)), cv2.COLOR_BGR2RGB)
C = {
    "measured": "#747F89",
    "global": "#C36325",
    "spline": "#185E88",
    "hermite": "#6A4791",
    "real": "#00806B",
}


def save(fig, name):
    """Guardar una figura PNG y liberar sus recursos.

    name es el nombre sin extensión. bbox_inches recorta el margen exterior,
    no los datos. Cerrar cada figura evita acumular ventanas y memoria.
    """
    fig.savefig(FIG / (name + ".png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Guardada: " + name + ".png", flush=True)


def plane(ax, x, y, **kw):
    """Dibujar posiciones del mapa en el plano cartesiano relativo al inicio.

    Restamos el origen e invertimos Y para que el eje positivo apunte arriba.
    La misma escala visual en ambos ejes evita deformar la trayectoria.
    kw reúne opciones de dibujo como color, grosor y texto de leyenda.
    """
    ax.plot(x - xy[0, 0], -(y - xy[0, 1]), **kw)
    ax.set_xlabel("X relativa [px]")
    ax.set_ylabel("Y relativa [px]")
    ax.set_aspect("equal", adjustable="datalim")


def mapview(ax):
    """Mostrar el mapa con sus coordenadas de imagen, donde Y crece hacia abajo.

    El encuadre se ajusta a la zona del recorrido con un margen de 100 px.
    Esta orientación es distinta de la usada por plane y está indicada
    en los rótulos. La imagen se convierte a RGB antes de llegar aquí.
    """
    ax.imshow(sat)
    ax.set_xlabel("X del mapa [px]")
    ax.set_ylabel("Y del mapa [px]")
    ax.set_xlim(max(0, xy[:, 0].min() - 100), xy[:, 0].max() + 100)
    ax.set_ylim(xy[:, 1].max() + 100, xy[:, 1].min() - 100)
    ax.grid(False)


# Figura 1. Orden de las etapas: medición, modelado, síntesis y validación.
# Las flechas ilustran ese recorrido de lectura.
fig, ax = plt.subplots(figsize=(7.1, 3.5))
ax.axis("off")
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
boxes = [
    (0.1, 3.6, "Video original\ny mapa"),
    (3.55, 3.6, "Grises y esquinas\nShi–Tomasi"),
    (7, 3.6, "Lucas–Kanade\ny control ida–vuelta"),
    (7, 2, "Similitud robusta\ny composición"),
    (3.55, 2, "Anclajes SIFT\ncontra el mapa"),
    (0.1, 2, "Centro y escala\nX, Y, Z"),
    (0.1, 0.4, "Diferenciación\ny diagnóstico"),
    (3.55, 0.4, "Modelos global\ny spline local"),
    (7, 0.4, "Videos y nueva\nmedición por flujo"),
]
for x, y, s in boxes:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            2.85,
            0.8,
            boxstyle="round,pad=.05",
            edgecolor="#185E88",
            facecolor="#F0F5F8",
            lw=1,
        )
    )
    ax.text(x + 1.425, y + 0.4, s, ha="center", va="center", fontsize=10)
for st, en in [
    ((2.95, 4), (3.5, 4)),
    ((6.4, 4), (6.95, 4)),
    ((8.4, 3.55), (8.4, 2.85)),
    ((6.95, 2.4), (6.45, 2.4)),
    ((3.5, 2.4), (3, 2.4)),
    ((1.5, 1.95), (1.5, 1.25)),
    ((3, 0.8), (3.5, 0.8)),
    ((6.45, 0.8), (6.95, 0.8)),
]:
    ax.annotate(
        "",
        xy=en,
        xytext=st,
        arrowprops={"arrowstyle": "->", "color": "#425869", "lw": 1.4},
    )
save(fig, "01_diagrama")
# Figura 2. Mostramos la misma medición en coordenadas cartesianas
# y sobre el mapa. El cambio de orientación de Y es intencional.
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.5), layout="constrained")
plane(axs[0], xy[:, 0], xy[:, 1], color=C["spline"], lw=1.1)
axs[0].scatter([0], [0], s=25, c="#A3392B", zorder=5)
axs[0].set_title("Trayectoria cartesiana")
mapview(axs[1])
axs[1].plot(xy[:, 0], xy[:, 1], color="#FFFF62", lw=1.3)
axs[1].scatter(xy[0, 0], xy[0, 1], color="red", s=22)
axs[1].set_title("Trayectoria sobre el mapa")
save(fig, "02_trayectoria")
# Figura 3. Z es escala relativa. La rapidez gris es la derivada directa;
# la azul proviene de promediar posiciones y luego derivar, en ese orden.
fig, axs = plt.subplots(2, 1, figsize=(7.1, 5.1), layout="constrained", sharex=True)
axs[0].plot(t, z, color=C["real"])
axs[0].axhline(1, color="gray", ls="--", lw=0.8)
axs[0].set_ylabel("Z relativa [sin unidad]")
axs[0].set_title("Escala del registro cuadro–mapa")
axs[1].plot(
    t,
    d["speed_raw_px_s"],
    color="#ABB2B9",
    lw=0.7,
    label="Derivada de la posición medida",
)
axs[1].plot(
    t,
    d["speed_filtered_px_s"],
    color=C["spline"],
    lw=1.3,
    label="Posición promediada en 7 cuadros y luego derivada",
)
axs[1].set_ylabel("Rapidez [px/s]")
axs[1].set_xlabel("Tiempo [s]")
axs[1].legend(loc="upper center", fontsize=8)
save(fig, "03_escala_rapidez")
# Figura 4. Los puntos amarillos son los 32 nodos comunes a los modelos.
# La ampliación permite ver las diferencias cerca de los giros.
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.8), layout="constrained")
for ax in axs:
    mapview(ax)
    ax.plot(xy[:, 0], xy[:, 1], color="white", lw=1.5, label="Medición")
    for key, col, label in [
        ("global", "#FF9448", "Global, grado 9"),
        ("spline", "#2EE7F1", "Spline natural"),
    ]:
        ax.plot(a[key][:, 0], a[key][:, 1], color=col, lw=1.1, label=label)
    ix = a["nodes"]
    ax.scatter(xy[ix, 0], xy[ix, 1], color="#FFF36F", s=9, label="32 nodos", zorder=4)
axs[0].set_title("Comparación sobre el mapa")
axs[1].set_xlim(1300, 2400)
axs[1].set_ylim(2200, 1100)
axs[1].set_title("Ampliación de los giros")
handles, labels = axs[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="outside lower center", ncol=4, fontsize=8)
save(fig, "04_modelos_mapa")
# Figura 5. El error es distancia euclídea a la medición en cada instante,
# no una distancia al punto más cercano de otra curva.
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.7), layout="constrained")
plane(axs[0], xy[:, 0], xy[:, 1], color=C["measured"], lw=1, label="Medición")
for key, label in [("global", "Global"), ("spline", "Spline")]:
    plane(axs[0], a[key][:, 0], a[key][:, 1], color=C[key], lw=1.1, label=label)
axs[0].legend()
axs[0].set_title("Comparación en el plano XY")
for key, label in [("global", "Global"), ("hermite", "Hermite"), ("spline", "Spline")]:
    axs[1].plot(
        t, np.linalg.norm(a[key][:, :2] - xy, axis=1), color=C[key], label=label, lw=1
    )
axs[1].set_xlabel("Tiempo [s]")
axs[1].set_ylabel("Distancia a la medición [px]")
axs[1].set_title("Error de reconstrucción")
axs[1].legend()
save(fig, "05_modelos_plano")
# Figura 6. Separamos X(t), Y(t) y Z(t) para ver las tres componentes.
# Aquí X e Y están en coordenadas del mapa, como dicen los rótulos.
fig, axs = plt.subplots(3, 1, figsize=(7.1, 5.8), layout="constrained", sharex=True)
for j, ax in enumerate(axs):
    ax.plot(t, a["xyz"][:, j], color=C["measured"], lw=1, label="Medición")
    for key, label in [("global", "Global"), ("spline", "Spline")]:
        ax.plot(t, a[key][:, j], color=C[key], lw=1.1, label=label)
    ax.scatter(t[a["nodes"]], a["xyz"][a["nodes"], j], s=8, c="black", zorder=5)
    ax.set_ylabel(["X del mapa [px]", "Y del mapa [px]", "Z relativa"][j])
axs[0].legend(ncol=3)
axs[-1].set_xlabel("Tiempo [s]")
save(fig, "06_componentes")
# Figura 7. Ejemplo ilustrativo de arco y cuerda, no una medición del TP.
# Sirve para explicar por qué cuerdas iguales y arcos iguales son distintos.
fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.8), layout="constrained")
u = np.linspace(0, 1, 400)
xx = u * 5
yy = np.sin(1.7 * np.pi * u)
for ax in axs:
    ax.plot(xx, yy, c=C["spline"])
    ax.set_aspect("equal")
    ax.axis("off")
us = np.linspace(0, 1, 10) ** 1.8
axs[0].scatter(us * 5, np.sin(1.7 * np.pi * us), c=C["global"], s=24)
axs[0].set_title("Muestreo temporal con rapidez variable")
arc = np.r_[0, np.cumsum(np.hypot(np.diff(xx), np.diff(yy)))]
un = np.interp(np.linspace(0, arc[-1], 10), arc, u)
axs[1].plot(un * 5, np.sin(1.7 * np.pi * un), "o--", c=C["global"], ms=4)
axs[1].set_title("Arcos iguales; las cuerdas pueden diferir")
save(fig, "07_arco_cuerda")
# Figura 8. Leemos el cuadro 180, correspondiente a t=6 s a 30 fps.
# Si todavía no generamos los videos, usamos los dos cuadros de R2
# incluidos en Resultados de referencia. leer_cuadro informa el origen.
fig, axs = plt.subplots(1, 2, figsize=(7.1, 3.5), layout="constrained")
for ax, tag in zip(axs, ["A", "B"]):
    fr = leer_cuadro(tag)
    ax.imshow(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    ax.axis("off")
    ax.set_title("Caso " + tag + " · t = 6,00 s")
save(fig, "08_cuadros_ab")
# Figura 9. Contrastamos A y B con los datos recuperados por flujo.
# Cada rapidez por cuerda se ubica en el punto medio de su intervalo.
fig, axs = plt.subplots(2, 2, figsize=(7.2, 6.1), layout="constrained")
for col, tag in enumerate(["A", "B"]):
    v = np.load(DATA / f"validacion_{tag}.npz")
    plane(axs[0, col], v["x"], v["y"], color=C["global"], lw=2, label="Programada")
    plane(
        axs[0, col],
        v["measured_x"],
        v["measured_y"],
        color=C["spline"],
        lw=0.8,
        label="Medida",
    )
    axs[0, col].set_title("Caso " + tag)
    axs[0, col].legend()
    mid = (v["time"][1:] + v["time"][:-1]) / 2
    axs[1, col].plot(
        mid, v["measured_speed"], color="#ABB2B9", lw=0.8, label="Medida por flujo"
    )
    axs[1, col].plot(
        mid, v["intended_speed"], color=C["spline"], lw=1, label="Cuerdas programadas"
    )
    # Esta referencia de rapidez por arco corresponde a R2: L/T.
    # Es un rótulo numérico de la figura, no un parámetro del seguimiento.
    axs[1, col].axhline(
        320.9089234, color=C["global"], ls="--", lw=0.8, label="Rapidez por arco"
    )
    axs[1, col].set_xlabel("Tiempo [s]")
    axs[1, col].set_ylabel("Rapidez [px/s]")
    axs[1, col].legend(fontsize=7.5)
save(fig, "09_validacion_ab")
# Figura 10. La desviación de Fourier se compara a igual parámetro
# geométrico antes de aplicar la ley temporal del caso 4.
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4), layout="constrained")
plane(
    axs[0],
    a["uniform_x"],
    a["uniform_y"],
    c=C["spline"],
    label="Spline cerrado",
    lw=1.1,
)
plane(axs[0], a["smooth_x"], a["smooth_y"], c=C["real"], label="16 armónicos", lw=1.1)
axs[0].legend()
axs[0].set_title("Geometría del caso 4")
dev = np.hypot(a["smooth_x"] - a["uniform_x"], a["smooth_y"] - a["uniform_y"])
axs[1].plot(np.linspace(0, 1, len(dev)), dev, c=C["real"])
axs[1].set_xlabel("Parámetro geométrico u")
axs[1].set_ylabel("Diferencia entre curvas [px]")
axs[1].set_title("Desviación a igual parámetro")
save(fig, "10_suavizado_real")
# Figura 11. Cinemática analítica planificada y límites adoptados.
# La aceleración tangencial tiene signo; también dibujamos su límite negativo.
fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.5), layout="constrained")
for ax, key, lim, title, unit in zip(
    axs.flat,
    ["real_speed", "real_at", "real_an", "real_jerk"],
    [500, 160, 200, 120],
    ["Rapidez", "Aceleración tangencial", "Aceleración normal", "Tirón (jerk)"],
    ["px/s", "px/s²", "px/s²", "px/s³"],
):
    ax.plot(a["real_time"], a[key], color=C["real"])
    ax.axhline(lim, color=C["global"], ls="--", lw=1, label="Límite")
    if key == "real_at":
        ax.axhline(-lim, color=C["global"], ls="--", lw=1)
    ax.set_title(title)
    ax.set_xlabel("Tiempo [s]")
    ax.set_ylabel(unit)
    ax.legend()
save(fig, "11_dinamica_real")
# Figura 12. Recuperación del caso 4 desde el video y comparación
# con su recorrido programado. El lanzador verifica este NPZ antes de empezar.
path = DATA / "validacion_4.npz"
if path.exists():
    v = np.load(path)
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4), layout="constrained")
    plane(axs[0], v["x"], v["y"], c=C["global"], lw=2, label="Programada")
    plane(axs[0], v["measured_x"], v["measured_y"], c=C["real"], lw=0.8, label="Medida")
    axs[0].legend()
    axs[0].set_title("Ruta recuperada del video 4")
    mid = (v["time"][1:] + v["time"][:-1]) / 2
    axs[1].plot(mid, v["measured_speed"], c="#ABB2B9", lw=0.8, label="Medida por flujo")
    axs[1].plot(mid, v["intended_speed"], c=C["real"], lw=1, label="Programada")
    axs[1].set_xlabel("Tiempo [s]")
    axs[1].set_ylabel("Rapidez [px/s]")
    axs[1].legend()
    axs[1].set_title("Aceleración y frenado progresivos")
    save(fig, "12_validacion_real")
comprobar_figuras()
print(FIG)
