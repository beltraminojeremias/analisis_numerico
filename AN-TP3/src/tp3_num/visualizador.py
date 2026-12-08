"""Generacion de reportes HTML autocontenidos."""

from html import escape
import os
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

from .comparador_metodos import ResultadoCaso, resumen_global


def _fmt(x, digits=6):
    if x is None:
        return "-"
    if isinstance(x, float):
        return f"{x:.{digits}g}"
    return str(x)


def _polyline(points: Sequence[Tuple[float, float]], w: int, h: int, pad: int) -> str:
    if not points:
        return ""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if xmax == xmin:
        xmax = xmin + 1.0
    if ymax == ymin:
        ymax = ymin + 1.0

    coords = []
    for x, y in points:
        px = pad + (x - xmin) * (w - 2 * pad) / (xmax - xmin)
        py = h - pad - (y - ymin) * (h - 2 * pad) / (ymax - ymin)
        coords.append(f"{px:.1f},{py:.1f}")
    return " ".join(coords)


def _svg_iteraciones(resultado: ResultadoCaso) -> str:
    iters = resultado.resultado_trace.iteraciones
    if not iters:
        return "<p class='muted'>Sin iteraciones registradas.</p>"

    w, h, pad = 760, 220, 28
    puntos_x = [(it.k, it.x_nuevo) for it in iters]
    puntos_err = [(it.k, max(it.error_aprox, 1e-18)) for it in iters]
    linea_x = _polyline(puntos_x, w, h, pad)
    linea_err = _polyline(puntos_err, w, h, pad)

    return f"""
    <svg viewBox="0 0 {w} {h}" class="chart" role="img" aria-label="Evolucion de aproximaciones">
      <rect x="0" y="0" width="{w}" height="{h}" rx="6" class="chart-bg" />
      <line x1="{pad}" y1="{h-pad}" x2="{w-pad}" y2="{h-pad}" class="axis" />
      <line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h-pad}" class="axis" />
      <polyline points="{linea_x}" class="line-main" />
      <polyline points="{linea_err}" class="line-soft" />
    </svg>
    <p class="legend"><span class="main-dot"></span>x_k <span class="soft-dot"></span>error aproximado reescalado</p>
    """


def _tabla_iteraciones(resultado: ResultadoCaso, limite: int = 18) -> str:
    filas = []
    for it in resultado.resultado_trace.iteraciones[:limite]:
        filas.append(
            "<tr>"
            f"<td>{it.k}</td>"
            f"<td>{escape(it.metodo)}</td>"
            f"<td>{_fmt(it.a)}</td>"
            f"<td>{_fmt(it.b)}</td>"
            f"<td>{_fmt(it.x_nuevo, 12)}</td>"
            f"<td>{_fmt(it.fx_nuevo, 4)}</td>"
            f"<td>{_fmt(it.error_aprox, 4)}</td>"
            f"<td>{escape(it.alerta)}</td>"
            "</tr>"
        )
    if not filas:
        return "<p class='muted'>No hay iteraciones para mostrar.</p>"
    extra = ""
    if len(resultado.resultado_trace.iteraciones) > limite:
        extra = f"<p class='muted'>Se muestran {limite} de {len(resultado.resultado_trace.iteraciones)} iteraciones.</p>"
    return (
        "<table><thead><tr><th>k</th><th>Metodo</th><th>a</th><th>b</th><th>x nuevo</th>"
        "<th>f(x)</th><th>Error aprox.</th><th>Alerta</th></tr></thead><tbody>"
        + "".join(filas)
        + "</tbody></table>"
        + extra
    )


def generar_reporte(resultados: List[ResultadoCaso], destino: Path) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    resumen = resumen_global(resultados)

    filas_resumen = []
    for r in resultados:
        clase = "ok" if r.estado == "exitosa" else "bad"
        filas_resumen.append(
            f"<tr class='{clase}'>"
            f"<td>{r.caso.id}</td>"
            f"<td>{escape(r.caso.descripcion)}</td>"
            f"<td>{_fmt(r.raiz, 14)}</td>"
            f"<td>{_fmt(r.error_abs, 4)}</td>"
            f"<td>{r.comunes}</td>"
            f"<td>{r.derivadas}</td>"
            f"<td>{r.costo_llamadas}</td>"
            f"<td>{r.multa}</td>"
            f"<td>{escape(r.estado)}</td>"
            "</tr>"
        )

    graficos_dir = destino.parent.parent / "graficos"
    graficos_globales = [
        ("Costo total por funcion", graficos_dir / "resumen_costos.png"),
        ("Llamadas por tipo", graficos_dir / "llamadas_por_tipo.png"),
        ("Errores absolutos", graficos_dir / "errores_absolutos.png"),
    ]
    bloque_graficos = []
    for titulo, ruta in graficos_globales:
        if ruta.exists():
            rel = Path(os.path.relpath(ruta, destino.parent)).as_posix()
            bloque_graficos.append(
                f"<figure><img src='{escape(rel)}' alt='{escape(titulo)}'><figcaption>{escape(titulo)}</figcaption></figure>"
            )

    bloques = []
    for r in resultados:
        obs = f"<p class='note'>{escape(r.caso.observacion)}</p>" if r.caso.observacion else ""
        grafico_convergencia = graficos_dir / f"convergencia_{r.caso.id.lower()}.png"
        bloque_convergencia = ""
        if grafico_convergencia.exists():
            rel = Path(os.path.relpath(grafico_convergencia, destino.parent)).as_posix()
            bloque_convergencia = (
                f"<figure><img src='{escape(rel)}' alt='Convergencia {r.caso.id}'>"
                f"<figcaption>Convergencia y error aproximado para {r.caso.id}</figcaption></figure>"
            )
        bloques.append(
            f"""
            <section class="case">
              <h2>{r.caso.id} - {escape(r.caso.descripcion)}</h2>
              {obs}
              <div class="metrics">
                <span>Raiz estimada: <strong>{_fmt(r.raiz, 14)}</strong></span>
                <span>Error abs.: <strong>{_fmt(r.error_abs, 4)}</strong></span>
                <span>Costo: <strong>{r.costo_total}</strong></span>
                <span>Estado: <strong>{escape(r.estado)}</strong></span>
              </div>
              {bloque_convergencia}
              {_svg_iteraciones(r)}
              {_tabla_iteraciones(r)}
            </section>
            """
        )

    html = f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>TP3 Analisis Numerico - Reporte experimental</title>
  <style>
    :root {{
      --ink: #202124;
      --muted: #5f6368;
      --line: #d7dce2;
      --bg: #f7f8fa;
      --panel: #ffffff;
      --accent: #0f766e;
      --accent-soft: #64748b;
      --bad: #b42318;
      --ok-bg: #eefbf5;
      --bad-bg: #fff1f0;
    }}
    body {{
      margin: 0;
      color: var(--ink);
      background: var(--bg);
      font-family: Arial, Helvetica, sans-serif;
      line-height: 1.45;
    }}
    header {{
      padding: 28px 32px 18px;
      background: #ffffff;
      border-bottom: 1px solid var(--line);
    }}
    main {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 24px 18px 48px;
    }}
    h1, h2 {{
      margin: 0 0 10px;
      letter-spacing: 0;
    }}
    h1 {{
      font-size: 28px;
    }}
    h2 {{
      font-size: 20px;
    }}
    .lead, .muted, .legend {{
      color: var(--muted);
    }}
    .summary {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 10px;
      margin: 18px 0 24px;
    }}
    .metric, .case {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
    }}
    .metric {{
      padding: 14px;
    }}
    .metric strong {{
      display: block;
      font-size: 22px;
      margin-top: 4px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 12px 0 4px;
      background: white;
      font-size: 13px;
    }}
    th, td {{
      border-bottom: 1px solid var(--line);
      padding: 8px 9px;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: #eef2f6;
      font-weight: 700;
    }}
    tr.ok td:first-child {{
      border-left: 4px solid var(--accent);
    }}
    tr.bad {{
      background: var(--bad-bg);
    }}
    tr.bad td:first-child {{
      border-left: 4px solid var(--bad);
    }}
    .case {{
      padding: 18px;
      margin-top: 18px;
    }}
    figure {{
      margin: 14px 0;
    }}
    figure img {{
      display: block;
      max-width: 100%;
      height: auto;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
    }}
    figcaption {{
      color: var(--muted);
      font-size: 13px;
      margin-top: 6px;
    }}
    .metrics {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px 18px;
      margin: 10px 0;
      color: var(--muted);
    }}
    .metrics strong {{
      color: var(--ink);
    }}
    .chart {{
      width: 100%;
      max-height: 260px;
      margin-top: 8px;
    }}
    .chart-bg {{
      fill: #fbfcfd;
      stroke: var(--line);
    }}
    .axis {{
      stroke: #9aa4b2;
      stroke-width: 1;
    }}
    .line-main, .line-soft {{
      fill: none;
      stroke-width: 2.5;
      stroke-linejoin: round;
      stroke-linecap: round;
    }}
    .line-main {{
      stroke: var(--accent);
    }}
    .line-soft {{
      stroke: var(--accent-soft);
      opacity: .72;
    }}
    .main-dot, .soft-dot {{
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 50%;
      margin: 0 5px 0 14px;
    }}
    .main-dot {{
      background: var(--accent);
    }}
    .soft-dot {{
      background: var(--accent-soft);
    }}
    .note {{
      border-left: 4px solid #d97706;
      background: #fff7ed;
      padding: 8px 10px;
    }}
  </style>
</head>
<body>
  <header>
    <h1>TP3 Analisis Numerico - Reporte experimental</h1>
    <p class="lead">Primera version del laboratorio para probar el metodo hibrido, estimar costos y reunir evidencia para el informe.</p>
  </header>
  <main>
    <section class="summary">
      <div class="metric">Casos<strong>{resumen["casos"]}</strong></div>
      <div class="metric">Exitosas<strong>{resumen["exitosas"]}</strong></div>
      <div class="metric">Fallidas<strong>{resumen["fallidas"]}</strong></div>
      <div class="metric">Costo llamadas<strong>{resumen["costo_llamadas"]}</strong></div>
      <div class="metric">Multas<strong>{resumen["multas"]}</strong></div>
      <div class="metric">Costo total<strong>{resumen["costo_total"]}</strong></div>
    </section>

    <section class="case">
      <h2>Resumen por funcion</h2>
      <table>
        <thead><tr><th>Funcion</th><th>Descripcion</th><th>Raiz</th><th>Error abs.</th><th>Comunes</th><th>Derivadas</th><th>Costo</th><th>Multa</th><th>Estado</th></tr></thead>
        <tbody>{''.join(filas_resumen)}</tbody>
      </table>
    </section>

    <section class="case">
      <h2>Graficos globales</h2>
      {''.join(bloque_graficos) if bloque_graficos else "<p class='muted'>No se generaron graficos externos.</p>"}
    </section>

    {''.join(bloques)}
  </main>
</body>
</html>
"""
    destino.write_text(html, encoding="utf-8")
    return destino
