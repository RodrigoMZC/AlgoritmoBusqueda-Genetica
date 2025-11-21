import config
import random

def generar_obstaculos():
    """Crea el mapa de obstaculos aleatorio"""
    obstaculos = set()
    # Zonas prohibidas para obstaculos: Cargador y Posición inicial del robot
    zonas_seguras = [(0, 0), (config.START_X, config.START_Y)]
    
    while len(obstaculos) < config.CANTIDAD_OBSTACULOS:
        x = random.randint(0, config.GRID_ANCHO - 1)
        y = random.randint(0, config.GRID_ALTO - 1)
        if (x, y) not in zonas_seguras:
            obstaculos.add((x, y))
    return obstaculos

def generar_lista_objetivos(obstaculos, robot_pos, cantidad):
    """Genera N objetivos que no chocan entre sí ni con muros"""
    objetivos = []
    
    while len(objetivos) < cantidad:
        x = random.randint(0, config.GRID_ANCHO - 1)
        y = random.randint(0, config.GRID_ALTO - 1)
        pos = (x, y)
        
        es_libre = pos not in obstaculos
        es_cargador = pos == (0, 0)
        es_robot = pos == robot_pos
        ya_esta_en_lista = pos in objetivos
        
        if es_libre and not es_cargador and not es_robot and not ya_esta_en_lista:
            objetivos.append(pos)
            
    return objetivos