# Cómo seguir las cuentas en el código

La idea del trabajo es convertir un video en posiciones, construir modelos que describan esas posiciones y usar los modelos para programar nuevos recorridos. Después volvemos a medir los videos creados para comparar lo pedido con lo recuperado.

## 1. Un arreglo por magnitud

Un `np.ndarray` es un arreglo de NumPy. Si un video tiene 750 cuadros, una serie como `time` contiene 750 números. `time[0]` corresponde al primer cuadro y `time[749]` al último. A 30 fps, sus instantes van de 0 a 749/30 = 24,966666… s. Hay 749 intervalos entre esas 750 muestras. La duración de reproducción del archivo puede contarse como 750/30; el intervalo entre el primer y el último instante muestreado es 749/30.

`xyz` tiene una fila por instante y tres columnas: X del mapa, Y del mapa y Z relativa. `xyz[:, 0]` toma todas las filas de la primera columna. `xyz[nodes]` toma solamente las filas elegidas como nodos. La letra `y` en una comprensión como `for y in xyz.T` es una variable de recorrido: allí representa cada componente completa, no necesariamente la coordenada Y.

`axis=1` indica operar por fila. Por ejemplo, con diferencias XY, `np.linalg.norm(error, axis=1)` produce una distancia por instante. `np.mean` reduce esa serie a un promedio. Conviene seguir la forma de los arreglos para no confundir “una cuenta por cuadro” con “un resumen de todo el video”.

## 2. Del movimiento de puntos al movimiento del cuadro

`goodFeaturesToTrack` detecta hasta 700 esquinas con el criterio Shi–Tomasi. No sigue esas mismas 700 durante todo el vuelo: se detectan en el cuadro anterior de cada pareja. Lucas–Kanade estima dónde aparecen en el siguiente cuadro, usando información de una vecindad y una pirámide de imágenes.

El problema local conduce a mínimos cuadrados: hay varias ecuaciones aproximadas de intensidad para estimar dos componentes de desplazamiento. Las esquinas aportan información en dos direcciones; una región uniforme o un borde aislado no ofrece el mismo respaldo.

El código hace ida y vuelta. Si empezamos en P, llegamos a Q y al regresar obtenemos P', medimos `||P-P'||`. Sólo pasan los retornos menores que 0,6 px, con estados exitosos en ambos sentidos. Luego RANSAC busca una transformación compartida por las correspondencias. Su umbral de 1,5 px mide otro desacuerdo: entre un punto observado y el predicho por esa transformación.

La similitud combina traslación, rotación y una escala común. El movimiento aparente de las esquinas no se copia directamente como movimiento del centro de la cámara. El código compone transformaciones para expresar cada cuadro en el mapa y proyecta allí su centro.

Si `A` transforma anterior -> actual y `M` transforma anterior -> mapa, la nueva referencia es `M @ inv(A)`: primero volvemos del actual al anterior y luego vamos al mapa. El orden del producto importa.

## 3. Para qué sirven los anclajes

Una pequeña diferencia en cada paso puede acumularse. Un anclaje vuelve a relacionar directamente el cuadro con el mapa usando SIFT, búsqueda de descriptores y RANSAC. En el original se programa cada 30 cuadros; en A/B/4, cada 60. El primero y el último también se anclan. Además puede intentarse un registro directo cuando falla el paso entre cuadros.

`anchor_error` mide cuánto corrige el anclaje respecto de la predicción. No compara con una posición física exacta externa. En un cuadro sin anclaje programado se guarda `NaN`, que significa “no hay una medida de esa corrección”.

## 4. Por qué derivar puede amplificar ruido

Una diferencia pequeña de posición dividida por un intervalo de 1/30 s puede producir un cambio visible en la rapidez. La serie directa usa derivadas numéricas de X e Y y luego calcula el módulo.

La segunda serie promedia siete posiciones de X y siete de Y antes de derivar. Por ejemplo, un promedio interior toma tres muestras anteriores, la actual y tres posteriores. Esto suaviza variaciones, pero también modifica la trayectoria y los extremos: no es una operación neutra.

En la validación de A/B/4 se usa `segment_speed`, que divide la distancia entre posiciones consecutivas por el tiempo entre ellas. Esa distancia es una cuerda, no el arco curvo. El código conserva ambas interpretaciones y no usa la serie suavizada del diagnóstico para calcular las métricas de los videos nuevos.

## 5. Nodos, ajuste global y modelos locales

Elegimos 32 nodos aproximadamente repartidos por distancia acumulada de la medición. La selección da un conjunto común para comparar los modelos.

El global tiene grado 9: diez coeficientes para 32 valores nodales. Por eso es un ajuste de mínimos cuadrados y puede no pasar por los nodos. Se calcula en base de Chebyshev con el tiempo normalizado entre -1 y 1; luego el anexo lo desarrolla en potencias de esa variable.

Hermite construye un cúbico en cada intervalo con los valores y pendientes de los extremos. Las pendientes se estiman con `np.gradient`. Los tramos comparten valor y primera derivada, pero no se fuerza la continuidad de la segunda.

El spline natural también usa cúbicos por tramos. Sus incógnitas son las segundas derivadas nodales M. Con `h_i=t_(i+1)-t_i`, la ecuación interior es:

```text
h_(i-1) M_(i-1) + 2(h_(i-1)+h_i) M_i + h_i M_(i+1)
    = 6[(y_(i+1)-y_i)/h_i - (y_i-y_(i-1))/h_(i-1)].
```

Las filas extremas fijan `M_0=M_(n-1)=0`. No fijan pendiente cero. La matriz es tridiagonal; se almacena densa por el tamaño pequeño del problema. R2 utiliza ese spline para sintetizar los recorridos y mantiene Hermite en la comparación.

## 6. Qué significa el RMSE

Para cada instante calculamos `dx` y `dy` entre el modelo y la medición. El RMSE XY es `sqrt(promedio(dx²+dy²))`. Se expresa en píxeles del mapa. El máximo XY es la mayor distancia individual, por lo que puede ser bastante mayor que el RMSE.

Z se compara por separado porque es una escala sin unidad. Sumar un error Z directamente a dx²+dy² mezclaría magnitudes distintas.

El spline con más nodos puede acercarse más a la serie medida; eso no prueba que recupere mejor una trayectoria física exacta, porque la medición también contiene ruido. La tabla de sensibilidad ayuda a entender esa decisión sin convertir la cantidad de nodos en una regla universal.

## 7. Arco, cierre y casos A/B

La medición no cierra exactamente. `close_curve` reparte una corrección lineal desde cero al inicio hasta toda la falta de cierre al final. Es una modificación de la geometría, no una observación nueva.

Evaluamos el spline en una malla densa, acumulamos distancias entre muestras y buscamos posiciones a valores uniformes de ese acumulado. Es una aproximación numérica a parametrizar por arco. R2 compara cuatro tamaños de malla y utiliza 24 000 muestras.

Los casos A y B comparten ese recorrido XY. A utiliza la escala Z del spline y B mantiene Z=1. De esa manera se puede estudiar el efecto del zoom sin cambiar la geometría programada entre ambos casos.

## 8. Fourier y la ley temporal del caso 4

Primero filtramos la geometría periódica. `harmonics=16` conserva el término medio y los primeros dieciséis armónicos. Se comparan también ocho y veinticuatro: más detalle suele exigir más aceleración o jerk. El filtrado cambia la curva; R2 mide la desviación a igual parámetro respecto de la referencia uniforme por arco.

Después aplicamos `q(tau)=10*tau³-15*tau⁴+6*tau⁵`, con `tau=t/T`. Se cumple q(0)=0 y q(1)=1; las primeras dos derivadas se anulan en ambos extremos. Así la posición recorre la curva con velocidad y aceleración nulas al comenzar y terminar.

Para la curva `r(q)`, la regla de la cadena da:

```text
v = r_q q_t
a = r_qq q_t² + r_q q_tt
j = r_qqq q_t³ + 3 r_qq q_t q_tt + r_q q_ttt
```

Cada derivada temporal agrega un factor 1/T. La rapidez disminuye como 1/T, la aceleración como 1/T² y el jerk como 1/T³. El programa calcula una duración que respalde los límites muestreados, agrega 2 % y redondea hacia arriba a cuadros de 1/30 s. Con los datos del informe se obtiene 110,5 s.

Una malla de 120 001 instantes comprueba los máximos con mayor resolución que el video. Es una comprobación numérica densa; no una demostración de optimalidad continua. El jerk terminal puede no ser cero al enlazar la trayectoria con un reposo externo.

## 9. Del recorrido al archivo de video

`render_video` crea cuadros de 600 x 600 px a partir del mapa. Su matriz indica de dónde tomar cada píxel de salida. Por eso se utiliza `WARP_INVERSE_MAP`: ya se proporciona la relación salida -> origen.

El centro programado y la escala definen el recorte. La interpolación es bilineal y los puntos fuera del mapa se rellenan con negro. El MP4 introduce compresión y vuelve a ser una entrada de imagen para `validate_video`. Esa segunda medición es la que permite comparar lo programado con lo recuperado.

## 10. Leer los coeficientes del anexo

Los coeficientes se guardan de menor a mayor potencia: `[c0,c1,c2,c3]` significa `c0+c1*u+c2*u²+c3*u³`. Para el global la variable es tau normalizada entre -1 y 1. Para cada tramo local es `u=(t-ti)/hi`, entre cero y uno.

Una derivada respecto de u no es todavía una derivada respecto del tiempo: hay que dividir por hi, o por hi² en la segunda derivada. Ese detalle es necesario para comparar pendientes y curvaturas entre tramos de duraciones diferentes.

El exportador verifica los modelos completos y los coeficientes redondeados a nueve cifras significativas. También revisa continuidad y condiciones naturales. El JSON conserva todos los coeficientes; las expresiones matemáticas editables se encuentran en el Word del informe.
