"""Herramientas de medición y geometría que usamos en el TP4 R2.

Autores del trabajo: Héctor Orlando Crispens, Jeremías Beltramino y
Marcelo Alejandro Weber.

Este módulo reúne el seguimiento visual, el registro sobre el mapa, los modelos
de comparación y la creación y validación de videos. El recorrido completo del
trabajo está en tp4_revision_r2.py; para ejecutarlo usamos ejecutar_tp4.py.

Trabajamos en píxeles del mapa y segundos. Z es una escala relativa sin unidad:
no tenemos una calibración que permita presentarla como una altura en metros.
Los nombres de las funciones se mantienen para relacionarlos con el informe.
Los programas principales de antecedentes no forman parte de esta entrega.
"""

from __future__ import annotations
import csv
from dataclasses import dataclass
from pathlib import Path
import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Partimos de la ubicación del archivo, no de la carpeta desde la que se abre
# la terminal. Manteniendo esta estructura, la entrega puede moverse de equipo.
ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "Enunciado"
OUTPUT_DIR = ROOT / "imagenes"
DATA_DIR = ROOT / "Codigo Python" / "resultados"
VIDEO_PATH = INPUT_DIR / "vuelo_dron.mp4"
MAP_PATH = INPUT_DIR / "mapa_satelital_completo.jpg"
# Tamaño de los cuadros sintetizados: 600 x 600 píxeles.
FRAME_SIZE = 600
# Pedimos 32 nodos para comparar los modelos sobre los mismos datos.
NODE_COUNT = 32
# Grado 9 significa diez coeficientes; no un polinomio de grado 31.
GLOBAL_DEGREE = 9
# Referencia del original: 30 cuadros = 1 s a 30 fps. R2 pasa también
# el literal 30 cuando se solicita volver a medir el original.
ANCHOR_INTERVAL_ORIGINAL = 30
# En los videos nuevos usamos 60 cuadros = 2 s a 30 fps.
ANCHOR_INTERVAL_VALIDATION = 60


@dataclass
class VideoInfo:
    """Datos básicos que leemos del archivo de video.

    fps es la cantidad de cuadros por segundo; frame_count cuenta las imágenes.
    width y height se expresan en píxeles. Usamos fps para pasar del índice de
    cuadro al tiempo: t = índice / fps. El primer índice es cero.
    """

    fps: float
    frame_count: int
    width: int
    height: int


@dataclass
class TrackResult:
    """Series obtenidas al registrar un video sobre el mapa.

    Cada arreglo tiene una muestra por cuadro. time está en segundos; map_x y
    map_y son coordenadas del mapa, con Y hacia abajo. x e y son coordenadas
    relativas al inicio, con Y cartesiana hacia arriba. z es la escala dividida
    por la escala inicial, y rotation_deg es el ángulo en grados del registro.
    valid_points e inliers son conteos; en un anclaje corresponden al registro
    al mapa. anchor_error compara la predicción y el anclaje, en píxeles del
    mapa; NaN indica que ese cuadro no tuvo un anclaje programado.
    """

    time: np.ndarray
    map_x: np.ndarray
    map_y: np.ndarray
    x: np.ndarray
    y: np.ndarray
    z: np.ndarray
    rotation_deg: np.ndarray
    valid_points: np.ndarray
    inliers: np.ndarray
    anchor_error: np.ndarray


@dataclass
class ValidationResult:
    """Comparación entre el vuelo programado y el recuperado del video.

    intended_* guarda lo que se pidió al sintetizador; measured contiene lo
    que midió el registro visual. position_rmse está en píxeles del mapa y
    z_rmse no tiene unidad. Las medias de rapidez están en px/s. Los campos
    terminados en cv son desviación estándar / media, sin multiplicar por 100.
    Un error pequeño frente al vuelo programado indica consistencia de esta
    prueba; no equivale a una precisión física calibrada con GPS.
    """

    label: str
    intended_time: np.ndarray
    intended_x: np.ndarray
    intended_y: np.ndarray
    intended_z: np.ndarray
    measured: TrackResult
    position_rmse: float
    z_rmse: float
    intended_speed_mean: float
    intended_speed_cv: float
    measured_speed_mean: float
    measured_speed_cv: float


def prepare_directories() -> None:
    """Crear las carpetas de salida si todavía no existen.

    parents=True permite crear los directorios intermedios. exist_ok=True
    permite repetir la ejecución. Los resultados nuevos se guardan dentro
    de esta copia de la entrega, sin rutas personales de una computadora.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def read_video_info(path: Path) -> VideoInfo:
    """Leer fps, cantidad de cuadros y tamaño, y cerrar el archivo.

    path es la ruta al video. Devolvemos un VideoInfo. Si el archivo no abre
    o no informa una frecuencia positiva, detenemos el proceso: sin fps no
    podemos asociar correctamente cada posición con su tiempo.
    """
    # OpenCV trabaja con una captura que hay que liberar después de leer.
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise FileNotFoundError(f"No se pudo abrir el video: {path}")
    fps = float(capture.get(cv2.CAP_PROP_FPS))
    if fps <= 0:
        capture.release()
        raise RuntimeError(f"El video no informa una frecuencia valida: {path}")
    info = VideoInfo(
        fps=fps,
        frame_count=int(capture.get(cv2.CAP_PROP_FRAME_COUNT)),
        width=int(capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
        height=int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT)),
    )
    capture.release()
    return info


def homogeneous(affine: np.ndarray) -> np.ndarray:
    """Completar una transformación afín 2 x 3 como matriz 3 x 3.

    Agregamos la fila [0, 0, 1]. Así podemos componer traslación, rotación y
    escala mediante productos de matrices, usando puntos [x, y, 1]. No se
    agrega una dimensión física al vuelo: es una representación algebraica.
    """
    transform = np.eye(3, dtype=np.float64)
    transform[:2] = affine
    return transform


def transform_points(transform: np.ndarray, points: np.ndarray) -> np.ndarray:
    """Aplicar una matriz homogénea a un conjunto de puntos 2D.

    transform tiene forma (3, 3) y points tiene forma (N, 2). Armamos los
    vectores [x, y, 1], multiplicamos y volvemos a coordenadas cartesianas.
    El resultado tiene forma (N, 2), en el sistema de destino de la matriz.
    """
    # Las columnas representan puntos para que el producto matricial aplique
    # la misma transformación a todos en una sola operación.
    points_h = np.column_stack((points, np.ones(len(points), dtype=float))).T
    projected = transform @ points_h
    return (projected[:2] / projected[2]).T


class MapRegistrar:
    """Combinar seguimiento entre cuadros y referencias directas al mapa.

    Lucas–Kanade mide movimientos entre imágenes vecinas. SIFT y FLANN
    permiten relacionar un cuadro con el mapa completo. En ambos casos
    estimamos una similitud 2D robusta, pero los filtros y sus umbrales son
    distintos. Los anclajes reducen la acumulación de error del seguimiento.
    """

    def __init__(self, satellite_gray: np.ndarray) -> None:
        """Preparar el detector y los descriptores del mapa una sola vez.

        satellite_gray es una imagen de un canal. Cada descriptor resume la
        apariencia alrededor de una característica; no es su posición XY.
        Guardar los descriptores evita recalcularlos para cada cuadro.
        """
        self.satellite_gray = satellite_gray
        # SIFT admite hasta 18 000 características y rechaza bajo contraste con 0.02.
        # Es otra detección: no reemplaza las 700 esquinas del seguimiento vecino.
        self.sift = cv2.SIFT_create(nfeatures=18000, contrastThreshold=0.02)
        self.map_keypoints, self.map_descriptors = self.sift.detectAndCompute(
            satellite_gray, None
        )
        if self.map_descriptors is None:
            raise RuntimeError("No se detectaron descriptores suficientes en el mapa.")
        # FLANN busca vecinos entre descriptores. algorithm=1 elige KD-tree;
        # cinco árboles y 70 comprobaciones regulan el esfuerzo de búsqueda.
        self.matcher = cv2.FlannBasedMatcher(
            dict(algorithm=1, trees=5), dict(checks=70)
        )

    def register_to_map(self, gray: np.ndarray) -> tuple[np.ndarray, int, int]:
        """Estimar la transformación desde un cuadro al mapa.

        gray es el cuadro en escala de grises. Buscamos correspondencias de
        apariencia, descartamos las ambiguas y aplicamos RANSAC. Devolvemos la
        matriz homogénea cuadro -> mapa, el número de coincidencias aceptadas
        por apariencia y el número de inliers de la transformación.
        Si no alcanzan los puntos o el ajuste falla, lanzamos RuntimeError.
        """
        keypoints, descriptors = self.sift.detectAndCompute(gray, None)
        if descriptors is None or len(keypoints) < 8:
            raise RuntimeError("El cuadro no contiene descriptores suficientes.")
        # Pedimos dos vecinos por descriptor para comparar el mejor con el segundo.
        # La distancia mide diferencia de apariencia, no distancia sobre el mapa.
        pairs = self.matcher.knnMatch(descriptors, self.map_descriptors, k=2)
        # Aceptamos el mejor sólo si su distancia es menor que 0.72 veces la
        # segunda. Ejemplo: 50 pasa frente a 80 porque 50 < 57.6; 70 no pasa.
        good = [
            first for first, second in pairs if first.distance < 0.72 * second.distance
        ]
        if len(good) < 8:
            raise RuntimeError(f"Registro insuficiente: {len(good)} correspondencias.")
        # source está en el cuadro y target en el mapa. Este orden determina
        # la dirección de la transformación y la unidad del error de reproyección.
        source = np.float32([keypoints[m.queryIdx].pt for m in good])
        target = np.float32([self.map_keypoints[m.trainIdx].pt for m in good])
        # estimateAffinePartial2D estima una similitud: traslación, rotación y
        # una escala común. Son cuatro grados de libertad, no una afín general.
        affine, mask = cv2.estimateAffinePartial2D(
            source,
            target,
            method=cv2.RANSAC,
            # Aquí el umbral es 2 píxeles DEL MAPA, con hasta 3000 iteraciones.
            # No confundirlo con 1.5 px entre cuadros o con el retorno menor que 0.6.
            ransacReprojThreshold=2.0,
            maxIters=3000,
            confidence=0.995,
        )
        # Exigimos ocho inliers para aceptar el registro. Es un control de
        # respaldo elegido en el código; no el mínimo algebraico de una similitud.
        if affine is None or mask is None or int(mask.sum()) < 8:
            raise RuntimeError("No se pudo estimar un anclaje robusto contra el mapa.")
        return (homogeneous(affine), len(good), int(mask.sum()))

    @staticmethod
    def interframe_transform(
        previous_gray: np.ndarray, gray: np.ndarray
    ) -> tuple[np.ndarray, int, int]:
        """Seguir puntos del cuadro anterior al actual y estimar su movimiento.

        Las entradas son dos imágenes consecutivas en grises. Primero detectamos
        esquinas; luego hacemos el seguimiento de ida y de vuelta. Conservamos
        los retornos consistentes y ajustamos una similitud con RANSAC.
        La salida es (matriz anterior -> actual, puntos válidos, inliers).
        Los dos conteos pueden ser diferentes. Las tolerancias se expresan en
        píxeles del cuadro, no en píxeles del mapa ni en metros.
        """
        # Volvemos a detectar en el cuadro anterior de cada pareja. Una esquina
        # es una zona con cambios de intensidad útiles en más de una dirección.
        points = cv2.goodFeaturesToTrack(
            previous_gray,
            # 700 es un máximo, no una cantidad garantizada ni una meta de inliers.
            maxCorners=700,
            # El umbral 0.01 es relativo a la mejor respuesta de esquina de la imagen.
            qualityLevel=0.01,
            # Separación mínima de 8 px entre esquinas, para evitar amontonarlas.
            minDistance=8,
            # Bloque 7 x 7 para calcular la respuesta local de esquina.
            blockSize=7,
            # False selecciona el criterio Shi–Tomasi; no usamos Harris.
            useHarrisDetector=False,
        )
        if points is None or len(points) < 8:
            raise RuntimeError("No hay puntos suficientes para Lucas-Kanade.")
        # Ida: buscamos dónde aparece cada punto en el cuadro siguiente.
        # La hipótesis local de Lucas–Kanade es que la intensidad cambia poco
        # al seguir el movimiento. Su aproximación conduce a mínimos cuadrados.
        next_points, status_forward, _ = cv2.calcOpticalFlowPyrLK(
            previous_gray,
            gray,
            points,
            None,
            # Vecindad 31 x 31 px por punto. No impone un desplazamiento máximo de 31.
            winSize=(31, 31),
            # maxLevel=4 permite los índices 0,1,2,3,4: hasta cinco niveles.
            maxLevel=4,
            # Terminamos por 40 iteraciones O por corrección menor que la tolerancia
            # 0.001. El operador | combina banderas. No garantiza error final de 0.001 px.
            criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 0.001),
        )
        if next_points is None or status_forward is None:
            raise RuntimeError(
                "Lucas-Kanade no devolvio correspondencias hacia adelante."
            )
        # Vuelta: intentamos regresar desde el punto encontrado al cuadro anterior.
        # Usamos la misma ventana, pirámide y criterio de parada que en la ida.
        back_points, status_backward, _ = cv2.calcOpticalFlowPyrLK(
            gray,
            previous_gray,
            next_points,
            None,
            winSize=(31, 31),
            maxLevel=4,
            criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 0.001),
        )
        if back_points is None or status_backward is None:
            raise RuntimeError("Lucas-Kanade no devolvio correspondencias hacia atras.")
        # reshape deja una fila [x,y] por punto. axis=1 calcula una norma
        # por fila: distancia entre el punto inicial y el recuperado al volver.
        forward_backward = np.linalg.norm(
            points.reshape(-1, 2) - back_points.reshape(-1, 2), axis=1
        )
        # Las tres condiciones deben cumplirse: éxito en la ida, éxito en la
        # vuelta y retorno menor que 0.6 px. El filtro es estricto: 0.60 no pasa.
        valid = (
            status_forward.reshape(-1).astype(bool)
            & status_backward.reshape(-1).astype(bool)
            & (forward_backward < 0.6)
        )
        old = points.reshape(-1, 2)[valid]
        new = next_points.reshape(-1, 2)[valid]
        if len(old) < 8:
            raise RuntimeError("Quedaron pocos puntos luego del control ida-vuelta.")
        # Ahora buscamos un movimiento común entre los puntos que pasaron el
        # filtro. RANSAC prueba hipótesis y tolera algunas correspondencias atípicas.
        affine, mask = cv2.estimateAffinePartial2D(
            old,
            new,
            method=cv2.RANSAC,
            # 1.5 px es el umbral de reproyección en el cuadro de destino.
            # Es un segundo control, distinto del retorno de Lucas–Kanade.
            ransacReprojThreshold=1.5,
            # 2000 limita las hipótesis de RANSAC; no son iteraciones de Lucas–Kanade.
            maxIters=2000,
            # Confianza solicitada 0.995 = 99.5 %. Es un parámetro de la búsqueda,
            # no un porcentaje medido de exactitud del recorrido.
            confidence=0.995,
        )
        if affine is None or mask is None or int(mask.sum()) < 8:
            raise RuntimeError("No se pudo estimar el movimiento global entre cuadros.")
        return (homogeneous(affine), len(old), int(mask.sum()))

    def track_video(self, path: Path, anchor_interval: int) -> TrackResult:
        """Recuperar el centro y la escala de todos los cuadros de un video.

        path señala el video y anchor_interval indica cada cuántos cuadros
        hacemos un registro directo al mapa. El primero y el último también
        se registran directamente. Si falla un paso de Lucas–Kanade, intentamos
        recuperar ese cuadro con un registro al mapa fuera del calendario.
        Devolvemos un TrackResult. La escala inicial se usa como referencia
        para Z, por eso el primer valor de Z es uno.
        """
        info = read_video_info(path)
        capture = cv2.VideoCapture(str(path))
        ok, first = capture.read()
        if not ok:
            capture.release()
            raise RuntimeError(f"No se pudo leer el primer cuadro de {path}")
        previous_gray = cv2.cvtColor(first, cv2.COLOR_BGR2GRAY)
        # El primer registro establece el sistema de referencia del mapa.
        frame_to_map, matches, inliers = self.register_to_map(previous_gray)
        centers: list[np.ndarray] = []
        scales: list[float] = []
        rotations: list[float] = []
        valid_counts: list[int] = []
        inlier_counts: list[int] = []
        anchor_errors: list[float] = []

        def record(
            transform: np.ndarray,
            valid_count: int,
            inlier_count: int,
            anchor_error: float,
        ) -> None:
            """Guardar una muestra a partir de la transformación cuadro -> mapa.

            Proyectamos el centro y dos puntos separados 100 px sobre los ejes.
            Las longitudes proyectadas permiten recuperar la escala; el vector
            horizontal también permite calcular el ángulo. Las listas pertenecen
            a track_video y se convierten en arreglos al terminar el recorrido.
            """
            center_x = (info.width - 1) / 2.0
            center_y = (info.height - 1) / 2.0
            # Los puntos de prueba separados 100 px permiten medir el cambio de
            # escala sin depender de un punto detectado en particular.
            probes = np.array(
                [
                    [center_x, center_y],
                    [center_x + 100.0, center_y],
                    [center_x, center_y + 100.0],
                ],
                dtype=float,
            )
            projected = transform_points(transform, probes)
            center, right, down = projected
            vector_x = right - center
            vector_y = down - center
            centers.append(center)
            scales.append(
                float(
                    0.5 * (np.linalg.norm(vector_x) + np.linalg.norm(vector_y)) / 100.0
                )
            )
            rotations.append(float(np.degrees(np.arctan2(vector_x[1], vector_x[0]))))
            valid_counts.append(valid_count)
            inlier_counts.append(inlier_count)
            anchor_errors.append(anchor_error)

        record(frame_to_map, matches, inliers, 0.0)
        for index in range(1, info.frame_count):
            ok, frame = capture.read()
            if not ok:
                capture.release()
                raise RuntimeError(f"No se pudo leer el cuadro {index} de {path}")
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            try:
                old_to_new, valid_count, inlier_count = self.interframe_transform(
                    previous_gray, gray
                )
                # old_to_new transforma anterior -> actual. Para ubicar un punto del
                # cuadro actual en el mapa primero necesitamos actual -> anterior.
                # Por eso invertimos y componemos: anterior_a_mapa @ actual_a_anterior.
                predicted = frame_to_map @ np.linalg.inv(old_to_new)
            # Si el seguimiento vecino falla, intentamos reconocer directamente el
            # cuadro en el mapa. Si eso también falla, la ejecución se interrumpe.
            except RuntimeError:
                predicted, valid_count, inlier_count = self.register_to_map(gray)
            # NaN significa que no se midió una corrección de anclaje en ese cuadro.
            anchor_error = np.nan
            # El resto cero identifica múltiplos del período; agregamos el último
            # cuadro aunque no sea múltiplo. El primero ya se trató antes del bucle.
            if index % anchor_interval == 0 or index == info.frame_count - 1:
                anchored, matches, map_inliers = self.register_to_map(gray)
                center_point = np.array(
                    [[(info.width - 1) / 2.0, (info.height - 1) / 2.0]]
                )
                predicted_center = transform_points(predicted, center_point)[0]
                anchored_center = transform_points(anchored, center_point)[0]
                # Esta distancia compara la predicción con el anclaje del mismo centro.
                # No es un error contra una posición real externa conocida.
                anchor_error = float(np.linalg.norm(predicted_center - anchored_center))
                frame_to_map = anchored
                # En los cuadros anclados guardamos los conteos del registro al mapa.
                # Por eso no se comparan directamente con los conteos de esquinas vecinas.
                valid_count = matches
                inlier_count = map_inliers
            else:
                frame_to_map = predicted
            record(frame_to_map, valid_count, inlier_count, anchor_error)
            previous_gray = gray
        capture.release()
        centers_array = np.asarray(centers)
        scales_array = np.asarray(scales)
        map_x = centers_array[:, 0]
        map_y = centers_array[:, 1]
        return TrackResult(
            time=np.arange(len(map_x), dtype=float) / info.fps,
            map_x=map_x,
            map_y=map_y,
            # En el mapa Y crece hacia abajo. Para el plano cartesiano relativo
            # invertimos su signo y ponemos el inicio en (0,0).
            x=map_x - map_x[0],
            y=-(map_y - map_y[0]),
            # Normalizar por la primera escala hace Z[0]=1. No convierte a metros.
            z=scales_array / scales_array[0],
            rotation_deg=np.asarray(rotations),
            valid_points=np.asarray(valid_counts, dtype=int),
            inliers=np.asarray(inlier_counts, dtype=int),
            anchor_error=np.asarray(anchor_errors, dtype=float),
        )


def moving_average(values: np.ndarray, window: int = 7) -> np.ndarray:
    """Promediar una ventana impar de muestras conservando la longitud.

    values es una serie 1D; window cuenta muestras, no píxeles. Para siete
    usamos tres anteriores, la actual y tres posteriores. En los extremos
    repetimos el valor de borde. Esa decisión evita acortar la serie, pero
    influye en la estimación cerca de los extremos. Una ventana <= 1 deja
    una copia sin filtrar; una ventana par mayor que uno se rechaza.
    """
    if window <= 1:
        return values.astype(float).copy()
    if window % 2 == 0:
        raise ValueError("La ventana del promedio movil debe ser impar.")
    half = window // 2
    # Repetimos los valores de borde y luego convolucionamos con pesos
    # iguales cuya suma es uno. Así la salida conserva la cantidad de muestras.
    padded = np.pad(values.astype(float), half, mode="edge")
    return np.convolve(padded, np.ones(window) / window, mode="valid")


def speed_from_xy(
    x: np.ndarray, y: np.ndarray, time: np.ndarray, smooth: bool = False
) -> np.ndarray:
    """Estimar rapidez a partir de posiciones y tiempos.

    x e y están en píxeles del mapa y time en segundos, con al menos tres
    muestras para el esquema de borde usado. Devolvemos una rapidez por
    muestra: sqrt((dx/dt)^2 + (dy/dt)^2). Con smooth=True primero promediamos
    las posiciones en siete cuadros; no promediamos la rapidez ya calculada.
    Esta función explica las dos series de diagnóstico del video original.
    """
    # El orden importa: filtrar X e Y, derivar y calcular el módulo.
    # Promediar la rapidez después produciría otra serie.
    if smooth:
        x = moving_average(x, 7)
        y = moving_average(y, 7)
    return np.hypot(
        # gradient usa diferencias centradas en el interior. edge_order=2
        # solicita un esquema de segundo orden en los dos extremos.
        np.gradient(x, time, edge_order=2),
        np.gradient(y, time, edge_order=2),
    )


def segment_speed(x: np.ndarray, y: np.ndarray, time: np.ndarray) -> np.ndarray:
    """Dividir cada distancia entre cuadros por su intervalo temporal.

    Entradas: x, y y time, de igual longitud, con tiempos crecientes.
    La salida tiene N-1 valores, uno por intervalo. Medimos la cuerda entre
    dos posiciones. Aun con arcos iguales, esas cuerdas pueden variar en
    los giros; por eso el coeficiente de variación no es exactamente cero.
    """
    return np.hypot(np.diff(x), np.diff(y)) / np.diff(time)


def coefficient_of_variation(values: np.ndarray) -> float:
    """Calcular la dispersión relativa: desviación estándar / media.

    Usamos la desviación poblacional de NumPy. El resultado no tiene unidad;
    por ejemplo, 0.02 equivale a un 2 %. Si la media es cero, el código
    devuelve cero como convención, no como definición matemática del CV.
    """
    mean = float(np.mean(values))
    return float(np.std(values) / mean) if mean else 0.0


def select_representative_nodes(
    time: np.ndarray, x: np.ndarray, y: np.ndarray, count: int = NODE_COUNT
) -> np.ndarray:
    """Elegir índices aproximadamente equiespaciados por distancia recorrida.

    time, x e y describen las muestras medidas; count es la cantidad pedida.
    Sumamos distancias entre muestras, buscamos objetivos uniformes en ese
    acumulado y elegimos los índices que los alcanzan. Incluimos ambos
    extremos. np.unique evita índices repetidos, de modo que la cantidad
    efectiva puede ser menor que count. No elegimos tiempos equidistantes.
    """
    # Aproximamos el arco con distancias entre posiciones medidas. El ruido
    # de medición también puede influir en esta selección de nodos.
    arc = np.concatenate(([0.0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))))
    # Si no hubo desplazamiento, repartimos índices en el tiempo.
    if arc[-1] == 0:
        return np.linspace(0, len(time) - 1, min(count, len(time)), dtype=int)
    targets = np.linspace(0.0, arc[-1], min(count, len(time)))
    # searchsorted busca el primer acumulado que alcanza cada objetivo.
    # No inventamos observaciones intermedias para completar los nodos.
    indices = np.searchsorted(arc, targets)
    indices = np.clip(indices, 0, len(time) - 1)
    indices[0] = 0
    indices[-1] = len(time) - 1
    return np.unique(indices)


def normalize_time(time: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """Pasar el intervalo de referencia a la variable normalizada [-1, 1].

    reference define el inicio y el final; time contiene los instantes que
    queremos convertir. Usamos la misma referencia para ajustar y evaluar.
    Esto ayuda a trabajar con la base de Chebyshev sin potencias de tiempos
    grandes. El intervalo de referencia debe tener duración positiva.
    """
    # En el inicio resulta -1 y en el final +1; usamos esta misma conversión
    # para los nodos y para todos los instantes de evaluación.
    return 2.0 * (time - reference[0]) / (reference[-1] - reference[0]) - 1.0


def global_chebyshev_fit(
    node_time: np.ndarray,
    node_values: np.ndarray,
    evaluation_time: np.ndarray,
    degree: int = GLOBAL_DEGREE,
) -> np.ndarray:
    """Ajustar un único polinomio por mínimos cuadrados en base Chebyshev.

    node_time y node_values son los datos elegidos; evaluation_time indica
    dónde queremos evaluar el modelo. degree=9 es el grado del TP. Con 32
    nodos hay más ecuaciones que coeficientes: el ajuste no tiene obligación
    de pasar por cada nodo. La salida tiene la forma de evaluation_time.
    Chebyshev cambia la base utilizada para calcular, no el grado del modelo.
    """
    degree = min(degree, len(node_time) - 1)
    node_normalized = normalize_time(node_time, node_time)
    evaluation_normalized = normalize_time(evaluation_time, node_time)
    # chebfit resuelve un ajuste de mínimos cuadrados en la base Chebyshev.
    # La base ayuda al cálculo, pero el modelo sigue siendo un polinomio global.
    coefficients = np.polynomial.chebyshev.chebfit(
        node_normalized, node_values.astype(float), degree
    )
    return np.polynomial.chebyshev.chebval(evaluation_normalized, coefficients)


def local_cubic_interpolation(
    node_time: np.ndarray, node_values: np.ndarray, evaluation_time: np.ndarray
) -> np.ndarray:
    """Evaluar la interpolación cúbica de Hermite usada para comparar.

    Estimamos las pendientes nodales con np.gradient. En cada intervalo
    combinamos los valores y las pendientes de sus dos extremos mediante
    cuatro funciones base. h convierte las pendientes respecto del tiempo
    en pendientes respecto de u. El modelo pasa por los nodos y comparte
    la primera derivada entre tramos; no impone continuidad de la segunda.
    R2 elige spline natural para la síntesis; Hermite sigue en la comparación.
    """
    # Las pendientes se estiman usando los tiempos reales de los nodos,
    # que no están necesariamente espaciados de manera uniforme.
    slopes = np.gradient(node_values.astype(float), node_time)
    result = np.empty_like(evaluation_time, dtype=float)
    intervals = np.clip(
        np.searchsorted(node_time, evaluation_time, side="right") - 1,
        0,
        len(node_time) - 2,
    )
    for interval in range(len(node_time) - 1):
        mask = intervals == interval
        if not np.any(mask):
            continue
        h = node_time[interval + 1] - node_time[interval]
        u = (evaluation_time[mask] - node_time[interval]) / h
        # Las cuatro bases controlan valor y pendiente en los dos extremos.
        # En u=0 recuperamos el primer valor; en u=1, el segundo.
        h00 = 2 * u**3 - 3 * u**2 + 1
        h10 = u**3 - 2 * u**2 + u
        h01 = -2 * u**3 + 3 * u**2
        h11 = u**3 - u**2
        result[mask] = (
            h00 * node_values[interval]
            + h10 * h * slopes[interval]
            + h01 * node_values[interval + 1]
            + h11 * h * slopes[interval + 1]
        )
    return result


def close_curve(
    x: np.ndarray, y: np.ndarray, normalized_time: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Corregir gradualmente la diferencia entre el final y el inicio.

    normalized_time va de cero a uno. Restamos una fracción creciente del
    vector de falta de cierre: el inicio queda fijo y el final coincide
    con él. La corrección modifica la geometría. Cerrar la posición no
    garantiza por sí solo continuidad de las derivadas en la unión.
    """
    # Restamos cero al principio y toda la falta de cierre al final.
    correction_x = normalized_time * (x[-1] - x[0])
    correction_y = normalized_time * (y[-1] - y[0])
    return (x - correction_x, y - correction_y)


def constant_speed_trajectory(
    x_dense: np.ndarray, y_dense: np.ndarray, sample_count: int
) -> tuple[np.ndarray, np.ndarray]:
    """Repartir muestras a distancias acumuladas uniformes sobre una poligonal.

    x_dense e y_dense describen una curva densamente muestreada.
    sample_count fija la cantidad de posiciones de salida. Aproximamos
    el arco sumando cuerdas pequeñas y usamos interpolación lineal para
    invertir distancia -> posición. Quitamos distancias repetidas porque
    np.interp necesita abscisas crecientes. Se presupone longitud positiva.
    """
    # Una malla densa permite aproximar mejor la longitud de arco.
    # R2 compara 6000, 12000, 24000 y 48000 muestras antes de usar 24000.
    arc = np.concatenate(
        ([0.0], np.cumsum(np.hypot(np.diff(x_dense), np.diff(y_dense))))
    )
    # Eliminamos incrementos prácticamente nulos para que la inversión
    # del acumulado tenga abscisas crecientes.
    keep = np.concatenate(([True], np.diff(arc) > 1e-09))
    arc = arc[keep]
    x_dense = x_dense[keep]
    y_dense = y_dense[keep]
    desired = np.linspace(0.0, arc[-1], sample_count)
    return (np.interp(desired, arc, x_dense), np.interp(desired, arc, y_dense))


def smooth_closed_curve(
    x: np.ndarray, y: np.ndarray, harmonics: int = 8
) -> tuple[np.ndarray, np.ndarray]:
    """Filtrar una curva cerrada conservando sus primeros armónicos.

    Primero la muestreamos uniformemente por arco. Quitamos el extremo
    duplicado antes de la FFT, anulamos las frecuencias altas y reconstruimos.
    Reponemos el cierre y trasladamos la curva para conservar el punto inicial.
    La curva resultante se aparta de la original: ese costo se mide en R2.
    El valor predeterminado es 8; R2 pasa 16 explícitamente para el caso 4.
    """
    x_uniform, y_uniform = constant_speed_trajectory(x, y, len(x))
    # El primer y el último punto representan la misma fase: excluimos
    # el último antes de transformar para no duplicar esa observación.
    x_periodic = x_uniform[:-1]
    y_periodic = y_uniform[:-1]
    x_spectrum = np.fft.rfft(x_periodic)
    y_spectrum = np.fft.rfft(y_periodic)
    # Dejamos el término medio y los armónicos 1 a harmonics. La frecuencia
    # alta suele exigir más aceleración y jerk, además de representar giros finos.
    x_spectrum[harmonics + 1 :] = 0
    y_spectrum[harmonics + 1 :] = 0
    x_uniform = np.append(np.fft.irfft(x_spectrum, n=len(x_periodic)), 0.0)
    y_uniform = np.append(np.fft.irfft(y_spectrum, n=len(y_periodic)), 0.0)
    x_uniform[-1] = x_uniform[0]
    y_uniform[-1] = y_uniform[0]
    x_uniform += x[0] - x_uniform[0]
    y_uniform += y[0] - y_uniform[0]
    x_uniform[-1] = x_uniform[0]
    y_uniform[-1] = y_uniform[0]
    return (x_uniform, y_uniform)


def render_video(
    path: Path,
    satellite: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    z: np.ndarray,
    fps: float,
    label: str,
) -> None:
    """Crear un video recortando el mapa según las posiciones programadas.

    satellite es la imagen BGR del mapa. x e y son centros en píxeles del
    mapa; z controla la escala del recorte. Los tres arreglos deben tener
    igual longitud. fps fija la frecuencia y label se imprime sobre cada
    cuadro. El archivo de salida es MP4, 600 x 600 px, con códec mp4v.
    Una Z mayor muestra una región más amplia del mapa. No simulamos aquí
    relieve, perspectiva completa ni dinámica de una cámara real.
    """
    if not len(x) == len(y) == len(z):
        raise ValueError("X, Y y Z deben tener igual cantidad de muestras.")
    # mp4v es el códec solicitado al backend de OpenCV. La disponibilidad
    # del codificador depende de la instalación; comprobamos que abra.
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (FRAME_SIZE, FRAME_SIZE)
    )
    if not writer.isOpened():
        raise RuntimeError(f"No se pudo crear el video: {path}")
    center = (FRAME_SIZE - 1) / 2.0
    for index, (map_x, map_y, scale) in enumerate(zip(x, y, z)):
        # El límite de escala protege el recorte. R2 comprueba previamente
        # que la Z del spline queda dentro de (0.5,1.6), sin activar el recorte.
        scale = float(np.clip(scale, 0.5, 1.6))
        # La matriz relaciona un píxel del cuadro de salida con un píxel del
        # mapa. El centro de salida debe ir exactamente al centro programado.
        destination_to_source = np.array(
            [
                [scale, 0.0, map_x - scale * center],
                [0.0, scale, map_y - scale * center],
            ],
            dtype=np.float32,
        )
        frame = cv2.warpAffine(
            satellite,
            destination_to_source,
            (FRAME_SIZE, FRAME_SIZE),
            # WARP_INVERSE_MAP indica que ya pasamos salida -> origen.
            # La interpolación es bilineal; fuera del mapa rellenamos con negro.
            flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0),
        )
        # La banda superior identifica caso, tiempo y escala en cada cuadro.
        cv2.rectangle(frame, (0, 0), (FRAME_SIZE, 34), (0, 0, 0), -1)
        cv2.putText(
            frame,
            f"{label} | t={index / fps:05.2f} s | Z={scale:.3f}",
            (10, 23),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.52,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )
        writer.write(frame)
    writer.release()


def validate_video(
    label: str,
    path: Path,
    intended_time: np.ndarray,
    intended_x: np.ndarray,
    intended_y: np.ndarray,
    intended_z: np.ndarray,
    registrar: MapRegistrar,
) -> ValidationResult:
    """Volver a medir el video generado y compararlo con lo programado.

    Las series intended_* contienen la trayectoria que recibió render_video.
    El registrar recupera otra trayectoria desde los píxeles del MP4. Luego
    calculamos RMSE de posición, RMSE de Z y dispersión de rapidez por cuerda.
    Aquí los anclajes son cada 60 cuadros. La función alinea el prefijo común;
    el programa principal R2 además exige que estén todos los cuadros.
    No usamos el promedio móvil del diagnóstico para estas métricas.
    """
    # La validación usa de nuevo el registro visual. No copiamos las
    # posiciones programadas para hacerlas pasar por posiciones medidas.
    measured = registrar.track_video(path, ANCHOR_INTERVAL_VALIDATION)
    # La función trabaja con el prefijo común; el main de R2 comprueba
    # después que el video medido tenga todos los cuadros esperados.
    count = min(len(intended_time), len(measured.time))
    intended_time = intended_time[:count]
    intended_x = intended_x[:count]
    intended_y = intended_y[:count]
    intended_z = intended_z[:count]
    measured_x = measured.map_x[:count]
    measured_y = measured.map_y[:count]
    measured_z = measured.z[:count]
    # Calculamos rapidez por intervalos, sin el promedio móvil del original.
    intended_speed = segment_speed(intended_x, intended_y, intended_time)
    measured_speed = segment_speed(measured_x, measured_y, measured.time[:count])
    return ValidationResult(
        label=label,
        intended_time=intended_time,
        intended_x=intended_x,
        intended_y=intended_y,
        intended_z=intended_z,
        measured=measured,
        position_rmse=float(
            # RMSE XY: raíz del promedio de dx²+dy². Se expresa en píxeles
            # del mapa; el error Z se informa por separado porque no tiene esa unidad.
            np.sqrt(
                np.mean((measured_x - intended_x) ** 2 + (measured_y - intended_y) ** 2)
            )
        ),
        z_rmse=float(np.sqrt(np.mean((measured_z - intended_z) ** 2))),
        intended_speed_mean=float(np.mean(intended_speed)),
        intended_speed_cv=coefficient_of_variation(intended_speed),
        measured_speed_mean=float(np.mean(measured_speed)),
        measured_speed_cv=coefficient_of_variation(measured_speed),
    )


# Al abrir este módulo como programa, también ponemos en marcha la entrega.
# Sus funciones siguen disponibles cuando lo importamos desde R2.
if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(ROOT))
    from ejecutar_tp4 import main as ejecutar_entrega

    ejecutar_entrega()
