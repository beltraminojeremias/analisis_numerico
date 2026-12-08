"""Ejecucion comparativa de metodos y casos de prueba."""

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List

from .benchmark import FuncionConPeaje, clasificar_resultado
from .funciones_prueba import CasoPrueba
from .metodo_trace import ResultadoMetodo, encontrar_raiz_trace


@dataclass
class ResultadoCaso:
    caso: CasoPrueba
    raiz: float
    convergio: bool
    estado: str
    error_abs: float | None
    costo_llamadas: int
    multa: int
    costo_total: int
    comunes: int
    derivadas: int
    mensaje: str
    resultado_trace: ResultadoMetodo
    peaje: FuncionConPeaje


def cargar_metodo_entregable() -> Callable:
    """Carga ``metodo.py`` desde la raiz del proyecto experimental."""
    ruta = Path(__file__).resolve().parents[2] / "metodo.py"
    spec = importlib.util.spec_from_file_location("metodo_entregable", ruta)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"No se pudo cargar {ruta}")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo.encontrar_raiz


def ejecutar_caso(caso: CasoPrueba, tol: float = 1e-12, usar_trace: bool = True) -> ResultadoCaso:
    """Ejecuta un caso con peaje y clasificacion local."""
    peaje = FuncionConPeaje(caso.funcion)

    if usar_trace:
        resultado_trace = encontrar_raiz_trace(peaje, caso.a, caso.b, tol)
        raiz = resultado_trace.raiz
        convergio = resultado_trace.convergio
        mensaje = resultado_trace.mensaje
    else:
        metodo = cargar_metodo_entregable()
        try:
            raiz = metodo(peaje, caso.a, caso.b, tol)
            convergio = True
            mensaje = "Ejecucion sin traza."
            resultado_trace = ResultadoMetodo(raiz, True, [], mensaje)
        except Exception as exc:
            raiz = (caso.a + caso.b) / 2.0
            convergio = False
            mensaje = f"Excepcion no controlada: {exc}"
            resultado_trace = ResultadoMetodo(raiz, False, [], mensaje)

    clasificacion = clasificar_resultado(raiz, caso.raiz_referencia, False, convergio)
    costo_total = peaje.costo_total + int(clasificacion["multa"])

    return ResultadoCaso(
        caso=caso,
        raiz=raiz,
        convergio=convergio,
        estado=str(clasificacion["estado"]),
        error_abs=clasificacion["error_abs"],
        costo_llamadas=peaje.costo_total,
        multa=int(clasificacion["multa"]),
        costo_total=costo_total,
        comunes=peaje.comunes,
        derivadas=peaje.derivadas,
        mensaje=mensaje,
        resultado_trace=resultado_trace,
        peaje=peaje,
    )


def ejecutar_suite(casos: List[CasoPrueba], tol: float = 1e-12) -> List[ResultadoCaso]:
    return [ejecutar_caso(caso, tol=tol, usar_trace=True) for caso in casos]


def resumen_global(resultados: List[ResultadoCaso]) -> dict:
    exitosas = sum(1 for r in resultados if r.estado == "exitosa")
    return {
        "casos": len(resultados),
        "exitosas": exitosas,
        "fallidas": len(resultados) - exitosas,
        "costo_llamadas": sum(r.costo_llamadas for r in resultados),
        "multas": sum(r.multa for r in resultados),
        "costo_total": sum(r.costo_total for r in resultados),
        "comunes": sum(r.comunes for r in resultados),
        "derivadas": sum(r.derivadas for r in resultados),
    }
