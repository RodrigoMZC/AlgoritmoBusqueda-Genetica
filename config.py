# --- DIMENSIONES DEL GRID ---
GRID_ANCHO = 24
GRID_ALTO = 24
TAMANO_CELDA = 25
MARGEN = 1

VENTANA_ANCHO = GRID_ANCHO * (TAMANO_CELDA + MARGEN) + MARGEN
VENTANA_ALTO = GRID_ALTO * (TAMANO_CELDA + MARGEN) + MARGEN

# --- JUEGO ---
FPS = 60
CANTIDAD_OBSTACULOS = 30
CANTIDAD_OBJETIVOS = 10 
VELOCIDAD_ROBOT = 5 

# --- ROBOT ---
START_X = GRID_ANCHO // 2
START_Y = GRID_ALTO // 2
BATERIA_MAXIMA = 200
UMBRAL_RETORNO = 0.25
# --- ANIMACIÓN ---
TIEMPO_RECARGA = 30       # 60 frames = 1 segundo (a 60 FPS)
COLOR_AURA_RECARGA = (0, 255, 255) # Cian / Azul eléctrico brillante

# --- PALETA DE COLORES ---
BACKGROUND_COLOR = (42, 65, 86)        # Fondo de la ventana (detrás del grid)
FRAME_COLOR = (245, 239, 235)          # Color de las celdas vacías (piso)

# Estación y Objetivos
CHARGING_STATION_COLOR = (255, 255, 0) 
OBJETIVO_COLOR = (128, 0, 128)         # Morado

# Obstáculos
OBSTACLE_COLOR = (80, 60, 40)          # Marrón relleno
OBSTACLE_BORDER_COLOR = (40, 30, 20)   # Borde oscuro

# Robot
ROBOT_COLOR = (130, 130, 130)          # Gris metálico
ROBOT_CONTORNO_COLOR = (10, 10, 10)    # Borde casi negro
ROBOT_EMERGENCIA = (255, 100, 0)       # Naranja para batería baja

# Ruta Visual
PATH_LINE_COLOR = (0, 150, 255)        # Azul eléctrico
PATH_LINE_WIDTH = 3

# UI Batería
VERDE_BATERIA = (50, 200, 50)
ROJO_BATERIA = (220, 50, 50)
NEGRO = (0,0,0) # Auxiliar para fondos de barra
BLANCO = (255, 255, 255)