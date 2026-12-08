"""Version instrumentada del metodo hibrido.

Replica la logica de ``metodo.py`` y agrega registro de iteraciones para el
reporte. Esta version no es el archivo de entrega.
"""

import math
from dataclasses import dataclass, field
from typing import Callable, List, Optional


@dataclass
class Iteracion:
    k: int
    metodo: str
    a: float
    b: float
    x_anterior: float
    x_nuevo: float
    fx_nuevo: float
    error_aprox: float
    ancho_intervalo: float
    alerta: str


@dataclass
class ResultadoMetodo:
    raiz: float
    convergio: bool
    iteraciones: List[Iteracion] = field(default_factory=list)
    mensaje: str = ""


def encontrar_raiz_trace(f: Callable[[float, str], float], a: float, b: float, tol: float) -> ResultadoMetodo:
    max_iter = 150
    iteraciones: List[Iteracion] = []

    def finito(x: float) -> bool:
        return isinstance(x, (int, float)) and math.isfinite(x)

    def derivada_numerica(x: float, fx: float, izq: float, der: float) -> Optional[float]:
        h = 1e-6 * (1.0 + abs(x))
        if x + h < der:
            return (f(x + h, tipo="derivada") - fx) / h
        if x - h > izq:
            return (fx - f(x - h, tipo="derivada")) / h
        return None

    def agregar(k, metodo, izq, der, x_prev, x_new, fx_new, alerta):
        iteraciones.append(
            Iteracion(
                k=k,
                metodo=metodo,
                a=izq,
                b=der,
                x_anterior=x_prev,
                x_nuevo=x_new,
                fx_nuevo=fx_new,
                error_aprox=abs(x_new - x_prev),
                ancho_intervalo=abs(der - izq),
                alerta=alerta,
            )
        )

    if not (tol > 0.0) or not (b > a):
        return ResultadoMetodo((a + b) / 2.0, False, iteraciones, "Parametros invalidos.")

    try:
        fa = f(a, tipo="comun")
        if fa == 0.0:
            return ResultadoMetodo(a, True, iteraciones, "Raiz exacta en extremo izquierdo.")

        fb = f(b, tipo="comun")
        if fb == 0.0:
            return ResultadoMetodo(b, True, iteraciones, "Raiz exacta en extremo derecho.")

        x = (a + b) / 2.0
        fx = f(x, tipo="comun")
        if fx == 0.0:
            agregar(1, "Punto medio", a, b, x, x, fx, "Raiz exacta en punto medio")
            return ResultadoMetodo(x, True, iteraciones, "Raiz exacta en punto medio.")

        if fa * fb > 0.0:
            return _minimizar_valor_absoluto(f, a, b, x, tol, max_iter, iteraciones)

        if fa * fx < 0.0:
            b = x
            fb = fx
        else:
            a = x
            fa = fx

        x_anterior = x
        x = (a + b) / 2.0

        for k in range(1, max_iter + 1):
            fx = f(x, tipo="comun")
            if fx == 0.0:
                agregar(k, "Evaluacion directa", a, b, x_anterior, x, fx, "Raiz exacta")
                return ResultadoMetodo(x, True, iteraciones, "Raiz exacta.")

            dfx = derivada_numerica(x, fx, a, b)

            if fa * fx < 0.0:
                b = x
                fb = fx
            else:
                a = x
                fa = fx

            ancho = b - a
            paso = abs(x - x_anterior)
            error_x_estimado = float("inf")
            if dfx is not None and finito(dfx) and abs(dfx) > 1e-300:
                error_x_estimado = abs(fx / dfx)

            if (paso <= tol or ancho <= tol) and (ancho <= 1e-7 or error_x_estimado <= 1e-7):
                agregar(k, "Cierre validado", a, b, x_anterior, x, fx, "Criterio de parada sin falso positivo")
                return ResultadoMetodo(x, True, iteraciones, "Convergencia validada.")

            candidato = None
            metodo = "Biseccion"
            alerta = "Paso de seguridad"

            if dfx is not None and finito(dfx) and abs(dfx) >= 1e-3:
                x_newton = x - fx / dfx
                if a < x_newton < b:
                    candidato = x_newton
                    metodo = "Newton controlado"
                    alerta = "Paso abierto aceptado"

            if candidato is None:
                denom = fb - fa
                if denom != 0.0:
                    x_rf = a - fa * (b - a) / denom
                    desbalance = max(abs(fa), abs(fb)) / max(min(abs(fa), abs(fb)), 1e-300)
                    pegado_al_borde = min(x_rf - a, b - x_rf) < 0.25 * ancho
                    arrastre_extremo = ancho > 1000.0 and desbalance > 1e4 and pegado_al_borde
                    if a < x_rf < b and not arrastre_extremo:
                        candidato = x_rf
                        metodo = "Regula-Falsi"
                        alerta = "Interpolacion aceptada"
                    elif arrastre_extremo:
                        alerta = "Reestabilizacion por arrastre de extremo"

            if candidato is None or not (a < candidato < b) or not finito(candidato):
                candidato = (a + b) / 2.0
                metodo = "Biseccion"

            if abs(candidato - x) <= tol and ancho > 1e-7:
                candidato = (a + b) / 2.0
                metodo = "Biseccion"
                alerta = "Evita falso estancamiento"

            agregar(k, metodo, a, b, x_anterior, x, fx, alerta)
            x_anterior = x
            x = candidato

        return ResultadoMetodo((a + b) / 2.0, False, iteraciones, "Se alcanzo max_iter.")
    except Exception as exc:
        return ResultadoMetodo((a + b) / 2.0, False, iteraciones, f"Excepcion controlada: {exc}")


def _minimizar_valor_absoluto(f, a, b, x_anterior, tol, max_iter, iteraciones):
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = b - gr * (b - a)
    d = a + gr * (b - a)
    fc = abs(f(c, tipo="comun"))
    fd = abs(f(d, tipo="comun"))

    for k in range(1, max_iter - 1):
        if fc <= fd:
            b = d
            d = c
            fd = fc
            c = b - gr * (b - a)
            fc = abs(f(c, tipo="comun"))
            nuevo = c
            f_nuevo = fc
        else:
            a = c
            c = d
            fc = fd
            d = a + gr * (b - a)
            fd = abs(f(d, tipo="comun"))
            nuevo = d
            f_nuevo = fd

        iteraciones.append(
            Iteracion(
                k=k,
                metodo="Minimizacion de |f|",
                a=a,
                b=b,
                x_anterior=x_anterior,
                x_nuevo=nuevo,
                fx_nuevo=f_nuevo,
                error_aprox=abs(nuevo - x_anterior),
                ancho_intervalo=abs(b - a),
                alerta="Raiz sin cambio de signo",
            )
        )
        if abs(nuevo - x_anterior) <= tol:
            mejor = c if fc <= fd else d
            return ResultadoMetodo(mejor, True, iteraciones, "Convergencia por minimizacion de |f|.")
        x_anterior = nuevo

    mejor = c if fc <= fd else d
    return ResultadoMetodo(mejor, False, iteraciones, "Minimizacion sin convergencia formal.")
