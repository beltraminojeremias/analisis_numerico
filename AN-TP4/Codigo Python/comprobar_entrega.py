"""Prueba reproducible de la copia de código entregada con R2.

Volvemos a calcular modelos, cinemática y polinomios en una carpeta temporal;
comparamos contra los resultados del informe y probamos nueve pares reales.
No sobrescribimos la medición original ni los resultados de referencia.
Ejecutar con: python ejecutar_tp4.py comprobar
"""

from pathlib import Path
import contextlib
import json
import tempfile
import numpy as np
import cv2
import tp4_analisis as tp
import tp4_revision_r2 as revision
import exportar_polinomios_r2 as anexo


def compare_nested(actual, reference, path="raiz"):
    """Comparar un JSON numérico e indicar la clave si aparece una diferencia.

    Las tolerancias admiten redondeo de coma flotante, no cambios del modelo.
    La versión instalada se informa aparte porque es una característica del
    entorno y no un resultado numérico. Los demás textos deben coincidir.
    """
    if isinstance(reference, dict):
        assert actual.keys() == reference.keys(), path
        for key in reference:
            if key != "versiones":
                compare_nested(actual[key], reference[key], f"{path}.{key}")
    elif isinstance(reference, list):
        assert len(actual) == len(reference), path
        for i, (a, b) in enumerate(zip(actual, reference)):
            compare_nested(a, b, f"{path}[{i}]")
    elif isinstance(reference, (float, int)):
        assert np.isclose(actual, reference, rtol=1e-8, atol=1e-8), (
            path,
            actual,
            reference,
        )
    else:
        assert actual == reference, (path, actual, reference)


def main():
    """Recalcular y contrastar el contenido esencial de R2 con su referencia."""
    root = Path(__file__).resolve().parents[1]
    reference = root / "Resultados de referencia"
    evidence = root / "Comprobaciones"
    evidence.mkdir(exist_ok=True)
    result = {
        "estado": "en curso",
        "versiones": {"OpenCV": cv2.__version__, "NumPy": np.__version__},
    }
    # Una prueba interrumpida no debe dejar visible el aprobado de otra corrida.
    (evidence / "resultado_comprobacion.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # El informe conserva sus propios archivos. Redirigimos solamente las
    # salidas del cálculo de prueba, durante la ejecución de esta función.
    saved_revision, saved_anexo = revision.DATA, anexo.DATA
    try:
        with tempfile.TemporaryDirectory(prefix="calculo_", dir=evidence) as folder:
            temp = Path(folder)
            revision.DATA = anexo.DATA = temp
            with (evidence / "detalle_calculo.txt").open("w", encoding="utf-8") as log:
                with contextlib.redirect_stdout(log):
                    revision.main(solo_calculo=True)
                    anexo.main()
            for name in ["resumen.json", "polinomios_anexo.json"]:
                compare_nested(
                    json.loads((temp / name).read_text(encoding="utf-8")),
                    json.loads((reference / name).read_text(encoding="utf-8")),
                    name,
                )
            # Comparamos todos los arreglos, además del resumen. Así una media
            # coincidente no puede ocultar cambios entre muestras individuales.
            with np.load(temp / "analisis.npz") as actual, np.load(
                reference / "analisis.npz"
            ) as expected:
                assert set(actual.files) == set(expected.files)
                for name in actual.files:
                    assert actual[name].shape == expected[name].shape, name
                    assert np.allclose(
                        actual[name], expected[name], rtol=1e-9, atol=1e-8
                    ), name
                result["arreglos_modelos_comprobados"] = len(actual.files)
            result["modelos_cinematica_y_polinomios"] = "coinciden"
    finally:
        revision.DATA, anexo.DATA = saved_revision, saved_anexo

    d = np.genfromtxt(
        tp.DATA_DIR / "trayectoria_y_reconstrucciones.csv", delimiter=",", names=True
    )
    result["rapidez_original"] = {}
    for smooth, key in [(False, "speed_raw_px_s"), (True, "speed_filtered_px_s")]:
        speed = tp.speed_from_xy(d["map_x_px"], d["map_y_px"], d["time_s"], smooth)
        error = float(np.max(abs(speed - d[key])))
        assert error < 1e-8, (key, error)
        result["rapidez_original"][key] = {
            "muestras": len(speed),
            "diferencia_maxima": error,
        }

    # Elegimos cuadros que no son anclajes programados: en un anclaje, el CSV
    # guarda conteos del mapa, que tienen un significado diferente.
    cv2.setRNGSeed(42)
    cv2.setNumThreads(4)
    capture = cv2.VideoCapture(str(tp.VIDEO_PATH))
    pairs = []
    try:
        for index in [1, 2, 15, 31, 151, 301, 451, 601, 748]:
            capture.set(cv2.CAP_PROP_POS_FRAMES, index - 1)
            ok1, a = capture.read()
            ok2, b = capture.read()
            assert ok1 and ok2, f"No se pudieron leer cuadros vecinos a {index}"
            _, valid, inliers = tp.MapRegistrar.interframe_transform(
                cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
            )
            pairs.append(
                {"cuadros": [index - 1, index], "validos": valid, "inliers": inliers}
            )
            assert valid == int(d["valid_points"][index]), (index, valid)
            assert inliers == int(d["inliers"][index]), (index, inliers)
    finally:
        capture.release()
    result["pares_reproducidos"] = pairs
    # En otra plataforma un conteo distinto puede reflejar cambios de OpenCV
    # o del decodificador. Una falla requiere revisar el entorno; no se oculta.
    result["alcance"] = (
        "Cálculo completo desde CSV y nueve pares visuales; no revalida aquí los tres videos completos."
    )
    result["estado"] = "aprobado"
    path = evidence / "resultado_comprobacion.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
