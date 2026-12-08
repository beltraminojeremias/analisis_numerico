"""Recorrido completo de la versión R2 del TP4 de Análisis Numérico.

Orden de trabajo: leer la medición, elegir nodos, comparar modelos, cerrar la
curva, repartir muestras por arco, planificar el caso 4 y validar los videos.
El spline natural es el modelo local elegido; Hermite queda como comparación.

La ejecución habitual parte del CSV medido que acompaña la entrega. La opción
--desde-video vuelve a medir el original y constituye una nueva ejecución.
--solo-calculo calcula modelos y cinemática sin crear ni medir videos.
Las instrucciones de instalación y los comandos están en LEEME.md.
"""

from pathlib import Path
import argparse, json, csv
import numpy as np
import cv2
import tp4_analisis as tp
from verificar_informe_r2 import spline_natural

ROOT = tp.ROOT
DATA = tp.DATA_DIR / "version_2_r2"
MEDIA = tp.OUTPUT_DIR / "version_2_r2"
# Creamos también las carpetas superiores: un ZIP no conserva
# necesariamente las carpetas vacías de la ejecución anterior.
DATA.mkdir(parents=True, exist_ok=True)
MEDIA.mkdir(parents=True, exist_ok=True)


def fourier_coeff(x):
    """Obtener coeficientes complejos normalizados de una serie periódica.

    x incluye el punto final repetido. Lo quitamos para que la FFT no
    cuente dos veces la misma fase. Dividimos por la cantidad de muestras
    porque fourier_value usa la convención de coeficientes normalizados.
    """
    # Excluimos el último punto repetido antes de normalizar la transformada.
    return np.fft.rfft(x[:-1]) / len(x[:-1])


def fourier_value(c, u, derivative=0):
    """Evaluar la serie de Fourier o una derivada respecto de su parámetro.

    c contiene coeficientes de rfft y u es un arreglo flotante de fases.
    derivative vale 0 para posición, 1, 2 o 3 para sus derivadas. Cada
    derivación multiplica el armónico k por (2*pi*i*k). La parte real reúne
    los términos conjugados de la señal real. Esta implementación se usa
    con las curvas ya filtradas a 8, 16 o 24 armónicos: no es un evaluador
    genérico del término de Nyquist de cualquier señal sin filtrar.
    """
    # La componente constante sólo contribuye a la posición. Sus derivadas
    # son cero. Los parámetros u utilizados aquí son arreglos de números reales.
    result = np.full_like(u, c[0].real if derivative == 0 else 0.0)
    for k in range(1, len(c)):
        # Ignoramos coeficientes menores que 1e-9, que quedan como residuo
        # numérico luego de filtrar la serie. No es un umbral de error geométrico.
        if abs(c[k]) > 1e-09:
            result += 2 * np.real(
                c[k] * (2j * np.pi * k) ** derivative * np.exp(2j * np.pi * k * u)
            )
    return result


def dynamics(cxs, cys, tau, T):
    """Aplicar la ley temporal quíntica a la curva y obtener su cinemática.

    cxs y cys son coeficientes Fourier de X e Y. tau=t/T va de cero a uno
    y T es la duración en segundos. q(tau) recorre la curva con velocidad
    y aceleración nulas al inicio y al final.
    Devolvemos posición (N,2), rapidez, aceleración tangencial con signo,
    aceleración normal, módulo del jerk y módulo de la aceleración total.
    Las unidades son px, px/s, px/s² y px/s³. Las derivadas se calculan por
    regla de la cadena, no derivando numéricamente los cuadros del video.
    """
    # q(0)=0 y q(1)=1. Sus primeras dos derivadas se anulan en ambos
    # extremos: el recorrido parte y termina con velocidad y aceleración cero.
    q = 10 * tau**3 - 15 * tau**4 + 6 * tau**5
    # Como tau=t/T, cada derivada temporal agrega un factor 1/T.
    # Al aumentar T bajan velocidad, aceleración y jerk con potencias distintas.
    q1 = (30 * tau**2 - 60 * tau**3 + 30 * tau**4) / T
    q2 = (60 * tau - 180 * tau**2 + 120 * tau**3) / T**2
    q3 = (60 - 360 * tau + 360 * tau**2) / T**3
    rr = []
    vv = []
    aa = []
    jj = []
    for c in [cxs, cys]:
        # p1, p2 y p3 son derivadas respecto del parámetro geométrico q.
        # Para obtener derivadas temporales aplicamos la regla de la cadena.
        p1 = fourier_value(c, q, 1)
        p2 = fourier_value(c, q, 2)
        p3 = fourier_value(c, q, 3)
        rr.append(fourier_value(c, q))
        vv.append(p1 * q1)
        # Segunda derivada compuesta: r_qq*q_t² + r_q*q_tt.
        aa.append(p2 * q1**2 + p1 * q2)
        # Tercera derivada: r_qqq*q_t³ + 3*r_qq*q_t*q_tt + r_q*q_ttt.
        # El factor 3 es necesario; omitirlo cambia el jerk y la duración elegida.
        jj.append(p3 * q1**3 + 3 * p2 * q1 * q2 + p1 * q3)
    r = np.array(rr).T
    v = np.array(vv).T
    a = np.array(aa).T
    j = np.array(jj).T
    speed = np.linalg.norm(v, axis=1)
    norm_a = np.linalg.norm(a, axis=1)
    # La aceleración tangencial es la proyección de a sobre la dirección
    # de v. Puede ser negativa durante el frenado.
    at = np.divide(
        np.sum(v * a, axis=1), speed, out=np.zeros_like(speed), where=speed > 1e-10
    )
    # La aceleración normal mide el cambio de dirección. Evitamos dividir
    # por cero en los extremos en reposo. Allí también se anula a por construcción.
    an = np.divide(
        np.abs(v[:, 0] * a[:, 1] - v[:, 1] * a[:, 0]),
        speed,
        out=np.zeros_like(speed),
        where=speed > 1e-10,
    )
    return (r, speed, at, an, np.linalg.norm(j, axis=1), norm_a)


def main(solo_calculo=False, desde_video=False):
    """Ejecutar el cálculo R2 y, opcionalmente, sintetizar y medir los videos.

    solo_calculo=True termina después de guardar modelos y cinemática.
    desde_video=True reemplaza en memoria la medición de entrada por una
    nueva extracción; el CSV original conservado no se sobrescribe.
    Las salidas de esta ejecución van a resultados/version_2_r2 e imagenes/
    version_2_r2. La copia Resultados de referencia conserva los valores
    que respaldan el informe, para poder comparar sin perder esa referencia.
    """
    # Fijamos la semilla de OpenCV y cuatro hilos para repetir la configuración.
    # Esto ayuda a reproducir, pero distintas versiones o códecs pueden variar.
    cv2.setRNGSeed(42)
    cv2.setNumThreads(4)
    sat = cv2.imread(str(tp.MAP_PATH))
    registrar = None
    # La medición guardada es la base usada por el informe. Al leer nombres
    # de columnas no dependemos de recordar su posición en el CSV.
    d = np.genfromtxt(
        tp.DATA_DIR / "trayectoria_y_reconstrucciones.csv", delimiter=",", names=True
    )
    r = tp.TrackResult(
        d["time_s"],
        d["map_x_px"],
        d["map_y_px"],
        d["x_rel_px"],
        d["y_rel_cartesian_px"],
        d["z_relative"],
        d["rotation_deg"],
        d["valid_points"],
        d["inliers"],
        d["anchor_error_px"],
    )
    # Esta opción realiza una nueva medición del original. Los modelos de
    # esta corrida se calculan desde ella; no se reemplaza el CSV conservado.
    if desde_video:
        registrar = tp.MapRegistrar(cv2.cvtColor(sat, cv2.COLOR_BGR2GRAY))
        r = registrar.track_video(tp.VIDEO_PATH, 30)
    # xyz reúne X e Y del mapa y Z relativa. Elegimos los mismos índices
    # para las tres componentes, así comparamos modelos sobre idénticos nodos.
    t = r.time
    xyz = np.column_stack([r.map_x, r.map_y, r.z])
    nodes = tp.select_representative_nodes(t, r.map_x, r.map_y, 32)
    tn = t[nodes]
    # Tres modelos: un ajuste global de grado 9, Hermite de comparación
    # y spline natural. El spline es el local utilizado en la síntesis de R2.
    models = {
        "global": np.column_stack(
            [tp.global_chebyshev_fit(tn, y[nodes], t) for y in xyz.T]
        ),
        "hermite": np.column_stack(
            [tp.local_cubic_interpolation(tn, y[nodes], t) for y in xyz.T]
        ),
        "spline": np.column_stack([spline_natural(tn, y[nodes], t) for y in xyz.T]),
    }
    # Comprobación básica: el spline debe pasar por los nodos elegidos.
    # No esperamos esa propiedad del ajuste global de mínimos cuadrados.
    assert np.allclose(models["spline"][nodes], xyz[nodes], atol=1e-09)
    metrics = {}
    for label, pred in models.items():
        e = pred - xyz
        # Comparamos contra la medición en todos los cuadros. Informamos
        # XY y Z por separado y también el error en los nodos. No es error contra
        # una trayectoria física conocida con exactitud.
        metrics[label] = {
            "rmse_xy": float(np.sqrt(np.mean(np.sum(e[:, :2] ** 2, axis=1)))),
            "max_xy": float(np.max(np.linalg.norm(e[:, :2], axis=1))),
            "rmse_z": float(np.sqrt(np.mean(e[:, 2] ** 2))),
            "rmse_nodos_xy": float(np.sqrt(np.mean(np.sum(e[nodes, :2] ** 2, axis=1)))),
        }
    sensitivity = []
    # Sensibilidad a la cantidad de nodos: una mejora con más nodos
    # no implica automáticamente una mejor estimación de la trayectoria real.
    for n in [16, 24, 32, 48, 64]:
        ix = tp.select_representative_nodes(t, r.map_x, r.map_y, n)
        pred = np.column_stack([spline_natural(t[ix], y[ix], t) for y in xyz.T])
        sensitivity.append(
            {
                "n": len(ix),
                "rmse_xy": float(
                    np.sqrt(np.mean(np.sum((pred[:, :2] - xyz[:, :2]) ** 2, axis=1)))
                ),
                "rmse_z": float(np.sqrt(np.mean((pred[:, 2] - xyz[:, 2]) ** 2))),
            }
        )
    # Evaluamos el spline en 24 000 instantes y corregimos su falta de
    # cierre. Este cierre de posición no asegura suavidad periódica de derivadas.
    dense_t = np.linspace(t[0], t[-1], 24000)
    dx, dy = tp.close_curve(
        spline_natural(tn, r.map_x[nodes], dense_t),
        spline_natural(tn, r.map_y[nodes], dense_t),
        dense_t / t[-1],
    )
    # Los casos A y B recorren la misma geometría con arcos uniformes.
    # Su diferencia es Z variable en A y Z constante en B.
    cx, cy = tp.constant_speed_trajectory(dx, dy, len(t))
    arc = np.r_[0, np.cumsum(np.hypot(np.diff(dx), np.diff(dy)))]
    refinement = []
    # Control de refinamiento: repetimos la aproximación de arco con
    # cuatro tamaños de malla y comparamos longitud y posiciones resultantes.
    for n in [6000, 12000, 24000, 48000]:
        td = np.linspace(0, t[-1], n)
        xx, yy = tp.close_curve(
            spline_natural(tn, r.map_x[nodes], td),
            spline_natural(tn, r.map_y[nodes], td),
            td / t[-1],
        )
        xt, yt = tp.constant_speed_trajectory(xx, yy, len(t))
        sp = tp.segment_speed(xt, yt, t)
        refinement.append(
            {
                "n": n,
                "length": float(np.sum(np.hypot(np.diff(xx), np.diff(yy)))),
                "cv": float(np.std(sp) / np.mean(sp)),
                "max_difference_24000": float(np.max(np.hypot(xt - cx, yt - cy))),
            }
        )
    # Guardamos una referencia muestreada por arco para medir la desviación
    # del filtrado de Fourier a igual parámetro; no es distancia mínima entre curvas.
    uniform_x, uniform_y = tp.constant_speed_trajectory(dx, dy, len(dx))
    smooth = []
    # Comparamos 8, 16 y 24 armónicos. Más armónicos conservan detalle,
    # pero pueden exigir mayor duración por aceleración y jerk.
    for harmonics in [8, 16, 24]:
        fx, fy = tp.smooth_closed_curve(dx, dy, harmonics)
        ccx, ccy = (fourier_coeff(fx), fourier_coeff(fy))
        tt = np.linspace(0, 1, 30001)
        _, vs, ats, ans, js, _ = dynamics(ccx, ccy, tt, 1)
        # Con T=1 obtenemos máximos de referencia. Para cumplir cada límite
        # escalamos T: velocidad con T, aceleración con T² y jerk con T³.
        # El máximo de esos tiempos satisface simultáneamente las restricciones
        # en esta malla; no es una demostración de optimalidad continua global.
        duration = max(
            t[-1],
            np.max(vs) / 500,
            np.sqrt(np.max(abs(ats)) / 160),
            np.sqrt(np.max(ans) / 200),
            np.cbrt(np.max(js) / 120),
        )
        smooth.append(
            {
                "harmonics": harmonics,
                "max_deviation": float(
                    np.max(np.hypot(fx - uniform_x, fy - uniform_y))
                ),
                "rmse_deviation": float(
                    np.sqrt(np.mean((fx - uniform_x) ** 2 + (fy - uniform_y) ** 2))
                ),
                "minimum_sampled_duration": float(duration),
            }
        )
    # Usamos 16 armónicos: en esta comparación reduce la desviación de 8
    # y requiere menos tiempo que 24. El costo geométrico queda cuantificado.
    fx, fy = tp.smooth_closed_curve(dx, dy, 16)
    ccx, ccy = (fourier_coeff(fx), fourier_coeff(fy))
    # Agregamos un 2 % al tiempo muestreado y redondeamos hacia arriba
    # a un múltiplo de 1/30 s. En los datos del informe resulta T=110.5 s.
    duration = np.ceil(1.02 * smooth[1]["minimum_sampled_duration"] * 30) / 30
    # Incluimos t=0 y t=T. A 30 fps son 3316 muestras, porque 3315
    # intervalos separan esos dos extremos. Los casos A/B tienen 750 cuadros.
    rt = np.arange(round(duration * 30) + 1) / 30
    rr, vs, ats, ans, js, amag = dynamics(ccx, ccy, rt / duration, duration)
    # Una malla independiente de 120 001 instantes comprueba los máximos
    # con más resolución que los cuadros exportados al video.
    _, vcheck, atcheck, ancheck, jcheck, acheck = dynamics(
        ccx, ccy, np.linspace(0, 1, 120001), duration
    )
    # Límites del modelo en píxeles: rapidez 500 px/s, aceleración
    # tangencial 160 px/s², normal 200 px/s² y jerk 120 px/s³.
    # Sin calibración espacial no deben interpretarse como límites en metros.
    limits = {"speed": 500, "at": 160, "an": 200, "jerk": 120}
    maxima = {
        "speed": float(np.max(vcheck)),
        "at": float(np.max(abs(atcheck))),
        "an": float(np.max(ancheck)),
        "jerk": float(np.max(jcheck)),
        "a_total": float(np.max(acheck)),
    }
    # Exigimos límites, cierre de posición y reposo en los extremos.
    # El jerk terminal no tiene por qué ser cero al empalmar con un reposo externo.
    assert all((maxima[k] <= limits[k] for k in limits))
    assert np.allclose(rr[0], rr[-1], atol=1e-07)
    assert max(vs[0], vs[-1], amag[0], amag[-1]) < 1e-07
    za = models["spline"][:, 2]
    assert za.min() > 0.5 and za.max() < 1.6
    summary = {
        "modelos": metrics,
        "sensibilidad_nodos": sensitivity,
        "refinamiento_arco": refinement,
        "suavizado_fourier": smooth,
        "v0_arco": float(arc[-1] / t[-1]),
        "longitud_ab": float(arc[-1]),
        "tiempo_ab": float(t[-1]),
        "duracion_real": float(duration),
        "limites": limits,
        "maximos_reales_malla_densa": maxima,
        "cuadros_real": len(rt),
        "fuente_medicion": (
            "video original" if desde_video else "CSV original conservado"
        ),
        "nodos": nodes.tolist(),
        "versiones": {"OpenCV": cv2.__version__, "NumPy": np.__version__},
    }
    # NPZ conserva los arreglos numéricos; CSV permite inspeccionar
    # los modelos en una planilla; JSON reúne métricas y decisiones de cálculo.
    np.savez_compressed(
        DATA / "analisis.npz",
        time=t,
        xyz=xyz,
        nodes=nodes,
        **models,
        dense_x=dx,
        dense_y=dy,
        constant_x=cx,
        constant_y=cy,
        real_time=rt,
        real_x=rr[:, 0],
        real_y=rr[:, 1],
        real_speed=vs,
        real_at=ats,
        real_an=ans,
        real_jerk=js,
        real_a=amag,
        uniform_x=uniform_x,
        uniform_y=uniform_y,
        smooth_x=fx,
        smooth_y=fy,
    )
    table = np.column_stack(
        [
            t,
            xyz,
            models["global"],
            models["hermite"],
            models["spline"],
            np.isin(np.arange(len(t)), nodes).astype(int),
        ]
    )
    np.savetxt(
        DATA / "modelado.csv",
        table,
        delimiter=",",
        header="t_s,map_x_px,map_y_px,z,global_x,global_y,global_z,hermite_x,hermite_y,hermite_z,spline_x,spline_y,spline_z,nodo",
        comments="",
    )
    (DATA / "resumen.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    # Hasta aquí no se sintetizó ni se midió ningún video nuevo.
    if solo_calculo:
        return
    if registrar is None:
        registrar = tp.MapRegistrar(cv2.cvtColor(sat, cv2.COLOR_BGR2GRAY))
    validations = {}
    # A: recorrido uniforme por arco y Z del spline. B: mismo recorrido,
    # Z=1. Caso 4: geometría filtrada y ley temporal quíntica, también con Z=1.
    for tag, ts, x, y, z in [
        ("A", t, cx, cy, za),
        ("B", t, cx, cy, np.ones_like(t)),
        ("4", rt, rr[:, 0], rr[:, 1], np.ones_like(rt)),
    ]:
        path = MEDIA / f"vuelo_caso_{tag}.mp4"
        print("Renderizando " + tag, flush=True)
        tp.render_video(path, sat, x, y, z, 30, "Caso " + tag)
        # Validamos leyendo los píxeles del archivo que acabamos de crear.
        # La compresión del MP4 y el registro pueden introducir diferencias.
        print("Midiendo " + tag, flush=True)
        v = tp.validate_video(tag, path, ts, x, y, z, registrar)
        assert len(v.measured.time) == len(ts)
        intended = tp.segment_speed(x, y, ts)
        measured = tp.segment_speed(v.measured.map_x, v.measured.map_y, ts)
        # Guardamos tanto lo programado como lo medido para que las métricas
        # puedan recalcularse sin repetir el seguimiento visual completo.
        np.savez_compressed(
            DATA / f"validacion_{tag}.npz",
            time=ts,
            x=x,
            y=y,
            z=z,
            measured_x=v.measured.map_x,
            measured_y=v.measured.map_y,
            measured_z=v.measured.z,
            intended_speed=intended,
            measured_speed=measured,
        )
        np.savetxt(
            DATA / f"validacion_{tag}.csv",
            np.column_stack(
                [ts, x, y, z, v.measured.map_x, v.measured.map_y, v.measured.z]
            ),
            delimiter=",",
            header="t_s,x_programada_px,y_programada_px,z_programada,x_medida_px,y_medida_px,z_medida",
            comments="",
        )
        validations[tag] = {
            key: float(getattr(v, key))
            for key in [
                "position_rmse",
                "z_rmse",
                "intended_speed_mean",
                "intended_speed_cv",
                "measured_speed_mean",
                "measured_speed_cv",
            ]
        }
        validations[tag]["frames"] = len(ts)
        # Guardamos tras cada caso terminado. Si se interrumpe la ejecución,
        # el JSON puede contener sólo los casos completados: revisar sus claves.
        (DATA / "validaciones.json").write_text(
            json.dumps(validations, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(tag, validations[tag], flush=True)


# Este bloque sólo se ejecuta al abrir el archivo como programa.
# Importarlo desde el lanzador permite elegir el modo con argumentos claros.
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--solo-calculo", action="store_true")
    p.add_argument("--desde-video", action="store_true")
    a = p.parse_args()
    # Pasamos por el lanzador para exportar también el anexo y las figuras.
    # main sigue siendo la función numérica que usan las comprobaciones.
    import sys

    sys.path.insert(0, str(tp.ROOT))
    from ejecutar_tp4 import main as ejecutar_entrega

    opciones = ["calcular" if a.solo_calculo else "completo"]
    if a.desde_video:
        opciones.append("--desde-video")
    ejecutar_entrega(opciones)
