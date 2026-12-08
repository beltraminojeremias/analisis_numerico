"""Este archivo es autocontenido: no imprime, no genera graficos y no depende del
laboratorio experimental. La unica funcion publica conserva la firma pedida por
el enunciado.
"""

import math


def encontrar_raiz(f, a, b, tol):
    """Devuelve una aproximacion de la raiz de f en el intervalo [a, b]."""
    max_iter = 150

    def finito(x):
        return isinstance(x, (int, float)) and math.isfinite(x)

    def comun(x):
        return f(x, tipo="comun")

    def derivada(x):
        return f(x, tipo="derivada")

    def derivada_numerica(x, fx, izq, der):
        h = 1e-6 * (1.0 + abs(x))
        if x + h < der:
            return (derivada(x + h) - fx) / h
        if x - h > izq:
            return (fx - derivada(x - h)) / h
        return None

    def minimo_valor_absoluto(izq, der, x_anterior):
        """Respaldo para raices sin cambio de signo."""
        gr = (math.sqrt(5.0) - 1.0) / 2.0
        c = der - gr * (der - izq)
        d = izq + gr * (der - izq)
        fc = abs(comun(c))
        fd = abs(comun(d))

        for _ in range(max_iter - 2):
            if fc <= fd:
                der = d
                d = c
                fd = fc
                c = der - gr * (der - izq)
                fc = abs(comun(c))
                nuevo = c
            else:
                izq = c
                c = d
                fc = fd
                d = izq + gr * (der - izq)
                fd = abs(comun(d))
                nuevo = d

            if abs(nuevo - x_anterior) <= tol:
                return c if fc <= fd else d
            x_anterior = nuevo

        return c if fc <= fd else d

    if not (tol > 0.0) or not (b > a):
        return (a + b) / 2.0

    try:
        fa = comun(a)
        if fa == 0.0:
            return a
        fb = comun(b)
        if fb == 0.0:
            return b

        x = (a + b) / 2.0
        fx = comun(x)
        if fx == 0.0:
            return x

        if fa * fb > 0.0:
            return minimo_valor_absoluto(a, b, x)

        if fa * fx < 0.0:
            b = x
            fb = fx
        else:
            a = x
            fa = fx

        x_anterior = x
        x = (a + b) / 2.0

        for _ in range(max_iter):
            fx = comun(x)
            if fx == 0.0:
                return x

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
                return x

            candidato = None

            if dfx is not None and finito(dfx) and abs(dfx) >= 1e-3:
                x_newton = x - fx / dfx
                if a < x_newton < b:
                    candidato = x_newton

            if candidato is None:
                denom = fb - fa
                if denom != 0.0:
                    x_rf = a - fa * (b - a) / denom
                    desbalance = max(abs(fa), abs(fb)) / max(min(abs(fa), abs(fb)), 1e-300)
                    pegado_al_borde = min(x_rf - a, b - x_rf) < 0.25 * ancho
                    arrastre_extremo = ancho > 1000.0 and desbalance > 1e4 and pegado_al_borde
                    if a < x_rf < b and not arrastre_extremo:
                        candidato = x_rf

            if candidato is None or not (a < candidato < b) or not finito(candidato):
                candidato = (a + b) / 2.0

            if abs(candidato - x) <= tol and ancho > 1e-7:
                candidato = (a + b) / 2.0

            x_anterior = x
            x = candidato

        return (a + b) / 2.0
    except Exception:
        return (a + b) / 2.0
