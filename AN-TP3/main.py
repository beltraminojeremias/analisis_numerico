
from pathlib import Path

from src.tp3_num.comparador_metodos import ejecutar_suite, resumen_global
from src.tp3_num.exportador import exportar_resultados
from src.tp3_num.funciones_prueba import obtener_casos
from src.tp3_num.graficador import generar_graficos
from src.tp3_num.visualizador import generar_reporte


def main() -> None:
    tol = 1e-12
    casos = obtener_casos()
    resultados = ejecutar_suite(casos, tol=tol)
    resumen = resumen_global(resultados)

    print("TP3 Analisis Numerico - ejecucion experimental")
    print(f"Casos: {resumen['casos']}")
    print(f"Exitosas: {resumen['exitosas']}")
    print(f"Fallidas: {resumen['fallidas']}")
    print(f"Costo llamadas: {resumen['costo_llamadas']}")
    print(f"Multas: {resumen['multas']}")
    print(f"Costo total: {resumen['costo_total']}")
    print()

    for r in resultados:
        error = "-" if r.error_abs is None else f"{r.error_abs:.3e}"
        print(
            f"{r.caso.id:>3} | {r.estado:<15} | raiz={r.raiz:.14g} | "
            f"error={error:<10} | costo={r.costo_total}"
        )

    datos = exportar_resultados(resultados, Path("resultados/datos"))
    graficos = generar_graficos(resultados, Path("resultados/graficos"))
    reporte = generar_reporte(resultados, Path("resultados/reportes/reporte_tp3.html"))
    print()
    print(f"Datos exportados: {len(datos)} archivo(s)")
    print(f"Graficos generados: {len(graficos)} archivo(s)")
    print(f"Reporte generado: {reporte}")


if __name__ == "__main__":
    main()
