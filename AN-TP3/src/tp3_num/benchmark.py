"""Simulador local del sistema de costos descripto en el enunciado."""

from dataclasses import dataclass, field
from typing import Callable, Dict, List


@dataclass
class Llamada:
    indice: int
    x: float
    tipo: str
    y: float
    costo: int
    racha_tipo: str
    racha_largo: int


@dataclass
class FuncionConPeaje:
    """Envuelve una funcion real para contar llamadas y costos."""

    funcion: Callable[[float], float]
    historial: List[Llamada] = field(default_factory=list)
    costo_total: int = 0
    comunes: int = 0
    derivadas: int = 0
    _ultimo_tipo: str = ""
    _racha: int = 0

    def __call__(self, x: float, tipo: str = "comun") -> float:
        if tipo not in ("comun", "derivada"):
            tipo = "comun"

        if tipo == self._ultimo_tipo:
            self._racha += 1
        else:
            self._ultimo_tipo = tipo
            self._racha = 1

        if tipo == "comun":
            self.comunes += 1
            costo = 4 if self._racha > 4 else 1
        else:
            self.derivadas += 1
            costo = 4 if self._racha > 4 else 2

        y = self.funcion(x)
        self.costo_total += costo
        self.historial.append(
            Llamada(
                indice=len(self.historial) + 1,
                x=x,
                tipo=tipo,
                y=y,
                costo=costo,
                racha_tipo=tipo,
                racha_largo=self._racha,
            )
        )
        return y


def clasificar_resultado(raiz: float, raiz_referencia: float, hubo_excepcion: bool, convergio: bool) -> Dict[str, object]:
    """Clasifica el resultado segun las multas del TP."""
    if hubo_excepcion or not convergio:
        return {"estado": "colapso", "multa": 1500, "error_abs": None}

    error_abs = abs(raiz - raiz_referencia)
    if error_abs <= 1e-7:
        return {"estado": "exitosa", "multa": 0, "error_abs": error_abs}

    return {"estado": "raiz incorrecta", "multa": 1000, "error_abs": error_abs}
