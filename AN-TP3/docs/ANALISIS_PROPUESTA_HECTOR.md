# Analisis de la propuesta de Hector

## Material revisado

Se revisaron los archivos de la carpeta `Hector`:

- `metodo.py`
- `test_graficador.py`
- `comparativa_gem_jar_v2.pdf`

El PDF compara visualmente una version asociada a Gemini con la version previa
de Jarvis. La propuesta de Hector apunta a acelerar la convergencia usando una
estrategia de Newton con derivada numerica y biseccion como respaldo.

## Hallazgos principales

La idea de Hector es valiosa porque:

- alterna llamadas comunes y llamadas de derivada;
- evita largas rachas de llamadas comunes;
- acelera muchas funciones simples;
- usa un control para no aceptar saltos fuera del intervalo;
- agrega una verificacion de residual para evitar algunos falsos positivos.

Sin embargo, al medir `Hector/metodo.py` con nuestro simulador local se detecto
un problema importante:

```text
F7 -> raiz incorrecta
```

La raiz devuelta quedaba cerca, pero no lo suficiente en posicion. El residual
`|f(x)|` era pequeno, pero el error en `x` seguia siendo mayor que `1e-7`.
Esto es justamente un falso positivo numerico: la funcion se aplana y un valor
pequeno de `f(x)` no garantiza que la abscisa sea suficientemente precisa.

## Mejora incorporada

La nueva version del proyecto conserva la velocidad de la idea de Hector, pero
agrega dos defensas:

1. **Validacion anti-falso-positivo por error estimado en X**

   Cuando se intenta detener el metodo, no alcanza con mirar `|f(x)|`.
   Tambien se estima:

   ```text
   error_x_estimado = |f(x) / f'(x)|
   ```

   Si ese valor sigue siendo grande, el metodo no acepta la parada.

2. **Proteccion contra arrastre de extremo**

   En funciones con intervalos enormes y valores de extremo muy desbalanceados,
   Regula-Falsi puede quedar pegado a un borde. Eso se vio especialmente en F17.
   La version nueva detecta ese patron y vuelve a biseccion.

## Comparacion medida con el simulador local

| Version | Exitosas | Fallidas | Multas | Costo total |
|---|---:|---:|---:|---:|
| Jarvis anterior | 17 | 0 | 0 | 2507 |
| Hector/metodo.py | 16 | 1 | 1000 | 1990 |
| Jarvis ajustado | 17 | 0 | 0 | 988 |

## Conclusion

La version ajustada es superadora en el simulador local porque combina lo mejor
de ambas aproximaciones:

- mantiene la robustez de la version anterior;
- incorpora la aceleracion inspirada en la propuesta de Hector;
- corrige el falso positivo observado en F7;
- evita el arrastre de extremo en F17;
- reduce el costo total estimado de `2507` a `988`.

La mejora no consiste solo en bajar iteraciones, sino en bajar costo sin perder
la garantia practica de no devolver raices incorrectas.
