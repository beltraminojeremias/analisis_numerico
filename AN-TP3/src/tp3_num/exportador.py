"""Exportacion de datos para el informe."""

import csv
from pathlib import Path
from typing import List

from .comparador_metodos import ResultadoCaso


def exportar_resultados(resultados: List[ResultadoCaso], destino: Path) -> List[Path]:
    destino.mkdir(parents=True, exist_ok=True)
    creados: List[Path] = []

    resumen_path = destino / "resumen_resultados.csv"
    with resumen_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "funcion",
                "descripcion",
                "a",
                "b",
                "raiz_estimada",
                "raiz_referencia",
                "error_abs",
                "estado",
                "comunes",
                "derivadas",
                "costo_llamadas",
                "multa",
                "costo_total",
            ]
        )
        for r in resultados:
            writer.writerow(
                [
                    r.caso.id,
                    r.caso.descripcion,
                    r.caso.a,
                    r.caso.b,
                    r.raiz,
                    r.caso.raiz_referencia,
                    r.error_abs,
                    r.estado,
                    r.comunes,
                    r.derivadas,
                    r.costo_llamadas,
                    r.multa,
                    r.costo_total,
                ]
            )
    creados.append(resumen_path)

    iter_path = destino / "iteraciones_detalle.csv"
    with iter_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "funcion",
                "k",
                "metodo",
                "a",
                "b",
                "x_anterior",
                "x_nuevo",
                "fx_nuevo",
                "error_aprox",
                "ancho_intervalo",
                "alerta",
            ]
        )
        for r in resultados:
            for it in r.resultado_trace.iteraciones:
                writer.writerow(
                    [
                        r.caso.id,
                        it.k,
                        it.metodo,
                        it.a,
                        it.b,
                        it.x_anterior,
                        it.x_nuevo,
                        it.fx_nuevo,
                        it.error_aprox,
                        it.ancho_intervalo,
                        it.alerta,
                    ]
                )
    creados.append(iter_path)

    return creados
