# TP3 - Analisis Numerico

## Objetivos

- Mantener un `metodo.py` limpio para la entrega.
- Tener un laboratorio separado para experimentar, medir costos y registrar iteraciones.
- Generar documentacion visual para acompanar el informe del TP.
- Respetar las restricciones de la catedra: Python estandar, sin `numpy`,
  `scipy` ni funciones nativas de optimizacion dentro de `metodo.py`.

El laboratorio experimental puede usar librerias graficas externas. En esta
version usa `matplotlib` si esta disponible para generar imagenes PNG.

## Estructura

```text
TP3_Proyecto_Python/
|-- metodo.py                         # archivo a entregas
|-- main.py                           # ejecuta la suite experimental
|-- src/tp3_num/
|   |-- funciones_prueba.py           # 17 funciones del TP
|   |-- benchmark.py                  # simulador local de peaje
|   |-- metodo_trace.py               # metodo con registro de iteraciones
|   |-- comparador_metodos.py         # ejecucion por caso
|   |-- exportador.py                 # CSV para tablas del informe
|   |-- graficador.py                 # graficos PNG con matplotlib
|   `-- visualizador.py               # reporte HTML
|-- docs/
`-- resultados/
    |-- reportes/
    |-- datos/
    `-- graficos/
```

## Ejecucion

Desde esta carpeta:

```bash
python main.py
```

El comando ejecuta las 17 funciones de prueba y genera:

```text
resultados/reportes/reporte_tp3.html
resultados/datos/resumen_resultados.csv
resultados/datos/iteraciones_detalle.csv
resultados/graficos/*.png
```

## Filosofia del metodo

La estrategia sigue el criterio acordado en el material base:

1. Primero evitar colapsos.
2. Luego evitar raices incorrectas.
3. Despues reducir llamadas innecesarias.
4. Finalmente optimizar el costo del benchmark.


## Estado actual de la version


```
Exitosas: 17
Fallidas: 0
Multas: 0
Costo total: 988
```
