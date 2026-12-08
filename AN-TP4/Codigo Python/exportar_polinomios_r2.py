"""Obtención de los coeficientes desarrollados del anexo matemático de R2.

Leemos analisis.npz y exportamos polinomios_anexo.json. Los coeficientes se
guardan completos; también verificamos qué cambia al imprimir nueve cifras
significativas, como se hizo en las ecuaciones del informe.

El polinomio global usa tau = 2*t/t_final - 1. Cada tramo local usa
u = (t-t_i)/(t_(i+1)-t_i). Las coordenadas X e Y son cartesianas relativas
al inicio; Z sigue siendo una escala sin unidad. Este script calcula datos
del anexo: las ecuaciones editables ya están incluidas en el informe Word.
"""

from pathlib import Path
import json
import numpy as np
import tp4_analisis as tp
from verificar_informe_r2 import spline_natural

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Codigo Python" / "resultados" / "version_2_r2"
# Las ecuaciones del informe imprimen nueve cifras significativas.
# Los JSON de referencia mantienen también los coeficientes completos.
DIGITS = 9


def rounded(values):
    """Imitar las nueve cifras significativas de los coeficientes impresos.

    No son nueve decimales fijos: el formato g adapta la escala. Conservamos
    la forma del arreglo. Estos valores redondeados sólo se usan para medir
    el error de impresión; los coeficientes completos también se guardan.
    """
    return np.array(
        [float(f"{x:.{DIGITS}g}") for x in np.asarray(values).flat]
    ).reshape(np.shape(values))


def natural_coefficients(t, f):
    """Desarrollar cada tramo natural como c0+c1*u+c2*u²+c3*u³.

    t contiene tiempos nodales y f los valores de una componente. Resolvemos
    las segundas derivadas con las mismas condiciones naturales del modelo.
    La salida tiene forma (n-1,4), un renglón por tramo. u=(t-ti)/hi:
    por eso aparecen factores hi² en los coeficientes. No debemos evaluar
    estos coeficientes usando directamente segundos en lugar de u.
    """
    h = np.diff(t)
    n = len(t)
    # El sistema es el mismo del spline natural. Sus incógnitas son
    # segundas derivadas respecto del tiempo, no coeficientes del polinomio.
    mat = np.zeros((n, n))
    rhs = np.zeros(n)
    mat[0, 0] = mat[-1, -1] = 1
    for i in range(1, n - 1):
        mat[i, i - 1 : i + 2] = [h[i - 1], 2 * (h[i - 1] + h[i]), h[i]]
        rhs[i] = 6 * ((f[i + 1] - f[i]) / h[i] - (f[i] - f[i - 1]) / h[i - 1])
    m = np.linalg.solve(mat, rhs)
    m[0] = m[-1] = 0.0
    # Cambiamos a u=(t-ti)/h. La tabla devuelve coeficientes en orden
    # ascendente: constante, lineal, cuadrático y cúbico.
    return np.column_stack(
        [
            f[:-1],
            np.diff(f) - h * h * (2 * m[:-1] + m[1:]) / 6,
            h * h * m[:-1] / 2,
            h * h * (m[1:] - m[:-1]) / 6,
        ]
    )


def hermite_coefficients(t, f):
    """Desarrollar los tramos de Hermite en potencias de u.

    Las pendientes m se estiman como en local_cubic_interpolation. h*m
    convierte una pendiente respecto del tiempo a una pendiente respecto
    de u. La salida ordena constante, lineal, cuadrático y cúbico por tramo.
    """
    h = np.diff(t)
    m = np.gradient(f.astype(float), t)
    d = np.diff(f)
    return np.column_stack(
        [
            f[:-1],
            h * m[:-1],
            3 * d - h * (2 * m[:-1] + m[1:]),
            -2 * d + h * (m[:-1] + m[1:]),
        ]
    )


def main():
    """Exportar los polinomios del anexo y comprobar que representan los modelos.

    Convertimos coordenadas del mapa a X/Y cartesianas relativas, obtenemos
    coeficientes y evaluamos modelos completos y redondeados en una malla
    que incluye todos los cuadros originales. Verificamos continuidad en
    los tramos y condiciones naturales. Si una comprobación falla, assert
    interrumpe la exportación: no debe ejecutarse Python con la opción -O.
    """
    # Leemos los mismos nodos y modelos guardados por el programa R2.
    data = np.load(DATA / "analisis.npz")
    t = data["time"]
    frames = data["nodes"].astype(int)
    tn = t[frames]
    origin = data["xyz"][0, :2]
    # El informe expresa X e Y respecto del inicio y con Y hacia arriba.
    # La Z relativa no cambia al hacer esta conversión.
    xyz = data["xyz"].copy()
    xyz[:, 0] -= origin[0]
    xyz[:, 1] = origin[1] - xyz[:, 1]
    tau = 2 * (tn - tn[0]) / (tn[-1] - tn[0]) - 1
    global_coeffs = []
    # Ajustamos en base Chebyshev y convertimos a potencias ordinarias
    # de tau. Esta conversión permite escribir los polinomios desarrollados.
    for j in range(3):
        c = np.polynomial.chebyshev.chebfit(tau, data["xyz"][frames, j], 9)
        c = np.polynomial.chebyshev.cheb2poly(c)
        if j == 0:
            c[0] -= origin[0]
        if j == 1:
            c = -c
            c[0] += origin[1]
        global_coeffs.append(c)
    global_coeffs = np.array(global_coeffs)
    spline = np.array([natural_coefficients(tn, xyz[frames, j]) for j in range(3)])
    hermite = np.array([hermite_coefficients(tn, xyz[frames, j]) for j in range(3)])
    # La malla reúne los 750 instantes originales y otros 20 001 uniformes.
    # np.unique quita las coincidencias; quedan 20 749 instantes distintos.
    tq = np.unique(np.r_[t, np.linspace(0, tn[-1], 20001)])
    intervals = np.clip(np.searchsorted(tn, tq, side="right") - 1, 0, len(tn) - 2)
    u = (tq - tn[intervals]) / (tn[intervals + 1] - tn[intervals])
    verification = {}
    # Comparamos cada familia completa y redondeada con su evaluador
    # original. Eso controla la expansión y el efecto de imprimir coeficientes.
    for name, coefficients in [
        ("global", global_coeffs),
        ("spline", spline),
        ("hermite", hermite),
    ]:
        exact, printed, reference = ([], [], [])
        for j in range(3):
            if name == "global":
                q = 2 * tq / tn[-1] - 1
                exact.append(np.polynomial.polynomial.polyval(q, coefficients[j]))
                printed.append(
                    np.polynomial.polynomial.polyval(q, rounded(coefficients[j]))
                )
                ref = tp.global_chebyshev_fit(tn, data["xyz"][frames, j], tq)
                if j == 0:
                    ref -= origin[0]
                if j == 1:
                    ref = origin[1] - ref
            else:
                c = coefficients[j][intervals]
                cr = rounded(coefficients[j])[intervals]
                exact.append(
                    np.sum(
                        c * np.column_stack([np.ones_like(u), u, u * u, u**3]), axis=1
                    )
                )
                printed.append(
                    np.sum(
                        cr * np.column_stack([np.ones_like(u), u, u * u, u**3]), axis=1
                    )
                )
                method = (
                    spline_natural if name == "spline" else tp.local_cubic_interpolation
                )
                ref = method(tn, xyz[frames, j], tq)
            reference.append(ref)
        exact, printed, reference = (
            np.array(exact).T,
            np.array(printed).T,
            np.array(reference).T,
        )
        assert np.max(abs(exact - reference)) < 1e-07, name
        diff = printed - reference
        xy_error = float(np.max(np.linalg.norm(diff[:, :2], axis=1)))
        z_error = float(np.max(abs(diff[:, 2])))
        # El redondeo del anexo debe cambiar XY menos de 0.001 px y Z menos
        # de 1e-7 en esta comprobación. Es tolerancia de impresión, no de seguimiento.
        assert xy_error < 0.001 and z_error < 1e-07, (name, xy_error, z_error)
        verification[name] = {
            "error_maximo_XY_redondeo_px": xy_error,
            "error_maximo_Z_redondeo": z_error,
            "error_maximo_coeficientes_completos": float(
                np.max(abs(exact - reference))
            ),
        }
        at_samples = np.searchsorted(tq, t)
        saved = data[name].copy()
        saved[:, 0] -= origin[0]
        saved[:, 1] = origin[1] - saved[:, 1]
        assert np.allclose(exact[at_samples], saved, atol=1e-08), name
    h = np.diff(tn)
    for name, cs in [("spline", spline), ("hermite", hermite)]:
        for c in cs:
            # En u=1, el valor es la suma de coeficientes. Para comparar derivadas
            # respecto del tiempo dividimos por h o por h²; cada tramo tiene su duración.
            assert np.max(abs(c[:-1].sum(axis=1) - c[1:, 0])) < 1e-08
            assert (
                np.max(
                    abs(
                        (c[:-1, 1] + 2 * c[:-1, 2] + 3 * c[:-1, 3]) / h[:-1]
                        - c[1:, 1] / h[1:]
                    )
                )
                < 1e-08
            )
            # Hermite comparte primera derivada. El spline, además, comparte
            # segunda derivada y cumple las condiciones naturales en los extremos.
            if name == "spline":
                assert (
                    np.max(
                        abs(
                            (2 * c[:-1, 2] + 6 * c[:-1, 3]) / h[:-1] ** 2
                            - 2 * c[1:, 2] / h[1:] ** 2
                        )
                    )
                    < 1e-08
                )
                assert abs(c[0, 2]) < 1e-09
                assert abs(2 * c[-1, 2] + 6 * c[-1, 3]) < 1e-09
    # Guardamos coeficientes, variables de evaluación, tiempos nodales
    # y comprobaciones. El orden de las componentes queda escrito en el JSON.
    output = {
        "cifras_significativas": DIGITS,
        "origen_mapa_px": origin.tolist(),
        "cuadros_nodales": frames.tolist(),
        "tiempos_nodales_s": tn.tolist(),
        "global_potencias_tau": global_coeffs.tolist(),
        "spline_potencias_u": spline.tolist(),
        "hermite_potencias_u": hermite.tolist(),
        "verificacion": verification,
        "puntos_de_comparacion": len(tq),
        "duracion_caso_4_s": float(data["real_time"][-1]),
        "orden_coeficientes": "Constante, lineal, cuadrático, etc.; componentes X cartesiana, Y cartesiana, Z relativa.",
    }
    path = DATA / "polinomios_anexo.json"
    path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(verification, ensure_ascii=False, indent=2))
    print(path)


if __name__ == "__main__":
    main()
