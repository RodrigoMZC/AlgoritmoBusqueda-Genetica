# config.py

# --- DIMENSIONES DEL GRID ---
GRID_ANCHO = 24
GRID_ALTO = 24
TAMANO_CELDA = 25
MARGEN = 1

VENTANA_ANCHO = GRID_ANCHO * (TAMANO_CELDA + MARGEN) + MARGEN
VENTANA_ALTO = GRID_ALTO * (TAMANO_CELDA + MARGEN) + MARGEN

# --- JUEGO ---
FPS = 60
CANTIDAD_OBSTACULOS = 80
CANTIDAD_OBJETIVOS = 10
VELOCIDAD_ROBOT = 5 

# --- ROBOT ---
START_X = GRID_ANCHO // 2
START_Y = GRID_ALTO // 2
BATERIA_MAXIMA = 200
UMBRAL_RETORNO = 0.25

# --- ANIMACIÓN ---
TIEMPO_RECARGA = 60        
COLOR_AURA_RECARGA = (0, 255, 255) 

# --- CONFIGURACIÓN DE ESCAPE (NUEVO: ESTO FALTABA) ---
DISTANCIA_HUIDA = 5               # Distancia a la que el objetivo siente miedo
TIEMPO_MOVIMIENTO_OBJETIVOS = 0.5 # Segundos que esperan antes de moverse de nuevo

# --- PALETA DE COLORES ---
BACKGROUND_COLOR = (42, 65, 86)        
FRAME_COLOR = (245, 239, 235)          

# Estación y Objetivos
CHARGING_STATION_COLOR = (255, 255, 0) 
OBJETIVO_COLOR = (128, 0, 128)         

# Obstáculos
OBSTACLE_COLOR = (80, 60, 40)          
OBSTACLE_BORDER_COLOR = (40, 30, 20)   

# Robot
ROBOT_COLOR = (130, 130, 130)          
ROBOT_CONTORNO_COLOR = (10, 10, 10)    
ROBOT_EMERGENCIA = (255, 100, 0)       

# Ruta Visual
PATH_LINE_COLOR = (0, 150, 255)        
PATH_LINE_WIDTH = 3

# UI Batería
VERDE_BATERIA = (50, 200, 50)
ROJO_BATERIA = (220, 50, 50)

# Básicos
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)

# --- CONFIGURACIÓN DE ESCAPE MEJORADA ---
DISTANCIA_HUIDA = 8               # Aumentamos: Sienten miedo desde más lejos
TIEMPO_MOVIMIENTO_OBJETIVOS = 0.3 # Se mueven más rápido
PASOS_MAXIMOS_ESCAPE = 3          # Cuántos cuadros pueden correr en un turno