"""Punto de entrada de la entrega: elegir una tarea y comprobar sus archivos.

Ejemplo desde la carpeta descomprimida:
    python ejecutar_tp4.py calcular

Este archivo organiza la ejecución. Las cuentas del TP están en los módulos
de Codigo Python. No hace falta abrirlos y cambiar variables para elegir modo.
"""

from pathlib import Path
import argparse
import os
import runpy
import sys

ROOT = Path(__file__).resolve().parent
CODE = ROOT / "Codigo Python"


def require_files(paths):
    """Detenernos con una lista clara si falta algún archivo de entrada.

    paths contiene rutas completas. Mostramos rutas relativas a esta entrega
    para que otro integrante pueda localizar lo que falta en su computadora.
    """
    missing = [str(p.relative_to(ROOT)) for p in paths if not p.is_file()]
    if missing:
        raise FileNotFoundError("Faltan archivos:\n  " + "\n  ".join(missing))


def main(argv=None):
    """Leer el modo solicitado, revisar las entradas y llamar al módulo adecuado."""
    parser = argparse.ArgumentParser(
        description="TP4 R2: cálculo, videos, figuras, anexo y comprobación."
    )
    parser.add_argument(
        "tarea",
        nargs="?",
        default="calcular",
        choices=["calcular", "completo", "figuras", "anexo", "comprobar"],
        help="calcular es el modo predeterminado; completo también crea y mide videos",
    )
    parser.add_argument(
        "--desde-video",
        action="store_true",
        help="volver a medir el original en calcular o completo; lleva más tiempo",
    )
    args = parser.parse_args(argv)
    if args.desde_video and args.tarea not in {"calcular", "completo"}:
        parser.error("--desde-video se usa con calcular o completo")

    # Evitamos que las comprobaciones assert del modelo se desactiven por -O.
    if not __debug__:
        parser.error("Ejecutar sin -O: necesitamos las comprobaciones del cálculo.")

    # La caché de Matplotlib queda dentro de la entrega. sys.path permite
    # importar módulos de una carpeta cuyo nombre contiene un espacio.
    cache = ROOT / "Comprobaciones" / "cache_matplotlib"
    cache.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(cache))
    sys.path.insert(0, str(CODE))

    try:
        import tp4_analisis as tp

        tp.prepare_directories()
        data = CODE / "resultados" / "version_2_r2"
        media = ROOT / "imagenes" / "version_2_r2"
        data.mkdir(exist_ok=True)
        media.mkdir(exist_ok=True)

        if args.tarea in {"calcular", "completo"}:
            require_files(
                [tp.MAP_PATH, tp.DATA_DIR / "trayectoria_y_reconstrucciones.csv"]
                + ([tp.VIDEO_PATH] if args.desde_video else [])
            )
            import tp4_revision_r2 as revision

            revision.main(
                solo_calculo=args.tarea == "calcular", desde_video=args.desde_video
            )
            # Los coeficientes del anexo deben corresponder al cálculo recién hecho.
            import exportar_polinomios_r2 as anexo

            anexo.main()
            # Calcular también debe dejar las curvas listas para consultar.
            # La figura 8 puede usar los cuadros de referencia incluidos;
            # no hace falta haber sintetizado los videos para dibujarla.
            runpy.run_path(str(CODE / "figuras_informe_r2.py"), run_name="__main__")

        elif args.tarea == "anexo":
            require_files([data / "analisis.npz"])
            import exportar_polinomios_r2 as anexo

            anexo.main()

        elif args.tarea == "figuras":
            # El propio generador comprueba las entradas. Cuando todavía no
            # hay videos A/B, usa sus dos cuadros conservados en la entrega.
            require_files(
                [
                    tp.MAP_PATH,
                    tp.DATA_DIR / "trayectoria_y_reconstrucciones.csv",
                    data / "analisis.npz",
                    *[data / f"validacion_{tag}.npz" for tag in ("A", "B", "4")],
                ]
            )
            runpy.run_path(str(CODE / "figuras_informe_r2.py"), run_name="__main__")

        else:
            require_files(
                [
                    tp.MAP_PATH,
                    tp.VIDEO_PATH,
                    tp.DATA_DIR / "trayectoria_y_reconstrucciones.csv",
                ]
            )
            import comprobar_entrega

            comprobar_entrega.main()

    except ModuleNotFoundError as exc:
        parser.exit(
            1, f"Falta un módulo ({exc.name}). Instalar requirements.txt con pip.\n"
        )
    except (FileNotFoundError, RuntimeError, AssertionError, ValueError) as exc:
        parser.exit(1, f"No se pudo completar la tarea: {exc}\n")

    print(f"Tarea terminada: {args.tarea}")
    print("Los archivos están dentro de:", ROOT)


if __name__ == "__main__":
    main()
