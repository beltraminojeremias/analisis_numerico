"""Preparación y control de las imágenes que compartimos con el informe.

Las curvas se dibujan a partir de los archivos numéricos. La figura 8 necesita
además dos cuadros de los videos A y B. Incluimos esos cuadros en PNG, sin
pérdida adicional, para poder rehacer las figuras antes de generar los MP4.
No son una nueva medición: pertenecen a los videos que respaldan el informe R2.
"""

from pathlib import Path
import json
import os

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Codigo Python" / "resultados" / "version_2_r2"
MEDIA = ROOT / "imagenes" / "version_2_r2"
FIG = MEDIA / "figuras"
REFERENCIA = ROOT / "Resultados de referencia" / "cuadros"
NOMBRES = (
    "01_diagrama",
    "02_trayectoria",
    "03_escala_rapidez",
    "04_modelos_mapa",
    "05_modelos_plano",
    "06_componentes",
    "07_arco_cuerda",
    "08_cuadros_ab",
    "09_validacion_ab",
    "10_suavizado_real",
    "11_dinamica_real",
    "12_validacion_real",
)
ORIGEN_CUADROS = {}


def preparar_figuras():
    """Comprobar las entradas antes de dibujar y preparar carpetas locales.

    Calculamos las rutas desde este archivo, para que funcionen aunque la
    terminal esté en otra carpeta. La caché local también permite ejecutar
    Matplotlib en Linux sin depender de una carpeta personal escribible.
    """
    cache = ROOT / "Comprobaciones" / "cache_matplotlib"
    cache.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(cache))
    required = [
        ROOT / "Enunciado" / "mapa_satelital_completo.jpg",
        ROOT / "Codigo Python" / "resultados" / "trayectoria_y_reconstrucciones.csv",
        DATA / "analisis.npz",
        *[DATA / f"validacion_{tag}.npz" for tag in ("A", "B", "4")],
    ]
    for tag in ("A", "B"):
        if not (MEDIA / f"vuelo_caso_{tag}.mp4").is_file():
            required.append(REFERENCIA / f"caso_{tag}_cuadro_180.png")
    missing = [str(p.relative_to(ROOT)) for p in required if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            "Faltan entradas para las figuras:\n  " + "\n  ".join(missing)
        )
    FIG.mkdir(parents=True, exist_ok=True)
    ORIGEN_CUADROS.clear()
    # Un registro anterior no debe anunciar éxito si esta ejecución se corta.
    (MEDIA / "generacion_figuras.json").write_text(
        json.dumps({"estado": "en curso"}, ensure_ascii=False), encoding="utf-8"
    )
    print("Generando las 12 figuras en:", FIG, flush=True)
    print(
        "Las figuras 9 y 12 usan las validaciones guardadas. El modo completo las vuelve a medir.",
        flush=True,
    )


def leer_cuadro(tag):
    """Obtener el cuadro 180 de A o B, correspondiente a los seis segundos.

    Si hay un MP4 de trabajo, leemos sus píxeles. Si todavía no lo generamos,
    usamos el cuadro conservado de R2 y lo informamos. Un video existente que
    no se puede leer produce un error: no lo reemplazamos silenciosamente por
    la referencia ni guardamos una figura con un panel vacío.
    """
    import cv2

    video = MEDIA / f"vuelo_caso_{tag}.mp4"
    if video.is_file():
        cap = cv2.VideoCapture(str(video))
        try:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 180)
            ok, frame = cap.read()
        finally:
            cap.release()
        if not ok or frame is None:
            raise RuntimeError(
                f"No se pudo leer el cuadro 180 de {video}. Regenerar con completo."
            )
        source = video
    else:
        source = REFERENCIA / f"caso_{tag}_cuadro_180.png"
        frame = cv2.imread(str(source))
        if frame is None:
            raise RuntimeError(f"No se pudo leer el cuadro de referencia: {source}")
        print(
            f"Figura 8, caso {tag}: cuadro de referencia de R2 incluido en el ZIP.",
            flush=True,
        )
    ORIGEN_CUADROS[tag] = str(source.relative_to(ROOT)).replace("\\", "/")
    return frame


def comprobar_figuras():
    """Confirmar que las doce imágenes se guardaron y se pueden abrir.

    El registro enumera las salidas y el origen de los cuadros de la figura 8.
    Sólo escribimos estado completo al terminar todas las comprobaciones.
    """
    import cv2

    files = []
    for name in NOMBRES:
        path = FIG / f"{name}.png"
        pixels = cv2.imread(str(path))
        if pixels is None or min(pixels.shape[:2]) < 100:
            raise RuntimeError(f"La figura no se guardó correctamente: {path}")
        files.append(str(path.relative_to(ROOT)).replace("\\", "/"))
    result = {
        "estado": "completo",
        "cantidad": len(files),
        "archivos": files,
        "cuadros_figura_8": dict(ORIGEN_CUADROS),
        "validaciones_figuras_9_y_12": "Archivos validacion_A/B/4.npz de la carpeta de resultados.",
    }
    (MEDIA / "generacion_figuras.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Listo: {len(files)} imágenes PNG comprobadas en {FIG}", flush=True)
