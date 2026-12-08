# Funciones y parámetros de la copia comentada

Todas las rutas de módulos parten de `Codigo Python/`. Las columnas comparan el código original usado por el informe con esta entrega documentada. Los números cuentan desde 1.

Una celda con varias líneas abarca una instrucción desplegada. El CSV complementario permite buscar otras líneas originales. Las funciones históricas que no usa R2 se excluyeron del paquete, como se explica en LEEME.md.

## Parámetros principales

| Parámetro | Valor / alcance | Módulo | Línea original | Línea de entrega |
|---|---|---|---:|---:|
| Esquinas máximas | 700 | `tp4_analisis.py` | 186 | 269 |
| Calidad mínima | 0,01 | `tp4_analisis.py` | 187 | 271 |
| Distancia mínima | 8 px | `tp4_analisis.py` | 188 | 273 |
| Bloque de detección | 7 × 7 px | `tp4_analisis.py` | 189 | 275 |
| Ventana Lucas–Kanade, ida | 31 × 31 px | `tp4_analisis.py` | 199 | 290 |
| Ventana Lucas–Kanade, vuelta | 31 × 31 px | `tp4_analisis.py` | 210 | 308 |
| Índice máximo de pirámide, ida/vuelta | 4: índices 0 a 4 | `tp4_analisis.py` | 200 | 292 |
| Parada Lucas–Kanade | 40 iteraciones o tolerancia 0,001 | `tp4_analisis.py` | 201 | 295 |
| Retorno ida–vuelta | estrictamente menor que 0,6 px | `tp4_analisis.py` | 222 | 324 |
| Modelo entre cuadros | similitud 2D | `tp4_analisis.py` | 228 | 332 |
| Método robusto | RANSAC | `tp4_analisis.py` | 231 | 335 |
| Umbral RANSAC entre cuadros | 1,5 px | `tp4_analisis.py` | 232 | 338 |
| Iteraciones RANSAC entre cuadros | 2000 | `tp4_analisis.py` | 233 | 340 |
| Confianza RANSAC | 0,995 | `tp4_analisis.py` | 234 | 343 |
| Mínimo detectado | 8 puntos | `tp4_analisis.py` | 192 | 279 |
| Mínimo después del retorno | 8 puntos | `tp4_analisis.py` | 226 | 328 |
| Mínimo de inliers | 8 puntos | `tp4_analisis.py` | 236 | 345 |
| Anclaje del original al volver a medir | 30 cuadros | `tp4_revision_r2.py` | 54 | 158 |
| Anclaje de las validaciones | 60 cuadros | `tp4_analisis.py` | 39 | 45 |
| Regla de anclaje | período o último cuadro | `tp4_analisis.py` | 295 | 438 |
| Media móvil antes de derivar | 7 posiciones por componente | `tp4_analisis.py` | 340 | 513 |
| SIFT para el mapa | 18 000 características, contraste 0,02 | `tp4_analisis.py` | 148 | 195 |
| FLANN | KD-tree, 5 árboles, 70 comprobaciones | `tp4_analisis.py` | 155 | 204 |
| Relación de descriptores | 0,72; dos vecinos | `tp4_analisis.py` | 163 | 224–226 |
| RANSAC contra el mapa | 2 px del mapa, 3000 iteraciones | `tp4_analisis.py` | 172 | 241 |
| Nodos y comparación | 32 nodos; global grado 9 | `tp4_revision_r2.py` | 55 | 161–164 |
| Malla principal del arco | 24 000 instantes | `tp4_revision_r2.py` | 70 | 208 |
| Armónicos del caso 4 | 16 | `tp4_revision_r2.py` | 88 | 274–275 |
| Margen temporal y frecuencia | 2 % y redondeo a 1/30 s | `tp4_revision_r2.py` | 89 | 278 |
| Control de máximos | 120 001 instantes | `tp4_revision_r2.py` | 92 | 285–287 |
| Límites de rapidez, at, an, jerk | 500; 160; 200; 120 | `tp4_revision_r2.py` | 93 | 291 |
| Coeficientes impresos | 9 cifras significativas | `exportar_polinomios_r2.py` | 10 | 23 |

## Dónde empieza y termina cada función

| Módulo | Clase / función | Original | Entrega |
|---|---|---:|---:|
| `tp4_analisis.py` | `VideoInfo` | 43–47 | 49–60 |
| `tp4_analisis.py` | `TrackResult` | 51–61 | 64–85 |
| `tp4_analisis.py` | `ValidationResult` | 93–105 | 89–111 |
| `tp4_analisis.py` | `prepare_directories` | 108–110 | 114–122 |
| `tp4_analisis.py` | `read_video_info` | 113–128 | 125–147 |
| `tp4_analisis.py` | `homogeneous` | 131–134 | 150–159 |
| `tp4_analisis.py` | `transform_points` | 137–140 | 162–173 |
| `tp4_analisis.py` | `MapRegistrar` | 143–325 | 176–476 |
| `tp4_analisis.py` | `MapRegistrar.__init__` | 146–156 | 185–205 |
| `tp4_analisis.py` | `MapRegistrar.register_to_map` | 158–178 | 207–249 |
| `tp4_analisis.py` | `MapRegistrar.interframe_transform` | 181–238 | 252–347 |
| `tp4_analisis.py` | `MapRegistrar.track_video` | 240–325 | 349–476 |
| `tp4_analisis.py` | `MapRegistrar.track_video.record` | 257–277 | 375–413 |
| `tp4_analisis.py` | `moving_average` | 328–335 | 479–496 |
| `tp4_analisis.py` | `speed_from_xy` | 338–344 | 499–520 |
| `tp4_analisis.py` | `segment_speed` | 347–350 | 523–531 |
| `tp4_analisis.py` | `coefficient_of_variation` | 353–355 | 534–542 |
| `tp4_analisis.py` | `select_representative_nodes` | 358–369 | 545–569 |
| `tp4_analisis.py` | `normalize_time` | 372–373 | 572–582 |
| `tp4_analisis.py` | `global_chebyshev_fit` | 376–388 | 585–607 |
| `tp4_analisis.py` | `local_cubic_interpolation` | 391–417 | 610–649 |
| `tp4_analisis.py` | `close_curve` | 439–444 | 652–665 |
| `tp4_analisis.py` | `constant_speed_trajectory` | 447–456 | 668–691 |
| `tp4_analisis.py` | `smooth_closed_curve` | 459–479 | 694–724 |
| `tp4_analisis.py` | `render_video` | 617–660 | 727–791 |
| `tp4_analisis.py` | `validate_video` | 663–698 | 794–847 |
| `tp4_revision_r2.py` | `fourier_coeff` | 19–20 | 29–37 |
| `tp4_revision_r2.py` | `fourier_value` | 22–27 | 40–60 |
| `tp4_revision_r2.py` | `dynamics` | 29–44 | 63–118 |
| `tp4_revision_r2.py` | `main` | 46–119 | 121–433 |
| `verificar_informe_r2.py` | `spline_natural` | 15–25 | 16–60 |
| `exportar_polinomios_r2.py` | `rounded` | 12–13 | 26–35 |
| `exportar_polinomios_r2.py` | `natural_coefficients` | 15–27 | 38–68 |
| `exportar_polinomios_r2.py` | `hermite_coefficients` | 29–34 | 71–88 |
| `exportar_polinomios_r2.py` | `main` | 36–115 | 91–242 |
| `figuras_informe_r2.py` | `save` | 18–19 | 64–72 |
| `figuras_informe_r2.py` | `plane` | 20–21 | 75–85 |
| `figuras_informe_r2.py` | `mapview` | 22–23 | 88–100 |

## Archivos nuevos para organizar y comprobar la entrega

`ejecutar_tp4.py` selecciona el modo y comprueba entradas. `Codigo Python/comprobar_entrega.py` recalcula y compara contra los resultados del informe. `Codigo Python/salidas_r2.py` prepara las entradas de las figuras, lee los cuadros de A/B y comprueba las doce imágenes. Son archivos de apoyo de esta entrega; no tienen un número de línea equivalente en el documento histórico de parámetros.

Las líneas se verificaron el 8 de septiembre de 2026. Si se edita un archivo, buscar también el nombre de la función y del parámetro. `VERSION_ENTREGA.json` identifica los módulos con huellas SHA-256.
