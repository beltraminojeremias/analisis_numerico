# TP4 de Análisis Numérico — código de la versión R2

Integrantes: Héctor Orlando Crispens, Jeremías Beltramino y Marcelo Alejandro Weber.

Esta carpeta contiene el código correspondiente a **Informe TP4 - Version 2 R2.docx**, con el spline cúbico natural, los videos A/B/4 y los coeficientes del anexo. Esta entrega corrige la generación de imágenes, el 8 de septiembre de 2026. El informe vigente tiene 37 páginas, con su introducción ampliada; sus cálculos y resultados se mantienen.

**Para obtener las imágenes, ejecutar `python ejecutar_tp4.py`.** Al terminar deben aparecer **12 PNG** dentro de `imagenes/version_2_r2/figuras/`, incluidas las curvas de los modelos y sus componentes. No hace falta generar los videos antes. La terminal muestra cada imagen guardada y la ruta completa de salida.

Los comentarios explican qué datos recibe cada función, qué devuelve, en qué unidades trabaja y por qué se hace cada operación. Los nombres de funciones y los valores numéricos del cálculo se conservaron. Se separaron las instrucciones que antes estaban comprimidas en una misma línea para poder leerlas con más facilidad.

## 1. Para empezar

Descomprimir **toda** la carpeta `TP4_R2_Codigo_Python`. No ejecutar archivos desde la vista previa del ZIP ni mover los módulos por separado. Abrir una terminal dentro de esa carpeta.

La prueba de esta entrega se realizó con **Python 3.13.14**, NumPy 2.5.2, OpenCV 5.0.0 y Matplotlib 3.11.1. El paquete de OpenCV se instala con el nombre `opencv-python==5.0.0.93`; `cv2.__version__` muestra 5.0.0. No son dos instalaciones diferentes.

En Windows, con Python 3.13 instalado:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe ejecutar_tp4.py
```

No hace falta activar el entorno virtual: usar su `python.exe` directamente evita problemas con la política de ejecución de PowerShell. Si el comando `py` no existe, crear el entorno con el ejecutable de Python 3.13 que esté instalado.

En Linux o macOS, con Python 3.13 disponible:

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python ejecutar_tp4.py
```

La entrega fue probada en Windows; esos comandos indican cómo organizar el entorno en otros sistemas. La instalación necesita conexión para descargar bibliotecas. Una vez instaladas, el análisis utiliza los archivos locales que vienen en la carpeta.

Esos comandos ya producen los resultados y las imágenes. Matplotlib guarda archivos PNG sin abrir ventanas, de modo que también puede ejecutarse sin escritorio gráfico.

Como comprobación adicional, ejecutar `python ejecutar_tp4.py comprobar`. Este modo vuelve a calcular los modelos, la cinemática y los polinomios en una carpeta temporal, compara los resultados con los del informe y revisa nueve pares de cuadros reales. Si termina correctamente, escribe `Comprobaciones/resultado_comprobacion.json` con estado `aprobado`. El detalle del cálculo queda en `Comprobaciones/detalle_calculo.txt`. **`comprobar` es una prueba y no genera las figuras de trabajo**; para obtenerlas se usa el comando de inicio anterior.

## 2. Qué comando usar para cada tarea

En los ejemplos siguientes, `python` debe ser el Python del entorno donde se instalaron las dependencias. En Windows puede reemplazarse por `.\.venv\Scripts\python.exe`.

| Comando | Qué hace |
|---|---|
| `python ejecutar_tp4.py` | Calcula los modelos, exporta el anexo y genera las doce figuras. Es el comando habitual. |
| `python ejecutar_tp4.py calcular` | Hace lo mismo que el comando habitual, desde la medición conservada. |
| `python ejecutar_tp4.py completo` | Hace el cálculo, crea los videos A/B/4, vuelve a medirlos por flujo óptico, exporta el anexo y genera las doce figuras. |
| `python ejecutar_tp4.py figuras` | Regenera las doce figuras desde los resultados guardados. Funciona recién descomprimido, sin MP4 generados. |
| `python ejecutar_tp4.py anexo` | Regenera los coeficientes y las comprobaciones del anexo desde `analisis.npz`. |
| `python ejecutar_tp4.py comprobar` | Contrasta la entrega con la referencia sin reemplazar los resultados de trabajo. |
| `python ejecutar_tp4.py --help` | Muestra los modos disponibles. |

Si se ejecuta el lanzador sin argumentos, hace `calcular`, **incluyendo las imágenes**. Ese modo sirve para estudiar las cuentas sin esperar a la creación y medición de todos los videos. Las figuras 9 y 12 muestran las validaciones guardadas de A/B/4. Para repetir esas mediciones se usa `completo`.

También se puede abrir `Codigo Python/tp4_analisis.py` como programa: llama al mismo proceso habitual. `Codigo Python/tp4_revision_r2.py` ejecutado directamente hace el flujo completo; con `--solo-calculo` hace el cálculo, el anexo y las figuras. `Codigo Python/figuras_informe_r2.py` regenera las figuras. Al importar estos módulos desde otro programa, sus funciones numéricas siguen disponibles.

`completo` trabaja con 750 cuadros del caso A, 750 del B y 3316 del caso 4. La medición visual lleva bastante más tiempo que las operaciones con los arreglos. El programa informa qué caso está renderizando o midiendo. Los tres MP4 generados ocupan, en conjunto, alrededor de 249 MB en el entorno probado; el tamaño puede cambiar según el codificador.

Para hacer una **nueva extracción del video original**:

```powershell
python ejecutar_tp4.py calcular --desde-video
```

También se puede usar `completo --desde-video`. Esta opción aplica el registro visual a los 750 cuadros originales y usa esa medición en memoria para los modelos. La ejecución que respalda el informe R2 parte del **CSV original conservado**; esa es la opción predeterminada. Volver a medir es un experimento de reproducción que puede introducir diferencias por el entorno. No debe presentarse automáticamente como la misma medición histórica.

La opción `--desde-video` no sobrescribe el CSV original. La figura 3 continúa leyendo sus series de rapidez conservadas. Para reproducir de manera coherente todas las figuras del informe, usar `completo` sin esa opción. Una investigación con otra medición exige revisar también las series de diagnóstico y sus rótulos.

## 3. Qué archivos acompañan al código

```text
TP4_R2_Codigo_Python/
  LEEME.md
  GUIA_DE_LECTURA.md
  REFERENCIAS_CODIGO.md
  TRAZABILIDAD_LINEAS.csv
  VERSION_ENTREGA.json
  VERIFICACION_ENTREGA.json
  MANIFIESTO_SHA256.json
  requirements.txt
  ejecutar_tp4.py
  Codigo Python/
    tp4_revision_r2.py
    tp4_analisis.py
    verificar_informe_r2.py
    exportar_polinomios_r2.py
    figuras_informe_r2.py
    salidas_r2.py
    comprobar_entrega.py
    resultados/
      trayectoria_y_reconstrucciones.csv
      version_2_r2/
        analisis.npz, modelado.csv, resumen.json, polinomios_anexo.json
        validaciones.json, validacion_A.*, validacion_B.*, validacion_4.*
  Enunciado/
    vuelo_dron.mp4
    mapa_satelital_completo.jpg
  Resultados de referencia/
    datos y métricas que respaldan el informe R2
    cuadros/
      caso_A_cuadro_180.png, caso_B_cuadro_180.png, procedencia.json
  imagenes/
    version_2_r2/
      figuras/                 las doce imágenes PNG
      generacion_figuras.json  cantidad, archivos y origen de los cuadros
      aquí se crean también los videos al ejecutar completo
```

La carpeta `Enunciado` incluye los dos archivos de entrada que usa el programa. El PDF de consignas y el informe Word se comparten como documentos del TP, por separado del paquete de código.

Se incluyen los resultados numéricos de referencia para poder consultar y comparar las cuentas desde el primer momento. También se incluye una copia inicial en la carpeta de resultados de trabajo. Ejecutar `calcular` reemplaza los modelos, el resumen, el anexo y las figuras; no vuelve a medir A/B/4. Para actualizar también las validaciones corresponde ejecutar `completo`.

Los videos **generados** no se incluyen dentro del ZIP de código: se producen con `completo`. Sí se incluye el **video original**, necesario para comprobar el seguimiento y volver a extraer la medición. Para la figura 8 se incluyen además dos cuadros reales de los MP4 de R2, guardados como PNG sin pérdida adicional. Son el cuadro 180 de A y el de B, a los seis segundos; `procedencia.json` identifica los videos de origen. Si aún no hay videos generados, la figura utiliza esos cuadros y lo avisa. Si los videos ya existen, extrae los cuadros de ellos. Un video ilegible genera un error, en lugar de dejar un panel vacío.

Las doce figuras del informe se incluyen también ya generadas, para poder consultarlas al descomprimir. El programa vuelve a crearlas cuando se ejecuta; las pruebas de esta corrección partieron de una carpeta **sin ninguna imagen de salida ni video generado**.

Para encontrar las curvas: `04_modelos_mapa.png` compara los recorridos sobre el mapa, `05_modelos_plano.png` muestra la comparación en XY y los errores, y `06_componentes.png` muestra X(t), Y(t) y Z(t). Están dentro de `imagenes/version_2_r2/figuras/`.

`Resultados de referencia` conserva la base numérica del informe. El programa principal no escribe allí. Si se cambian parámetros para experimentar, las nuevas salidas se comparan con esa referencia; no se la reemplaza para hacer coincidir una prueba.

## 4. Orden sugerido para leer el código

1. Abrir `ejecutar_tp4.py` para ver cómo se elige una tarea.
2. Leer `main` de `tp4_revision_r2.py` como recorrido general del TP.
3. Ir a `MapRegistrar` en `tp4_analisis.py` para entender la medición.
4. Leer selección de nodos, ajuste global y Hermite en ese mismo módulo.
5. Leer `spline_natural` en `verificar_informe_r2.py` para la construcción del modelo local elegido.
6. Volver a R2 para seguir el cierre de curva, la parametrización por arco y la ley temporal del caso 4.
7. Revisar `render_video` y `validate_video`: primero se programa el movimiento y después se recupera desde los píxeles.
8. Abrir el exportador del anexo y el archivo de figuras para relacionar las cuentas con lo presentado en el informe.

`GUIA_DE_LECTURA.md` explica las variables y las fórmulas que conviene reconocer durante ese recorrido. `REFERENCIAS_CODIGO.md` ubica las funciones y los parámetros en las líneas de esta copia.

## 5. Cómo relacionarlo con el documento de parámetros

Agregar comentarios y desplegar instrucciones cambia los números de línea. Por eso el documento Word de revisión de parámetros sigue identificando el código original de trabajo, mientras que esta entrega incluye una tabla de equivalencias.

`TRAZABILIDAD_LINEAS.csv` relaciona el módulo y la línea original con la primera y última línea asociadas en la copia comentada. Una sola línea original podía contener varias instrucciones. El CSV cubre las líneas de código conservadas que identifica el análisis sintáctico; no pretende asignar instrucciones a cada renglón vacío o comentario histórico.

Se conservaron las funciones del flujo R2 y sus cálculos. Se excluyeron el programa principal anterior de `tp4_analisis.py`, la auditoría histórica ejecutable de `verificar_informe_r2.py` y funciones auxiliares que sólo usaban esos programas. En particular, **R2 usa `spline_natural` y `dynamics` para el modelo y la cinemática actuales**. Ejecutar aquellos programas anteriores producía otras salidas; no eran el punto de entrada de esta revisión.

`VERSION_ENTREGA.json` identifica el informe, los módulos originales y las copias comentadas con sus huellas SHA-256. La comprobación estructural realizada al preparar la entrega comparó las operaciones conservadas, excluyendo únicamente los textos de documentación. `MANIFIESTO_SHA256.json` permite identificar los archivos exactos incluidos en el ZIP; no incluye su propia huella.

## 6. Unidades y resultados que sirven de referencia

| Magnitud | Interpretación |
|---|---|
| `map_x`, `map_y` | Posición sobre el mapa, en píxeles; Y aumenta hacia abajo. |
| `x`, `y` | Posición relativa al inicio; Y cartesiana aumenta hacia arriba. |
| `z` | Escala dividida por la escala inicial; sin unidad. |
| Rapidez | Píxeles del mapa por segundo. |
| Aceleración | Píxeles del mapa por segundo al cuadrado. |
| Jerk o tirón | Píxeles del mapa por segundo al cubo. |

Con la medición incluida, los RMSE XY son aproximadamente **142,945313 px** para el global, **11,400703 px** para Hermite y **8,707166 px** para el spline natural. La longitud aproximada del recorrido cerrado A/B es **8012,026121 px**, con rapidez por arco **320,908923 px/s**. La duración elegida del caso 4 es **110,5 s** y produce **3316 cuadros**.

Estas cifras permiten reconocer la revisión correcta. Los JSON guardan más decimales que el texto del informe. El error de reconstrucción se mide frente a la trayectoria observada; no contamos con una trayectoria física exacta externa que permita interpretar ese error como precisión en metros.

## 7. Problemas habituales

**“No module named numpy/cv2/matplotlib”.** Instalar `requirements.txt` usando el mismo Python con el que se ejecuta el TP. Una instalación en otro entorno no resuelve la falta en el actual.

**La carpeta de imágenes quedó vacía.** Esta revisión corrige ese problema. Ejecutar `python ejecutar_tp4.py` y esperar el mensaje «12 imágenes PNG comprobadas». Abrir la subcarpeta `imagenes/version_2_r2/figuras/`, cuya ruta completa aparece en la terminal. Si sólo se ejecutó `comprobar`, ejecutar ahora el comando habitual.

**“Faltan archivos”.** Extraer el ZIP completo y mantener los nombres de carpetas. Las figuras necesitan los resultados numéricos incluidos y, mientras no haya videos A/B, los dos PNG de `Resultados de referencia/cuadros/`.

**No se puede crear el video.** Revisar el mensaje de OpenCV, el espacio libre y el soporte de codificación MP4 de la instalación. El programa comprueba que `VideoWriter` abra el archivo.

**Un resultado de comprobación es distinto.** Conservar el mensaje, que identifica el modelo o cuadro involucrado. Comparar primero Python y las versiones de bibliotecas con las registradas. No cambiar una tolerancia o un parámetro sólo para ocultar la diferencia.

**El programa está en “Midiendo 4”.** El caso 4 tiene más cuadros que A y B. Esa etapa está procesando imágenes; no es sólo una cuenta con fórmulas.

**Se interrumpió `completo`.** Los resultados se guardan por etapas y `validaciones.json` se actualiza después de cada caso. Puede haber una mezcla de archivos de la ejecución anterior y la interrumpida. Repetir `completo` y comprobar que termina los tres casos antes de tomar las nuevas salidas como un conjunto completo.

**Se ejecutó Python con `-O`.** El lanzador lo rechaza: el modelo usa `assert` para comprobar nodos, restricciones y coeficientes. Necesitamos que esos controles permanezcan activos.

## 8. Alcance de la comprobación

`VERIFICACION_ENTREGA.json` registra las pruebas hechas al preparar esta copia. El comando `comprobar` está pensado para que otro integrante pueda repetir rápidamente el cálculo numérico y una muestra del seguimiento. No sustituye la medición completa de los tres videos, que se realiza con `completo`.

Las hipótesis del modelo siguen siendo las explicadas en el informe: registro 2D sobre un mapa, escala relativa, medición con ruido y restricciones cinemáticas comprobadas en mallas temporales densas. El código deja esas condiciones escritas junto a las operaciones que dependen de ellas.
