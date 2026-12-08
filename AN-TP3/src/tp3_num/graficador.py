"""Graficos opcionales para documentar el TP.

Este modulo pertenece al laboratorio experimental. Puede usar librerias externas
porque no forma parte del archivo entregable a la catedra.
"""

from pathlib import Path
from typing import List

from .comparador_metodos import ResultadoCaso


def matplotlib_disponible() -> bool:
    try:
        import matplotlib  # noqa: F401

        return True
    except Exception:
        return False


def generar_graficos(resultados: List[ResultadoCaso], destino: Path) -> List[Path]:
    """Genera graficos PNG si matplotlib esta disponible."""
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        return []

    destino.mkdir(parents=True, exist_ok=True)
    creados: List[Path] = []

    ids = [r.caso.id for r in resultados]
    costos = [r.costo_total for r in resultados]
    comunes = [r.comunes for r in resultados]
    derivadas = [r.derivadas for r in resultados]
    errores = [r.error_abs if r.error_abs is not None and r.error_abs > 0 else 1e-18 for r in resultados]

    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.bar(ids, costos, color="#0f766e")
    ax.set_title("Costo total estimado por funcion")
    ax.set_xlabel("Funcion de prueba")
    ax.set_ylabel("Puntos de costo")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    path = destino / "resumen_costos.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    creados.append(path)

    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.bar(ids, comunes, label="Llamadas comunes", color="#2563eb")
    ax.bar(ids, derivadas, bottom=comunes, label="Llamadas derivada", color="#d97706")
    ax.set_title("Cantidad de llamadas por tipo")
    ax.set_xlabel("Funcion de prueba")
    ax.set_ylabel("Cantidad de llamadas")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    path = destino / "llamadas_por_tipo.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    creados.append(path)

    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.semilogy(ids, errores, marker="o", color="#7c3aed")
    ax.axhline(1e-7, color="#b42318", linestyle="--", linewidth=1.3, label="limite 1e-7")
    ax.set_title("Error absoluto respecto de la raiz de referencia")
    ax.set_xlabel("Funcion de prueba")
    ax.set_ylabel("Error absoluto")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    path = destino / "errores_absolutos.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    creados.append(path)

    for r in resultados:
        iters = r.resultado_trace.iteraciones
        if not iters:
            continue

        ks = [it.k for it in iters]
        xs = [it.x_nuevo for it in iters]
        errs = [max(it.error_aprox, 1e-18) for it in iters]

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.5, 6.2), sharex=True)
        fig.suptitle(f"{r.caso.id} - Evolucion del metodo")
        ax1.plot(ks, xs, marker="o", markersize=3, color="#0f766e")
        ax1.axhline(r.caso.raiz_referencia, color="#64748b", linestyle="--", linewidth=1.1, label="raiz ref.")
        ax1.set_ylabel("x_k")
        ax1.legend()
        ax1.grid(alpha=0.25)

        ax2.semilogy(ks, errs, marker="o", markersize=3, color="#d97706")
        ax2.axhline(1e-12, color="#b42318", linestyle="--", linewidth=1.1, label="tol")
        ax2.set_xlabel("Iteracion")
        ax2.set_ylabel("|x_k - x_(k-1)|")
        ax2.legend()
        ax2.grid(alpha=0.25)

        fig.tight_layout()
        path = destino / f"convergencia_{r.caso.id.lower()}.png"
        fig.savefig(path, dpi=160)
        plt.close(fig)
        creados.append(path)

    return creados
