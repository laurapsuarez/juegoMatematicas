# ============================================================
#  config.py  —  Constantes globales del proyecto
#  Cambia aquí cualquier parámetro sin tocar el resto del código
# ============================================================

# --- Ventana / Cámara ---
WINDOW_W = 640
WINDOW_H = 480

# --- Detección de mano ---
PINCH_THRESHOLD       = 0.07   # distancia normalizada pulgar-índice para dibujar
MAX_HANDS             = 1
DETECTION_CONFIDENCE  = 0.7
TRACKING_CONFIDENCE   = 0.5
POINT_BUFFER_SIZE     = 6      # suavizado del trazo

# --- Modelo ---
MODEL_PATH = "mnist_model.h5"  # relativo a la carpeta del proyecto

# --- Juego ---
TIME_LIMIT        = 15   # segundos por operación
FEEDBACK_DURATION = 2    # segundos que se muestra el feedback
INITIAL_LIVES     = 5
POINTS_PER_LEVEL  = 10   # base de puntos (se multiplica por nivel)
SCORE_PER_LEVEL   = 30   # puntos acumulados necesarios para subir de nivel
