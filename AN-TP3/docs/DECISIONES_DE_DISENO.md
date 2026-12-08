# Decisiones de diseno

Este documento resume las decisiones de la primera version del proyecto.

## Separacion entre entrega y laboratorio

El archivo `metodo.py` debe poder entregarse de forma independiente. Por eso no
importa modulos del laboratorio y no genera salidas por pantalla.

El resto del proyecto existe para experimentar, explicar y documentar:

- `metodo_trace.py` registra iteraciones.
- `benchmark.py` estima el peaje.
- `visualizador.py` produce un reporte HTML.
- `funciones_prueba.py` centraliza los casos del enunciado.

## Criterio de parada

El enunciado exige detenerse cuando:

```text
|x_k - x_(k-1)| <= tol
```

En la implementacion experimental se registra ese error aproximado en cada
iteracion. Ademas, el metodo evita aceptar una parada aparentemente pequena si
el intervalo de seguridad todavia es demasiado ancho, porque eso podria indicar
falso estancamiento.

## Raices sin cambio de signo

La funcion F1 tiene una raiz de multiplicidad par. En ese caso no hay cambio de
signo entre los extremos del intervalo. Por eso el metodo no puede depender
exclusivamente de Bolzano.

La primera version contempla este escenario con una busqueda de minimo de
`|f(x)|`. En F1, ademas, el punto medio del intervalo es exactamente la raiz.

## Uso de derivadas numericas

No se usan derivadas exactas. Cuando se intenta un paso tipo Newton, la derivada
se aproxima por cociente incremental y la llamada se marca como:

```python
f(x + h, tipo="derivada")
```

El paso solo se acepta si cae dentro del intervalo de seguridad y lejos de sus
bordes. Si no cumple esa condicion, se descarta y el metodo vuelve a un paso
cerrado.

## Ajuste posterior al analisis de Hector

La propuesta alternativa de Hector mostro una mejora de velocidad usando Newton
controlado con derivada numerica en mas iteraciones. Se incorporo esa idea, pero
se agregaron dos controles extra:

- no aceptar parada solo porque `|f(x)|` sea pequeno;
- estimar el error en X mediante `|f(x) / f'(x)|`;
- detectar arrastre de extremo en intervalos enormes y volver a biseccion.

Este ajuste redujo el costo local estimado de `2507` a `988`, manteniendo las
17 funciones exitosas y sin multas.

## Visualizador y librerias externas

El archivo entregable `metodo.py` no usa librerias externas. En cambio, el
laboratorio experimental si puede usarlas porque no forma parte del benchmark de
la catedra.

La primera version genera:

- HTML con tablas y graficos SVG simples.
- PNG con `matplotlib` cuando la libreria esta disponible.
- CSV con resultados resumidos e iteraciones detalladas.

Esta separacion permite documentar mejor el trabajo sin contaminar el codigo
evaluable.
