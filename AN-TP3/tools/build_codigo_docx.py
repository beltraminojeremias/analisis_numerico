"""Genera un documento Word de documentacion tecnica del proyecto.

Se usa OOXML directo para no depender de python-docx. El documento resultante
queda en docs/Guia_Tecnica_Proyecto_Python_TP3.docx.
"""

from __future__ import annotations

import html
import zipfile
from datetime import datetime, timezone
from pathlib import Path


OUT = Path("docs/Guia_Tecnica_Proyecto_Python_TP3.docx")


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def run(text: str, bold: bool = False, italic: bool = False, code: bool = False, color: str | None = None) -> str:
    props = []
    if bold:
        props.append("<w:b/>")
    if italic:
        props.append("<w:i/>")
    if code:
        props.append('<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>')
        props.append('<w:sz w:val="20"/>')
    if color:
        props.append(f'<w:color w:val="{color}"/>')
    rpr = f"<w:rPr>{''.join(props)}</w:rPr>" if props else ""
    return f"<w:r>{rpr}<w:t xml:space=\"preserve\">{esc(text)}</w:t></w:r>"


def para(
    text: str = "",
    style: str = "Normal",
    runs: list[dict] | None = None,
    num_id: int | None = None,
    ilvl: int = 0,
    keep_next: bool = False,
) -> str:
    ppr = [f'<w:pStyle w:val="{style}"/>']
    if keep_next:
        ppr.append("<w:keepNext/>")
    if num_id is not None:
        ppr.append(f"<w:numPr><w:ilvl w:val=\"{ilvl}\"/><w:numId w:val=\"{num_id}\"/></w:numPr>")
    if runs is None:
        content = run(text)
    else:
        content = "".join(run(**item) for item in runs)
    return f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{content}</w:p>"


def code_para(text: str) -> str:
    return para(runs=[{"text": text, "code": True}], style="Code")


def bullet(text: str, level: int = 0) -> str:
    return para(text, style="ListParagraph", num_id=1, ilvl=level)


def numbered(text: str, level: int = 0) -> str:
    return para(text, style="ListParagraph", num_id=2, ilvl=level)


def heading(text: str, level: int) -> str:
    return para(text, style=f"Heading{level}", keep_next=True)


def page_break() -> str:
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def cell(content: str | list[str], width: int, fill: str | None = None, bold: bool = False) -> str:
    if isinstance(content, str):
        paragraphs = [para(runs=[{"text": content, "bold": bold}], style="TableText")]
    else:
        paragraphs = content
    shading = f'<w:shd w:fill="{fill}"/>' if fill else ""
    return (
        "<w:tc>"
        f"<w:tcPr><w:tcW w:w=\"{width}\" w:type=\"dxa\"/>{shading}"
        '<w:tcMar><w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/>'
        '<w:start w:w="120" w:type="dxa"/><w:end w:w="120" w:type="dxa"/></w:tcMar></w:tcPr>'
        f"{''.join(paragraphs)}"
        "</w:tc>"
    )


def table(headers: list[str], rows: list[list[str | list[str]]], widths: list[int]) -> str:
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    borders = (
        '<w:tblBorders><w:top w:val="single" w:sz="4" w:color="B8C2CC"/>'
        '<w:left w:val="single" w:sz="4" w:color="B8C2CC"/>'
        '<w:bottom w:val="single" w:sz="4" w:color="B8C2CC"/>'
        '<w:right w:val="single" w:sz="4" w:color="B8C2CC"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="D7DCE2"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="D7DCE2"/></w:tblBorders>'
    )
    out = [
        '<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblInd w:w="120" w:type="dxa"/>'
        '<w:tblLayout w:type="fixed"/>'
        f"{borders}</w:tblPr><w:tblGrid>{grid}</w:tblGrid>"
    ]
    out.append("<w:tr><w:trPr><w:tblHeader/></w:trPr>")
    for h, w in zip(headers, widths):
        out.append(cell(h, w, fill="E8EEF5", bold=True))
    out.append("</w:tr>")
    for row in rows:
        out.append("<w:tr>")
        for value, w in zip(row, widths):
            out.append(cell(value, w))
        out.append("</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


def callout(title: str, body: str, fill: str = "F4F6F9") -> str:
    return table(
        [title],
        [[[para(body, style="TableText")]]],
        [9360],
    ).replace('w:fill="E8EEF5"', f'w:fill="{fill}"', 1)


def document_body() -> str:
    blocks: list[str] = []
    blocks.append(para("Guia tecnica del proyecto Python", style="Title"))
    blocks.append(para("TP3 - Analisis Numerico: raices de ecuaciones no lineales", style="Subtitle"))
    blocks.append(
        table(
            ["Dato", "Detalle"],
            [
                ["Proyecto", "TP3_Proyecto_Python"],
                ["Archivo entregable", "metodo.py"],
                ["Laboratorio", "src/tp3_num/"],
                ["Reporte visual", "resultados/reportes/reporte_tp3.html"],
                ["Fecha de generacion", datetime.now().strftime("%d/%m/%Y %H:%M")],
                ["Proposito", "Explicar la estructura del codigo, el flujo de ejecucion y la funcion de cada modulo para que el grupo pueda estudiarlo y modificarlo con seguridad."],
            ],
            [2200, 7160],
        )
    )
    blocks.append(
        callout(
            "Idea central",
            "El proyecto esta separado en dos partes: un archivo minimo para entregar a la catedra y un laboratorio de apoyo para probar, medir, visualizar y documentar el comportamiento del metodo.",
        )
    )
    blocks.append(page_break())

    blocks.append(heading("1. Vision general del proyecto", 1))
    blocks.append(
        para(
            "El objetivo del proyecto es resolver el TP3 mediante un metodo numerico hibrido para encontrar raices de funciones no lineales. La catedra exige una funcion llamada encontrar_raiz(f, a, b, tol), ubicada en metodo.py, que devuelva solamente un numero flotante con la raiz estimada."
        )
    )
    blocks.append(
        para(
            "Ademas del archivo entregable, se construyo un entorno experimental. Ese entorno permite ejecutar las 17 funciones de prueba, simular el sistema de peaje, registrar iteraciones, exportar datos en CSV, generar graficos con matplotlib y construir un reporte HTML."
        )
    )
    blocks.append(heading("1.1. Separacion entre entrega y laboratorio", 2))
    blocks.append(
        table(
            ["Parte", "Ubicacion", "Puede usar librerias externas", "Funcion"],
            [
                ["Entregable", "metodo.py", "No", "Contiene la funcion encontrar_raiz. Debe ser simple, autocontenida y compatible con el benchmark de la catedra."],
                ["Laboratorio", "src/tp3_num/", "Si", "Permite experimentar, visualizar, medir y generar documentacion. Puede usar matplotlib u otras librerias graficas."],
                ["Resultados", "resultados/", "No aplica", "Guarda HTML, CSV y PNG generados al ejecutar main.py."],
                ["Documentacion", "docs/", "No aplica", "Contiene explicaciones tecnicas y documentos de apoyo para el grupo."],
            ],
            [1600, 2100, 1700, 3960],
        )
    )
    blocks.append(heading("1.2. Como se ejecuta", 2))
    blocks.append(para("Desde la carpeta TP3_Proyecto_Python se ejecuta:"))
    blocks.append(code_para("python main.py"))
    blocks.append(para("Ese comando dispara el flujo completo del laboratorio: carga casos, ejecuta el metodo, calcula costos, exporta CSV, genera graficos y reconstruye el reporte HTML."))

    blocks.append(heading("2. Mapa de carpetas y archivos", 1))
    blocks.append(
        table(
            ["Ruta", "Tipo", "Descripcion"],
            [
                ["metodo.py", "Entregable", "Archivo principal que contiene encontrar_raiz. No depende del laboratorio."],
                ["main.py", "Entrada del laboratorio", "Ejecuta la suite experimental completa y genera resultados."],
                ["src/tp3_num/funciones_prueba.py", "Datos de prueba", "Define las 17 funciones y sus intervalos."],
                ["src/tp3_num/benchmark.py", "Simulador", "Cuenta llamadas comunes, derivadas, rachas y multas."],
                ["src/tp3_num/metodo_trace.py", "Metodo instrumentado", "Replica el metodo, pero guarda iteraciones y alertas para documentar."],
                ["src/tp3_num/comparador_metodos.py", "Orquestador", "Ejecuta casos, clasifica resultados y arma resumenes."],
                ["src/tp3_num/exportador.py", "Exportacion", "Escribe CSV con resultados e iteraciones."],
                ["src/tp3_num/graficador.py", "Graficos", "Genera PNG con matplotlib para el informe."],
                ["src/tp3_num/visualizador.py", "Reporte", "Construye el reporte HTML con tablas, SVG y graficos PNG."],
                ["resultados/reportes/reporte_tp3.html", "Salida", "Reporte visual para revisar y defender el trabajo."],
                ["resultados/datos/", "Salida", "CSV generados por exportador.py."],
                ["resultados/graficos/", "Salida", "Graficos PNG generados por graficador.py."],
            ],
            [3100, 1700, 4560],
        )
    )

    blocks.append(heading("3. Flujo de ejecucion completo", 1))
    for item in [
        "main.py fija la tolerancia tol = 1e-12.",
        "main.py llama a obtener_casos(), que devuelve las 17 funciones del TP.",
        "ejecutar_suite() recorre todos los casos.",
        "ejecutar_caso() envuelve cada funcion en FuncionConPeaje para medir costos.",
        "encontrar_raiz_trace() calcula la raiz y registra cada iteracion.",
        "clasificar_resultado() compara la raiz calculada contra la raiz de referencia.",
        "resumen_global() acumula exitos, fallas, llamadas, multas y costo total.",
        "exportar_resultados() genera CSV para el informe.",
        "generar_graficos() produce imagenes PNG con matplotlib.",
        "generar_reporte() crea reporte_tp3.html.",
    ]:
        blocks.append(numbered(item))
    blocks.append(code_para("main.py -> funciones_prueba.py -> comparador_metodos.py -> metodo_trace.py -> benchmark.py -> exportador.py/graficador.py/visualizador.py"))

    blocks.append(heading("4. Archivo entregable: metodo.py", 1))
    blocks.append(
        para(
            "metodo.py es el archivo que se podria entregar a la catedra. Contiene solamente una funcion publica: encontrar_raiz(f, a, b, tol). Internamente define funciones auxiliares anidadas, pero no expone clases ni modulos adicionales."
        )
    )
    blocks.append(heading("4.1. Funcion encontrar_raiz(f, a, b, tol)", 2))
    blocks.append(
        table(
            ["Parametro", "Tipo esperado", "Significado"],
            [
                ["f", "Callable", "Funcion de caja negra provista por el benchmark. Debe invocarse como f(x, tipo=\"comun\") o f(x, tipo=\"derivada\")."],
                ["a", "float", "Extremo izquierdo del intervalo inicial."],
                ["b", "float", "Extremo derecho del intervalo inicial. Debe cumplirse b > a."],
                ["tol", "float", "Tolerancia de parada. El enunciado usa tol = 1e-12."],
            ],
            [1700, 1900, 5760],
        )
    )
    blocks.append(
        table(
            ["Auxiliar interna", "Funcion dentro del algoritmo"],
            [
                ["es_finito(x)", "Comprueba que x sea numerico y finito. Evita aceptar NaN o infinito como candidato."],
                ["llamada_comun(x)", "Ejecuta f(x, tipo=\"comun\"). Se usa para evaluar la funcion."],
                ["llamada_derivada(x)", "Ejecuta f(x, tipo=\"derivada\"). Se usa en el cociente incremental."],
                ["punto_en_intervalo(x, izq, der)", "Verifica que el candidato este estrictamente dentro del intervalo actual."],
                ["derivada_numerica(x, fx, izq, der)", "Aproxima f'(x) con diferencia finita. Usa h proporcional a 1 + |x| y respeta el intervalo."],
                ["minimizar_valor_absoluto(izq, der, x_anterior)", "Plan especial para casos sin cambio de signo, como raices de multiplicidad par."],
            ],
            [3000, 6360],
        )
    )
    blocks.append(heading("4.2. Estrategia numerica", 2))
    for item in [
        "Evalua extremos a y b. Si alguno ya es raiz exacta, devuelve ese extremo.",
        "Evalua el punto medio. Esto permite detectar rapido casos como F1, cuya raiz esta en el centro del intervalo.",
        "Si no hay cambio de signo entre extremos, usa minimizacion de |f(x)| como respaldo.",
        "Si hay cambio de signo, mantiene un intervalo de seguridad [izq, der].",
        "En cada iteracion viable intenta un paso tipo Newton con derivada numerica.",
        "Si el paso de Newton cae fuera del margen seguro, se descarta.",
        "Si Newton no sirve, intenta Regula-Falsi con los extremos actuales.",
        "Si Regula-Falsi queda pegado a un extremo en intervalos enormes, vuelve a biseccion.",
        "Actualiza el intervalo segun el signo de f(candidato).",
        "Se detiene si el salto entre iteraciones es menor o igual a tol y el intervalo ya esta suficientemente reducido.",
    ]:
        blocks.append(numbered(item))
    blocks.append(
        callout(
            "Criterio de seguridad agregado",
            "Aunque el enunciado pide detenerse por |x_k - x_(k-1)| <= tol, el codigo tambien exige que el intervalo no sea demasiado ancho. Esto evita falsos estancamientos: casos donde el metodo se mueve poco, pero todavia no esta cerca de la raiz.",
            fill="FFF7ED",
        )
    )
    blocks.append(heading("4.3. Por que no usa librerias externas", 2))
    blocks.append(
        para(
            "La catedra prohibe usar paquetes externos como numpy o scipy en el algoritmo entregable. Por eso metodo.py solo importa math y no depende de ningun archivo del laboratorio. Esta decision permite copiar metodo.py de forma aislada si hiciera falta."
        )
    )

    blocks.append(heading("4.4. Mejora incorporada tras analizar la propuesta de Hector", 2))
    blocks.append(
        para(
            "La propuesta de Hector mostro que una estrategia tipo Newton controlado podia reducir mucho las iteraciones. Al medirla con nuestro simulador, se detecto que era muy veloz, pero podia devolver una raiz incorrecta en F7. La version actual toma la idea de velocidad y agrega una validacion anti-falso-positivo."
        )
    )
    for item in [
        "Se estima el error en X con |f(x) / f'(x)| antes de aceptar una parada.",
        "No se acepta un residual pequeno si todavia puede implicar mucho error en la posicion de la raiz.",
        "Se detecta el arrastre de extremo en intervalos grandes, especialmente para evitar problemas como F17.",
        "El costo local bajo de 2507 a 988 con 17 funciones exitosas y 0 multas.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("5. Modulo funciones_prueba.py", 1))
    blocks.append(para("Este modulo centraliza las funciones del enunciado para que el laboratorio pueda probarlas de forma repetible. No representa necesariamente el software de la catedra, sino una suite local para ensayar."))
    blocks.append(
        table(
            ["Elemento", "Descripcion"],
            [
                ["FuncionReal", "Alias de tipo para una funcion real: Callable[[float], float]."],
                ["CasoPrueba", "Dataclass inmutable que agrupa id, descripcion, funcion, intervalo, raiz de referencia y observacion."],
                ["_f12(x)", "Implementacion auxiliar de la raiz cubica con signo para F12."],
                ["CASOS", "Lista con las 17 funciones de prueba."],
                ["obtener_casos()", "Devuelve una copia superficial de CASOS para evitar que el codigo externo dependa directamente de la lista original."],
            ],
            [2500, 6860],
        )
    )
    blocks.append(heading("5.1. Campos de CasoPrueba", 2))
    blocks.append(
        table(
            ["Campo", "Tipo", "Uso"],
            [
                ["id", "str", "Identificador corto: F1, F2, ..., F17."],
                ["descripcion", "str", "Nombre didactico de la funcion."],
                ["funcion", "FuncionReal", "Funcion matematica sin parametro tipo."],
                ["a", "float", "Extremo izquierdo del intervalo."],
                ["b", "float", "Extremo derecho del intervalo."],
                ["raiz_referencia", "float", "Valor usado por el simulador local para calcular error absoluto."],
                ["observacion", "str", "Nota opcional. Se usa para advertir la inconsistencia de F16 entre PDF y Funciones_Prueba.txt."],
            ],
            [1900, 1600, 5860],
        )
    )

    blocks.append(heading("6. Modulo benchmark.py", 1))
    blocks.append(para("Este modulo simula el sistema de peaje descrito en el enunciado. Es clave para estimar el costo del algoritmo, aunque no reemplaza al benchmark real de la catedra."))
    blocks.append(
        table(
            ["Elemento", "Tipo", "Responsabilidad"],
            [
                ["Llamada", "dataclass", "Representa una evaluacion individual de la funcion."],
                ["FuncionConPeaje", "dataclass callable", "Envuelve una funcion real y permite invocarla con tipo=\"comun\" o tipo=\"derivada\"."],
                ["FuncionConPeaje.__call__(x, tipo)", "metodo", "Calcula costo, actualiza racha, evalua la funcion y guarda la llamada en historial."],
                ["clasificar_resultado(...)", "funcion", "Aplica multas: 0 si exitosa, 1000 si raiz incorrecta, 1500 si colapso."],
            ],
            [3000, 1900, 4460],
        )
    )
    blocks.append(heading("6.1. Reglas de costo implementadas", 2))
    for item in [
        "Una llamada comun cuesta 1 punto hasta la cuarta llamada consecutiva del mismo tipo.",
        "Una llamada de derivada cuesta 2 puntos hasta la cuarta llamada consecutiva del mismo tipo.",
        "Desde la quinta llamada consecutiva del mismo tipo, el costo pasa a 4 puntos.",
        "Cambiar de tipo comun a derivada, o de derivada a comun, reinicia la racha.",
        "El historial conserva x, tipo, y, costo y longitud de racha.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("7. Modulo metodo_trace.py", 1))
    blocks.append(para("Este modulo contiene una version instrumentada del metodo. Su objetivo no es ser entregado, sino explicar y documentar que paso en cada iteracion."))
    blocks.append(
        table(
            ["Elemento", "Descripcion"],
            [
                ["Iteracion", "Dataclass con k, metodo usado, intervalo, x anterior, x nuevo, f(x), error aproximado, ancho de intervalo y alerta."],
                ["ResultadoMetodo", "Dataclass con raiz, indicador de convergencia, lista de iteraciones y mensaje final."],
                ["encontrar_raiz_trace(f, a, b, tol)", "Version explicativa del metodo. Registra cada paso y devuelve ResultadoMetodo."],
                ["_minimizar_valor_absoluto(...)", "Rutina auxiliar para raices sin cambio de signo. Guarda iteraciones con alerta especifica."],
            ],
            [2900, 6460],
        )
    )
    blocks.append(heading("7.1. Diferencia entre metodo.py y metodo_trace.py", 2))
    blocks.append(
        table(
            ["Aspecto", "metodo.py", "metodo_trace.py"],
            [
                ["Destino", "Entrega a la catedra.", "Laboratorio e informe."],
                ["Salida", "Devuelve solo float.", "Devuelve ResultadoMetodo con trazas."],
                ["Dependencias", "Solo math.", "dataclasses, typing y math."],
                ["Informacion de iteraciones", "No conserva historial.", "Guarda una fila por iteracion."],
                ["Uso recomendado", "Benchmark final.", "Analisis, graficos y explicacion."],
            ],
            [2100, 3600, 3660],
        )
    )

    blocks.append(heading("8. Modulo comparador_metodos.py", 1))
    blocks.append(para("Este modulo organiza la ejecucion de los casos. Es el puente entre las funciones de prueba, el metodo instrumentado y el simulador de peaje."))
    blocks.append(
        table(
            ["Elemento", "Parametros principales", "Resultado", "Descripcion"],
            [
                ["ResultadoCaso", "caso, raiz, estado, costos, peaje, trace", "Objeto de datos", "Agrupa todo lo que se necesita para tablas, graficos y reporte."],
                ["cargar_metodo_entregable()", "ninguno", "Callable", "Carga dinamicamente metodo.py para poder probar el archivo entregable."],
                ["ejecutar_caso(caso, tol, usar_trace)", "CasoPrueba, tolerancia, bandera de traza", "ResultadoCaso", "Ejecuta una funcion con peaje y clasifica el resultado."],
                ["ejecutar_suite(casos, tol)", "lista de casos", "lista de ResultadoCaso", "Recorre todos los casos de prueba."],
                ["resumen_global(resultados)", "lista de ResultadoCaso", "dict", "Suma exitos, fallas, costos, multas y llamadas."],
            ],
            [2300, 2500, 1800, 2760],
        )
    )

    blocks.append(heading("9. Modulo exportador.py", 1))
    blocks.append(para("exportador.py crea archivos CSV para que el grupo pueda usar los datos en Excel, Google Sheets o en el informe."))
    blocks.append(
        table(
            ["Funcion", "Parametros", "Archivos generados"],
            [
                ["exportar_resultados(resultados, destino)", "resultados: lista de ResultadoCaso; destino: carpeta de salida", "resumen_resultados.csv e iteraciones_detalle.csv"],
            ],
            [3000, 3400, 2960],
        )
    )
    blocks.append(para("resumen_resultados.csv contiene una fila por funcion. iteraciones_detalle.csv contiene una fila por iteracion de cada funcion."))

    blocks.append(heading("10. Modulo graficador.py", 1))
    blocks.append(para("Este modulo pertenece al laboratorio y si puede usar librerias externas. Actualmente usa matplotlib para crear imagenes PNG."))
    blocks.append(
        table(
            ["Funcion", "Descripcion"],
            [
                ["matplotlib_disponible()", "Intenta importar matplotlib y devuelve True o False."],
                ["generar_graficos(resultados, destino)", "Genera graficos globales y graficos de convergencia por funcion. Si matplotlib no esta instalado, devuelve lista vacia sin romper el flujo."],
            ],
            [3000, 6360],
        )
    )
    blocks.append(heading("10.1. Graficos producidos", 2))
    for item in [
        "resumen_costos.png: barras con costo total por funcion.",
        "llamadas_por_tipo.png: barras apiladas con llamadas comunes y derivadas.",
        "errores_absolutos.png: grafico semilogaritmico del error absoluto con linea limite 1e-7.",
        "convergencia_f1.png a convergencia_f17.png: evolucion de x_k y del error aproximado por funcion.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("11. Modulo visualizador.py", 1))
    blocks.append(para("visualizador.py construye el archivo HTML que sirve como reporte visual. Usa HTML, CSS, tablas, SVG y las imagenes PNG generadas por graficador.py."))
    blocks.append(
        table(
            ["Funcion", "Uso"],
            [
                ["_fmt(x, digits)", "Formatea numeros para tablas HTML."],
                ["_polyline(points, w, h, pad)", "Convierte puntos numericos en coordenadas SVG."],
                ["_svg_iteraciones(resultado)", "Genera un grafico SVG simple con x_k y error aproximado."],
                ["_tabla_iteraciones(resultado, limite)", "Construye una tabla HTML con las primeras iteraciones."],
                ["generar_reporte(resultados, destino)", "Crea reporte_tp3.html con resumen global, graficos y detalle por funcion."],
            ],
            [3100, 6260],
        )
    )
    blocks.append(heading("11.1. Que contiene reporte_tp3.html", 2))
    for item in [
        "Resumen general: casos, exitos, fallas, costo de llamadas, multas y costo total.",
        "Tabla resumen por funcion: raiz, error, llamadas y estado.",
        "Graficos globales de costo, llamadas y errores.",
        "Seccion individual para cada F1-F17.",
        "Grafico de convergencia por funcion.",
        "Tabla de iteraciones con metodo usado y alerta.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("12. main.py", 1))
    blocks.append(para("main.py es el punto de entrada del laboratorio. No forma parte del archivo entregable, pero es la forma mas simple de probar todo el proyecto."))
    blocks.append(
        table(
            ["Paso", "Linea conceptual", "Que hace"],
            [
                ["1", "tol = 1e-12", "Fija la tolerancia usada por la catedra."],
                ["2", "casos = obtener_casos()", "Carga las 17 funciones."],
                ["3", "resultados = ejecutar_suite(...)", "Ejecuta el metodo instrumentado sobre todos los casos."],
                ["4", "resumen = resumen_global(...)", "Calcula totales."],
                ["5", "print(...)", "Muestra resultados en consola."],
                ["6", "exportar_resultados(...)", "Genera CSV."],
                ["7", "generar_graficos(...)", "Genera PNG."],
                ["8", "generar_reporte(...)", "Genera HTML."],
            ],
            [1100, 3100, 5160],
        )
    )

    blocks.append(heading("13. Resultados generados", 1))
    blocks.append(
        table(
            ["Archivo o carpeta", "Contenido", "Uso recomendado"],
            [
                ["resultados/reportes/reporte_tp3.html", "Reporte visual completo.", "Revisar el comportamiento del metodo y tomar capturas para el informe."],
                ["resultados/datos/resumen_resultados.csv", "Una fila por funcion.", "Armar tablas comparativas."],
                ["resultados/datos/iteraciones_detalle.csv", "Una fila por iteracion.", "Analizar convergencia y justificar decisiones."],
                ["resultados/graficos/*.png", "Graficos generados por matplotlib.", "Insertar en informe o presentacion."],
            ],
            [3300, 2800, 3260],
        )
    )

    blocks.append(heading("13.1. Catalogo de funciones de prueba", 2))
    blocks.append(
        para(
            "La tabla siguiente resume los casos cargados en funciones_prueba.py. Sirve para que el grupo entienda por que el algoritmo necesita una estrategia hibrida: no todas las funciones se comportan igual."
        )
    )
    blocks.append(
        table(
            ["ID", "Descripcion", "Intervalo", "Dificultad didactica"],
            [
                ["F1", "Raiz multiple par", "[1.0, 2.0]", "No hay cambio de signo. Biseccion pura basada en Bolzano no alcanza."],
                ["F2", "Raiz multiple impar", "[0.0, 1.0]", "La potencia 7 aplana la funcion cerca de la raiz."],
                ["F3", "Potencia alta", "[0.0, 1.0]", "La raiz esta determinada por una potencia 11; puede ser sensible a pasos abiertos."],
                ["F4", "Funcion oscilatoria", "[0.1, 0.4]", "La funcion sin(1/(x+0.1)) cambia rapidamente."],
                ["F5", "Tangente", "[1.0, 1.5]", "tan(x) puede crecer con mucha pendiente cerca de zonas problematicas."],
                ["F6", "Seno hiperbolico", "[0.5, 2.0]", "sinh(5x) crece muy rapido."],
                ["F7", "Exponencial decreciente", "[0.0, 2.0]", "La funcion se aplana para x grandes."],
                ["F8", "Logaritmo cerca del borde", "[2.0, 3.0]", "Tiene borde de dominio cerca de x = 2."],
                ["F9", "Cuadratica desplazada al cuadrado", "[1.0, 1.5]", "Puede presentar curvatura marcada por el cuadrado exterior."],
                ["F10", "Producto polinomico", "[4.5, 5.2]", "Producto de varios factores; la pendiente puede variar mucho."],
                ["F11", "Exponencial menos coseno", "[2.0, 3.5]", "Combina crecimiento exponencial con termino oscilatorio."],
                ["F12", "Raiz cubica", "[1.0, 4.0]", "Tiene comportamiento no suave en la raiz."],
                ["F13", "Racional", "[0.4, 0.8]", "Funcion racional con maximos y cambios de pendiente."],
                ["F14", "Polinomio de quinto grado", "[1.8, 2.3]", "Polinomio de grado alto con curvatura relevante."],
                ["F15", "Exponencial amortiguada oscilatoria", "[0.2, 0.6]", "Mezcla amortiguacion y seno."],
                ["F16", "Arcotangente desplazada", "[-10000.0, 10000.0]", "Intervalo muy amplio; ademas hay diferencia entre PDF y Funciones_Prueba.txt."],
                ["F17", "Saturacion racional", "[-200000.0, 200000.0]", "Intervalo enorme y raiz muy alejada de cero."],
            ],
            [800, 2500, 2100, 3960],
        )
    )

    blocks.append(heading("13.2. Variables clave dentro de metodo.py", 2))
    blocks.append(
        table(
            ["Variable", "Donde aparece", "Significado", "Razon de existir"],
            [
                ["max_iter", "encontrar_raiz", "Limite de 150 iteraciones.", "Evita bucles infinitos y respeta el limite del TP."],
                ["fa, fb", "inicio del metodo", "Valores de f(a) y f(b).", "Permiten detectar extremos exactos y cambio de signo."],
                ["medio, fm", "inicio del metodo", "Punto medio inicial y su imagen.", "Detecta raices centradas y establece la primera aproximacion."],
                ["x_anterior", "bucle principal", "Aproximacion previa.", "Se usa para calcular |x_k - x_(k-1)|."],
                ["x_actual", "bucle principal", "Aproximacion actual usada para Newton.", "Punto desde donde se intenta el paso abierto."],
                ["fx_actual", "bucle principal", "Valor f(x_actual).", "Evita recalcular f(x) para la derivada numerica."],
                ["izq, der", "bucle principal", "Extremos del intervalo de seguridad.", "Mantienen la raiz confinada cuando hay cambio de signo."],
                ["fizq, fder", "bucle principal", "Imagenes de los extremos actuales.", "Se usan para actualizar intervalo y calcular Regula-Falsi."],
                ["comunes_desde_derivada", "bucle principal", "Contador aproximado de llamadas comunes desde la ultima derivada.", "Ayuda a cortar rachas y decidir cuando intentar Newton."],
                ["ancho", "bucle principal", "Longitud del intervalo actual.", "Se usa para margenes de aceptacion y parada segura."],
                ["candidato", "bucle principal", "Nuevo x propuesto.", "Puede venir de Newton, Regula-Falsi o biseccion."],
                ["paso", "bucle principal", "Diferencia absoluta entre candidato y x_anterior.", "Implementa el criterio formal de parada."],
            ],
            [1700, 1900, 2700, 3060],
        )
    )

    blocks.append(heading("13.3. Como leer una iteracion del reporte", 2))
    blocks.append(
        table(
            ["Columna", "Interpretacion"],
            [
                ["k", "Numero de iteracion dentro de esa funcion."],
                ["Metodo", "Estrategia que produjo el candidato: Newton controlado, Regula-Falsi, Biseccion o Minimizacion de |f|."],
                ["a, b", "Intervalo de seguridad despues de actualizar la iteracion."],
                ["x nuevo", "Nueva aproximacion propuesta por el metodo."],
                ["f(x)", "Valor de la funcion en x nuevo."],
                ["Error aprox.", "Valor |x_k - x_(k-1)|."],
                ["Alerta", "Comentario didactico que explica si el paso fue aceptado, de seguridad, de reestabilizacion o especial."],
            ],
            [2200, 7160],
        )
    )
    blocks.append(
        para(
            "La columna Metodo permite reconstruir la estrategia hibrida. Si aparecen muchos pasos de biseccion, el algoritmo esta priorizando seguridad. Si aparecen pasos de Newton controlado o Regula-Falsi, esta intentando acelerar sin abandonar el intervalo."
        )
    )

    blocks.append(heading("13.4. Recomendaciones para explicar el codigo oralmente", 2))
    for item in [
        "Empezar diciendo que metodo.py es el unico archivo pensado para el benchmark.",
        "Explicar que el laboratorio existe para entender y justificar, no para ser evaluado por la catedra.",
        "Mostrar que toda llamada a la funcion pasa por tipo=\"comun\" o tipo=\"derivada\".",
        "Aclarar que la derivada no es exacta: se estima con diferencia finita.",
        "Usar F1 como ejemplo de por que no alcanza con depender solo del cambio de signo.",
        "Usar F16 o F17 como ejemplo de por que conviene mantener salvaguardas en intervalos grandes.",
        "Mostrar reporte_tp3.html para que se vea que el metodo no es una caja negra.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("14. Notas importantes para el grupo", 1))
    for item in [
        "No modificar metodo.py sin volver a probar las 17 funciones.",
        "Si se mejora el algoritmo, actualizar tambien metodo_trace.py para que la documentacion siga reflejando la logica real.",
        "El simulador local sirve para comparar versiones, pero el benchmark real de la catedra puede tener detalles internos no conocidos.",
        "La funcion F16 tiene una inconsistencia entre el PDF y Funciones_Prueba.txt. El proyecto usa el intervalo del archivo de funciones porque contiene la raiz.",
        "El laboratorio puede usar matplotlib, pandas u otras librerias si ayudan a documentar. Esa libertad no aplica a metodo.py.",
        "Antes de entregar, conviene ejecutar python main.py y revisar que no haya multas ni fallas.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("15. Glosario rapido", 1))
    blocks.append(
        table(
            ["Termino", "Significado en el proyecto"],
            [
                ["Raiz", "Valor x tal que f(x) = 0."],
                ["Iteracion", "Una vuelta del algoritmo donde se propone una nueva aproximacion."],
                ["Error aproximado", "|x_k - x_(k-1)|. Es el criterio formal de parada del TP."],
                ["Error absoluto", "Distancia entre la raiz estimada y la raiz de referencia. Se usa para clasificar exito localmente."],
                ["Llamada comun", "Evaluacion f(x, tipo=\"comun\"), costo base 1."],
                ["Llamada derivada", "Evaluacion f(x, tipo=\"derivada\"), costo base 2."],
                ["Racha", "Cantidad de llamadas consecutivas del mismo tipo."],
                ["Reestabilizacion", "Volver a un paso seguro, normalmente biseccion, cuando un paso rapido no es confiable."],
            ],
            [2300, 7060],
        )
    )

    blocks.append(heading("16. Checklist para modificar el proyecto", 1))
    for item in [
        "Cambiar primero la version experimental si se quiere estudiar una idea nueva.",
        "Ejecutar python main.py.",
        "Revisar consola: 17 exitosas, 0 fallidas, 0 multas.",
        "Abrir reporte_tp3.html y mirar graficos de convergencia.",
        "Si la idea mejora, trasladar cuidadosamente el cambio a metodo.py.",
        "Volver a ejecutar la prueba directa del entregable.",
        "Actualizar esta documentacion si se agregan modulos o funciones nuevas.",
    ]:
        blocks.append(numbered(item))

    blocks.append(heading("17. Resumen final", 1))
    blocks.append(
        para(
            "La estructura actual busca que el grupo pueda trabajar con seguridad. metodo.py es el nucleo evaluable. El laboratorio permite entender por que el metodo converge, cuanto cuesta y como se comporta en cada funcion. Esta separacion evita contaminar la entrega con elementos de visualizacion y, al mismo tiempo, facilita construir un informe claro y defendible."
        )
    )

    return "".join(blocks)


def styles_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:pPr><w:spacing w:after="120" w:line="300" w:lineRule="auto"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/><w:color w:val="1F2933"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Title">
    <w:name w:val="Title"/>
    <w:pPr><w:spacing w:after="120"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:sz w:val="40"/><w:color w:val="0B2545"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Subtitle">
    <w:name w:val="Subtitle"/>
    <w:pPr><w:spacing w:after="240"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="24"/><w:color w:val="5F6B7A"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
    <w:pPr><w:keepNext/><w:spacing w:before="360" w:after="200"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="32"/><w:color w:val="2E74B5"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
    <w:pPr><w:keepNext/><w:spacing w:before="280" w:after="140"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="26"/><w:color w:val="2E74B5"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>
    <w:pPr><w:keepNext/><w:spacing w:before="200" w:after="100"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="24"/><w:color w:val="1F4D78"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListParagraph">
    <w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/>
    <w:pPr><w:spacing w:after="80" w:line="300" w:lineRule="auto"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Code">
    <w:name w:val="Code"/><w:basedOn w:val="Normal"/>
    <w:pPr><w:spacing w:before="80" w:after="80"/><w:shd w:fill="F4F6F9"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="20"/><w:color w:val="111827"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="TableText">
    <w:name w:val="Table Text"/><w:basedOn w:val="Normal"/>
    <w:pPr><w:spacing w:after="40" w:line="280" w:lineRule="auto"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="20"/><w:color w:val="1F2933"/></w:rPr>
  </w:style>
</w:styles>"""


def numbering_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:abstractNum w:abstractNumId="1">
    <w:multiLevelType w:val="hybridMultilevel"/>
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="540" w:hanging="270"/></w:pPr></w:lvl>
  </w:abstractNum>
  <w:num w:numId="1"><w:abstractNumId w:val="1"/></w:num>
  <w:abstractNum w:abstractNumId="2">
    <w:multiLevelType w:val="hybridMultilevel"/>
    <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="540" w:hanging="270"/></w:pPr></w:lvl>
  </w:abstractNum>
  <w:num w:numId="2"><w:abstractNumId w:val="2"/></w:num>
</w:numbering>"""


def document_xml() -> str:
    body = document_body()
    sect = (
        '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>'
        "</w:sectPr>"
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
        'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
        'xmlns:o="urn:schemas-microsoft-com:office:office" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
        'xmlns:v="urn:schemas-microsoft-com:vml" '
        'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:w10="urn:schemas-microsoft-com:office:word" '
        'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
        'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
        'xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk" '
        'xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml" '
        'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
        'mc:Ignorable="w14 wp14"><w:body>'
        f"{body}{sect}</w:body></w:document>"
    )


def content_types() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>"""


def root_rels() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>"""


def document_rels() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
</Relationships>"""


def settings_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:zoom w:percent="100"/>
  <w:defaultTabStop w:val="720"/>
  <w:characterSpacingControl w:val="doNotCompress"/>
</w:settings>"""


def core_xml() -> str:
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>Guia tecnica del proyecto Python TP3</dc:title>
  <dc:subject>Analisis Numerico - TP3</dc:subject>
  <dc:creator>Codex</dc:creator>
  <cp:keywords>Python; Analisis Numerico; TP3; documentacion tecnica</cp:keywords>
  <dc:description>Explicacion de estructura, modulos, funciones y flujo de ejecucion.</dc:description>
  <cp:lastModifiedBy>Codex</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>"""


def app_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Codex</Application>
  <DocSecurity>0</DocSecurity>
  <ScaleCrop>false</ScaleCrop>
  <Company>TP3 Analisis Numerico</Company>
  <LinksUpToDate>false</LinksUpToDate>
  <SharedDoc>false</SharedDoc>
  <HyperlinksChanged>false</HyperlinksChanged>
  <AppVersion>1.0</AppVersion>
</Properties>"""


def build() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types())
        zf.writestr("_rels/.rels", root_rels())
        zf.writestr("word/document.xml", document_xml())
        zf.writestr("word/_rels/document.xml.rels", document_rels())
        zf.writestr("word/styles.xml", styles_xml())
        zf.writestr("word/numbering.xml", numbering_xml())
        zf.writestr("word/settings.xml", settings_xml())
        zf.writestr("docProps/core.xml", core_xml())
        zf.writestr("docProps/app.xml", app_xml())
    print(OUT.resolve())


if __name__ == "__main__":
    build()
