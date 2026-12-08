"""Construcción del spline cúbico natural utilizado por R2.

Conservamos el nombre del módulo porque aparece en el código y en la guía.
Aquí se entrega la función que usa R2. El programa auxiliar de comparación
histórica no se necesita para reproducir la versión actual.

Un spline une polinomios cúbicos por tramos. Pedimos que coincidan el valor,
la primera derivada y la segunda derivada a ambos lados de cada nodo interior.
Las dos condiciones que faltan son las naturales: segunda derivada nula en
los extremos. No significa que la pendiente sea cero en esos extremos.
"""

import numpy as np


def spline_natural(t, y, x):
    """Resolver y evaluar un spline cúbico natural para una componente.

    t: tiempos nodales estrictamente crecientes, de longitud n >= 2.
    y: valores de la componente en esos tiempos, también de longitud n.
    x: instantes de evaluación, normalmente dentro del intervalo de t.
    Devuelve los valores del spline con la misma forma que x.

    Las incógnitas M son las segundas derivadas en los nodos. Construimos
    un sistema tridiagonal, aunque lo almacenamos como matriz densa porque
    en el TP usamos pocos nodos. np.linalg.solve resuelve A*M=b sin formar
    la inversa. Las filas primera y última fijan M[0]=M[-1]=0.
    La selección de tramos incluye el extremo final en el último tramo;
    fuera del intervalo se prolongaría el primer o último polinomio.
    """
    # h guarda las duraciones de cada tramo. A es la matriz del sistema
    # y b su término independiente. No confundamos esta A con el video caso A.
    h = np.diff(t)
    n = len(t)
    A = np.zeros((n, n))
    b = np.zeros(n)
    # Las filas extremas quedan como M0=0 y M_(n-1)=0: condiciones naturales.
    A[0, 0] = A[-1, -1] = 1
    # Cada fila interior relaciona tres segundas derivadas vecinas.
    # El lado derecho compara las pendientes secantes de los tramos contiguos.
    for i in range(1, n - 1):
        A[i, i - 1] = h[i - 1]
        A[i, i] = 2 * (h[i - 1] + h[i])
        A[i, i + 1] = h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    # Resolvemos el sistema completo. Con 32 nodos, una matriz densa
    # es pequeña y permite ver la construcción directamente.
    M = np.linalg.solve(A, b)
    # Ubicamos cada instante en su tramo. side="right" asigna un nodo
    # interior al tramo que empieza allí; el valor coincide por continuidad.
    k = np.clip(np.searchsorted(t, x, side="right") - 1, 0, n - 2)
    # a y c son pesos lineales que suman uno; el término cúbico corrige
    # la recta para satisfacer las segundas derivadas nodales.
    a = (t[k + 1] - x) / h[k]
    c = (x - t[k]) / h[k]
    return (
        a * y[k]
        + c * y[k + 1]
        + ((a**3 - a) * M[k] + (c**3 - c) * M[k + 1]) * h[k] ** 2 / 6
    )
