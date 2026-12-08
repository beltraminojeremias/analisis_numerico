"""Genera una guia Word para interpretar reporte_tp3.html."""

from __future__ import annotations

import zipfile
from datetime import datetime, timezone
from pathlib import Path

from build_codigo_docx import (
    app_xml,
    bullet,
    callout,
    cell,
    code_para,
    content_types,
    document_rels,
    heading,
    numbered,
    numbering_xml,
    page_break,
    para,
    root_rels,
    settings_xml,
    styles_xml,
    table,
)


OUT = Path("docs/Guia_Interpretacion_Reporte_TP3.docx")


def core_xml() -> str:
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>Guia de interpretacion del reporte TP3</dc:title>
  <dc:subject>Analisis Numerico - TP3</dc:subject>
  <dc:creator>Codex</dc:creator>
  <cp:keywords>reporte; presentacion; TP3; Analisis Numerico; Python</cp:keywords>
  <dc:description>Guia para interpretar reporte_tp3.html y explicarlo en la presentacion del TP.</dc:description>
  <cp:lastModifiedBy>Codex</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>"""


def document_body() -> str:
    blocks: list[str] = []

    blocks.append(para("Guia para interpretar el reporte de salida", style="Title"))
    blocks.append(para("TP3 - Analisis Numerico: reporte_tp3.html", style="Subtitle"))
    blocks.append(
        table(
            ["Dato", "Detalle"],
            [
                ["Reporte", "resultados/reportes/reporte_tp3.html"],
                ["Generado por", "main.py, visualizador.py y graficador.py"],
                ["Objetivo", "Ayudar a explicar el comportamiento del metodo hibrido durante la presentacion del TP."],
                ["Publico", "Integrantes del grupo que necesitan entender que mirar y como defender los resultados."],
            ],
            [2200, 7160],
        )
    )
    blocks.append(
        callout(
            "Mensaje principal",
            "El reporte no es solo una salida bonita: es evidencia de que el metodo fue probado, medido y analizado. Sirve para mostrar convergencia, costo computacional, llamadas realizadas y decisiones del algoritmo.",
        )
    )
    blocks.append(page_break())

    blocks.append(heading("1. Que es reporte_tp3.html", 1))
    blocks.append(
        para(
            "reporte_tp3.html es una pagina HTML generada automaticamente por el laboratorio experimental. Resume la ejecucion del metodo sobre las 17 funciones de prueba y muestra informacion util para el informe y la presentacion."
        )
    )
    blocks.append(para("Se genera ejecutando:"))
    blocks.append(code_para("python main.py"))
    blocks.append(para("El reporte se guarda en:"))
    blocks.append(code_para("TP3_Proyecto_Python/resultados/reportes/reporte_tp3.html"))

    blocks.append(heading("2. Idea para explicarlo en una frase", 1))
    blocks.append(
        callout(
            "Frase sugerida",
            "Este reporte muestra como se comporto nuestro metodo hibrido en cada funcion: si encontro la raiz, con que error, cuanto costo tuvo y que estrategia uso en sus iteraciones.",
            fill="FFF7ED",
        )
    )

    blocks.append(heading("3. Estructura general del reporte", 1))
    blocks.append(
        table(
            ["Seccion del reporte", "Que muestra", "Como conviene explicarla"],
            [
                ["Encabezado", "Nombre del reporte y descripcion breve.", "Ubica al lector: es una ejecucion experimental del metodo."],
                ["Tarjetas de resumen", "Cantidad de casos, exitos, fallas, costo de llamadas, multas y costo total.", "Es lo primero que hay que mostrar para decir si la version funciona."],
                ["Resumen por funcion", "Tabla con F1-F17, raiz, error, llamadas, costo y estado.", "Permite comparar rapidamente cuales funciones costaron mas."],
                ["Graficos globales", "Costos, llamadas por tipo y errores absolutos.", "Sirven para explicar desempeno general."],
                ["Detalle por funcion", "Metricas, grafico de convergencia y tabla de iteraciones.", "Sirve para defender casos puntuales o problematicos."],
            ],
            [2300, 3300, 3760],
        )
    )

    blocks.append(heading("4. Como leer las tarjetas de resumen", 1))
    blocks.append(
        table(
            ["Tarjeta", "Significado", "Lectura esperada en esta version"],
            [
                ["Casos", "Cantidad de funciones ejecutadas.", "17 funciones de prueba."],
                ["Exitosas", "Cuantas terminaron con error absoluto <= 1e-7 y sin multa.", "17 exitosas."],
                ["Fallidas", "Cuantas fueron raiz incorrecta o colapso.", "0 fallidas."],
                ["Costo llamadas", "Puntos acumulados por llamadas comunes y derivadas.", "988 en la version actual."],
                ["Multas", "Penalizaciones por raiz incorrecta o colapso.", "0 multas."],
                ["Costo total", "Costo llamadas + multas.", "988 en la version actual."],
            ],
            [2100, 4300, 2960],
        )
    )
    blocks.append(
        para(
            "Para la presentacion, esta parte permite abrir con una idea fuerte: el metodo resolvio las 17 funciones sin multas en el simulador local. Despues se puede aclarar que el objetivo siguiente es optimizar el costo."
        )
    )

    blocks.append(heading("5. Como leer la tabla resumen por funcion", 1))
    blocks.append(
        table(
            ["Columna", "Que significa", "Como interpretarla"],
            [
                ["Funcion", "Identificador F1 a F17.", "Permite ubicar rapidamente el caso del enunciado."],
                ["Descripcion", "Tipo de funcion o dificultad.", "Ayuda a explicar por que algunas funciones son mas exigentes."],
                ["Raiz", "Raiz estimada por el metodo.", "Debe estar cerca de la raiz real o de referencia."],
                ["Error abs.", "Diferencia entre raiz estimada y raiz de referencia.", "Debe ser menor o igual a 1e-7 para ser exitosa."],
                ["Comunes", "Cantidad de llamadas f(x, tipo=\"comun\").", "Mide evaluaciones estandar de la funcion."],
                ["Derivadas", "Cantidad de llamadas f(x, tipo=\"derivada\").", "Mide evaluaciones usadas para derivada numerica."],
                ["Costo", "Puntos de peaje por llamadas.", "Permite comparar eficiencia."],
                ["Multa", "Penalizacion por fallo.", "Debe ser 0."],
                ["Estado", "Clasificacion final.", "exitosa es el resultado deseado."],
            ],
            [1500, 3900, 3960],
        )
    )
    blocks.append(
        callout(
            "Lectura recomendada",
            "No conviene leer toda la tabla en voz alta. Para presentar, mostrar que todos los estados son exitosos y elegir dos o tres funciones interesantes: F1 por no tener cambio de signo, F16/F17 por intervalos grandes y alguna de costo alto.",
            fill="F4F6F9",
        )
    )

    blocks.append(heading("6. Como interpretar los graficos globales", 1))
    blocks.append(heading("6.1. resumen_costos.png", 2))
    blocks.append(para("Es un grafico de barras. Cada barra representa el costo total estimado para una funcion."))
    for item in [
        "Barras mas altas indican funciones mas caras para el metodo.",
        "Sirve para identificar casos que conviene optimizar.",
        "No mide tiempo real de ejecucion: mide puntos del sistema de peaje.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("6.2. llamadas_por_tipo.png", 2))
    blocks.append(para("Muestra cuantas llamadas comunes y cuantas llamadas de derivada se usaron por funcion."))
    for item in [
        "Las llamadas comunes son evaluaciones normales de f(x).",
        "Las llamadas de derivada se usan para estimar pendientes.",
        "El equilibrio entre ambos tipos importa porque las rachas monotona penalizan el costo.",
        "Si una funcion tiene muchas derivadas, probablemente el metodo intento acelerar con Newton controlado.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("6.3. errores_absolutos.png", 2))
    blocks.append(para("Muestra el error absoluto por funcion en escala logaritmica. Incluye una linea de referencia en 1e-7."))
    for item in [
        "Si los puntos estan por debajo de 1e-7, el resultado cumple el criterio de exito local.",
        "La escala logaritmica permite ver errores muy pequenos.",
        "Este grafico es muy util para defender que no hubo falsos positivos.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("7. Como leer el detalle de cada funcion", 1))
    blocks.append(
        table(
            ["Elemento", "Interpretacion"],
            [
                ["Titulo F1, F2, etc.", "Indica la funcion que se esta analizando."],
                ["Nota u observacion", "Aparece cuando hay algo especial, como la inconsistencia de F16."],
                ["Metricas", "Raiz estimada, error absoluto, costo y estado."],
                ["Grafico de convergencia PNG", "Muestra como evoluciona x_k y como baja el error aproximado."],
                ["Grafico SVG simple", "Grafico rapido incluido por el HTML para ver tendencia."],
                ["Tabla de iteraciones", "Detalle de los pasos usados por el metodo."],
            ],
            [2700, 6660],
        )
    )

    blocks.append(heading("8. Como leer los graficos de convergencia por funcion", 1))
    blocks.append(para("Cada grafico de convergencia tiene dos partes. La parte superior muestra la sucesion de aproximaciones x_k. La parte inferior muestra el error aproximado |x_k - x_(k-1)|."))
    blocks.append(
        table(
            ["Senal visual", "Que significa"],
            [
                ["x_k se estabiliza", "El metodo esta acercandose a un valor fijo."],
                ["x_k se acerca a la linea de raiz de referencia", "La aproximacion esta cerca de la raiz esperada."],
                ["Error aproximado baja", "Las aproximaciones sucesivas cambian cada vez menos."],
                ["Error aproximado cruza la linea tol", "Se cumple el criterio formal de parada del TP."],
                ["Saltos grandes al inicio", "Normal en intervalos grandes o funciones dificiles."],
                ["Reestabilizacion posterior", "El metodo vuelve a pasos seguros si un paso rapido no conviene."],
            ],
            [3000, 6360],
        )
    )
    blocks.append(
        callout(
            "Advertencia conceptual",
            "Que el error aproximado sea pequeno no siempre garantiza por si solo que la raiz sea correcta. Por eso el laboratorio tambien compara contra una raiz de referencia y muestra el error absoluto.",
            fill="FFF7ED",
        )
    )

    blocks.append(heading("9. Como leer la tabla de iteraciones", 1))
    blocks.append(
        table(
            ["Columna", "Pregunta que responde"],
            [
                ["k", "En que iteracion estamos?"],
                ["Metodo", "Que estrategia produjo el nuevo punto?"],
                ["a, b", "Cual es el intervalo de seguridad actual?"],
                ["x nuevo", "Cual es la nueva aproximacion?"],
                ["f(x)", "Que tan cerca de cero esta la funcion?"],
                ["Error aprox.", "Cuanto cambio la aproximacion respecto de la anterior?"],
                ["Alerta", "Por que se acepto o como se interpreta el paso?"],
            ],
            [1900, 7460],
        )
    )
    blocks.append(para("La tabla permite explicar que el algoritmo no elige puntos al azar. Cada fila registra una decision: avanzar rapido, interpolar, volver a biseccion o tratar un caso especial."))

    blocks.append(heading("10. Casos recomendados para mostrar en la presentacion", 1))
    blocks.append(
        table(
            ["Caso", "Por que conviene mostrarlo", "Mensaje para decir"],
            [
                ["F1", "Raiz multiple par, sin cambio de signo.", "El metodo no depende exclusivamente de Bolzano; contempla raices sin cambio de signo."],
                ["F8", "Logaritmo cerca del borde de dominio.", "El metodo debe respetar el intervalo y evitar saltos peligrosos."],
                ["F16", "Intervalo muy grande e inconsistencia PDF/archivo.", "Documentamos la diferencia y usamos el intervalo que contiene la raiz."],
                ["F17", "Intervalo enorme y raiz alejada.", "El metodo mantiene robustez aun con escalas muy grandes."],
                ["Funcion de mayor costo", "Muestra donde hay oportunidad de mejora.", "La primera version prioriza robustez; luego se puede optimizar costo."],
            ],
            [1100, 3800, 4460],
        )
    )

    blocks.append(heading("11. Guion sugerido para una presentacion de 3 minutos", 1))
    blocks.append(
        table(
            ["Tiempo", "Contenido", "Que mostrar"],
            [
                ["0:00-0:25", "Problema y restricciones.", "Mencionar que se busca f(x)=0, sin numpy/scipy en metodo.py y con peaje por llamadas."],
                ["0:25-0:55", "Arquitectura.", "Explicar separacion: metodo.py entregable y laboratorio para documentar."],
                ["0:55-1:35", "Estrategia hibrida.", "Biseccion como seguridad, Regula-Falsi/Newton controlado para acelerar, caso especial sin cambio de signo."],
                ["1:35-2:20", "Reporte.", "Mostrar tarjetas: 17 exitosas, 0 fallidas, 0 multas. Luego graficos globales."],
                ["2:20-2:50", "Caso puntual.", "Mostrar F1 o F16/F17 para evidenciar robustez."],
                ["2:50-3:00", "Cierre.", "Decir que la primera version prioriza no colapsar y que el siguiente paso es optimizar costo."],
            ],
            [1500, 3900, 3960],
        )
    )

    blocks.append(heading("12. Respuestas cortas ante preguntas posibles", 1))
    blocks.append(
        table(
            ["Pregunta", "Respuesta sugerida"],
            [
                ["Por que no usar solo biseccion?", "Porque es robusta, pero puede generar muchas llamadas comunes consecutivas y pagar mas peaje. Ademas F1 no tiene cambio de signo."],
                ["Por que no usar solo Newton?", "Porque puede saltar fuera del intervalo o fallar si la derivada es pequena. Por eso se usa controlado."],
                ["Que significa costo?", "No es tiempo de CPU. Es el puntaje acumulado por llamadas comunes, derivadas y posibles penalizaciones."],
                ["Por que hay llamadas de derivada?", "Porque la derivada se aproxima numericamente para intentar pasos tipo Newton."],
                ["El reporte es parte de la entrega?", "No necesariamente. Es una herramienta para analizar, justificar y preparar el informe."],
                ["El benchmark local es exacto?", "Es una simulacion basada en el enunciado. Sirve para comparar versiones, aunque el evaluador real de la catedra puede tener detalles internos."],
            ],
            [3300, 6060],
        )
    )

    blocks.append(heading("13. Errores de interpretacion que hay que evitar", 1))
    for item in [
        "No decir que el costo es tiempo de ejecucion. El costo son puntos de peaje.",
        "No decir que el reporte reemplaza al benchmark de la catedra. Es una simulacion local.",
        "No confundir error aproximado con error absoluto verdadero.",
        "No afirmar que Newton siempre acelera. Solo se acepta si el paso es seguro.",
        "No ocultar F16: conviene mencionar la inconsistencia y explicar la decision tomada.",
    ]:
        blocks.append(bullet(item))

    blocks.append(heading("14. Checklist antes de presentar", 1))
    for item in [
        "Ejecutar python main.py.",
        "Confirmar que el resumen indique 17 exitosas y 0 multas.",
        "Abrir reporte_tp3.html en el navegador.",
        "Identificar la funcion de mayor costo.",
        "Elegir un caso dificil para explicar, por ejemplo F1, F16 o F17.",
        "Tener clara la diferencia entre metodo.py y laboratorio.",
        "Preparar una frase breve sobre robustez versus costo.",
    ]:
        blocks.append(numbered(item))

    blocks.append(heading("15. Cierre recomendado", 1))
    blocks.append(
        callout(
            "Cierre posible",
            "El reporte muestra que el metodo hibrido resuelve las 17 funciones sin multas en nuestra simulacion local. La arquitectura separa el codigo evaluable de las herramientas de analisis, lo que nos permite justificar cada decision y seguir optimizando el costo sin perder robustez.",
            fill="F4F6F9",
        )
    )

    return "".join(blocks)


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
