"""Funciones de prueba del enunciado del TP3.

Las funciones se definen como funciones matematicas simples, sin parametro
``tipo``. El modulo ``benchmark`` las envuelve para simular la caja negra de la
catedra, que si recibe ``f(x, tipo="comun")`` o ``f(x, tipo="derivada")``.
"""

import math
from dataclasses import dataclass
from typing import Callable, List


FuncionReal = Callable[[float], float]


@dataclass(frozen=True)
class CasoPrueba:
    id: str
    descripcion: str
    funcion: FuncionReal
    a: float
    b: float
    raiz_referencia: float
    observacion: str = ""


def _f12(x: float) -> float:
    return math.copysign(abs(x - 2.0) ** (1.0 / 3.0), x - 2.0)


CASOS: List[CasoPrueba] = [
    CasoPrueba("F1", "Raiz multiple par", lambda x: ((x - 1.5) ** 4) * math.log(x**2 + 1.0), 1.0, 2.0, 1.5),
    CasoPrueba("F2", "Raiz multiple impar", lambda x: (x - 0.75) ** 7, 0.0, 1.0, 0.75),
    CasoPrueba("F3", "Potencia alta", lambda x: (x**11) - 1e-4, 0.0, 1.0, 0.4328761281083059),
    CasoPrueba("F4", "Funcion oscilatoria", lambda x: math.sin(1.0 / (x + 0.1)) - 0.1, 0.1, 0.4, 0.22879322146006323),
    CasoPrueba("F5", "Tangente", lambda x: math.tan(x) - x - 1.0, 1.0, 1.5, 1.132267725272885),
    CasoPrueba("F6", "Seno hiperbolico", lambda x: math.sinh(5.0 * x) - 100.0, 0.5, 2.0, 1.0596684731221198),
    CasoPrueba("F7", "Exponencial decreciente", lambda x: math.exp(-10.0 * x) - 1e-5, 0.0, 2.0, 1.151292546497023),
    CasoPrueba("F8", "Logaritmo cerca del borde", lambda x: math.log(x - 2.0 + 1e-15) + 5.0, 2.0, 3.0, 2.006737946999086),
    CasoPrueba("F9", "Cuadratica desplazada al cuadrado", lambda x: (x**2 - 1.2) ** 2 - 0.1, 1.0, 1.5, 1.231352007354856),
    CasoPrueba("F10", "Producto polinomico", lambda x: math.prod([x - k for k in range(1, 6)]) - 0.01, 4.5, 5.2, 5.000416305498373),
    CasoPrueba("F11", "Exponencial menos coseno", lambda x: math.exp(x) - math.cos(x) - 10.0, 2.0, 3.5, 2.238653829834665),
    CasoPrueba("F12", "Raiz cubica", _f12, 1.0, 4.0, 2.0),
    CasoPrueba("F13", "Racional", lambda x: x / (x**2 + 1.0) - 0.45, 0.4, 0.8, 0.6267890062732586),
    CasoPrueba("F14", "Polinomio de quinto grado", lambda x: x**5 - 5.0 * x**3 + 4.0 * x - 0.5, 1.8, 2.3, 2.019989186474693),
    CasoPrueba("F15", "Exponencial amortiguada oscilatoria", lambda x: math.exp(-x) * math.sin(2.0 * math.pi * x) - 1e-3, 0.2, 0.6, 0.499737666569026),
    CasoPrueba(
        "F16",
        "Arcotangente desplazada",
        lambda x: math.atan(x - 1250.45) - 0.1,
        -10000.0,
        10000.0,
        1250.5503346720855,
        "Se usa el intervalo de Funciones_Prueba.txt; el PDF muestra [-1000, 1000], que no contiene la raiz.",
    ),
    CasoPrueba("F17", "Saturacion racional con intervalo grande", lambda x: x / (1.0 + abs(x)) - 0.9999, -200000.0, 200000.0, 9999.0),
]


def obtener_casos() -> List[CasoPrueba]:
    """Devuelve una copia superficial de la lista de casos."""
    return list(CASOS)
