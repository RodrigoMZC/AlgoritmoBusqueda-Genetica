import heapq
import config

def heuristica(a, b):
    """Calcula la distancia Manhattan entre a y b."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def encontrar_camino(inicio, meta, obstaculos):
    """
    Algoritmo A* genérico.
    Retorna: Lista de tuplas [(x,y), (x,y)...] o [] si falla.
    """
    frontera = []
    heapq.heappush(frontera, (0, inicio[0], inicio[1]))
    
    vino_de = {}
    costo_g = {inicio: 0}
    
    while frontera:
        _, actual_x, actual_y = heapq.heappop(frontera)
        actual = (actual_x, actual_y)
        
        if actual == meta:
            return reconstruir_camino(vino_de, inicio, meta)

        # Vecinos: Arriba, Abajo, Izquierda, Derecha
        vecinos = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        
        for dx, dy in vecinos:
            nx, ny = actual_x + dx, actual_y + dy
            proximo = (nx, ny)

            # Verificar límites del grid (definidos en config)
            dentro_x = 0 <= nx < config.GRID_ANCHO
            dentro_y = 0 <= ny < config.GRID_ALTO
            
            if dentro_x and dentro_y and proximo not in obstaculos:
                nuevo_costo = costo_g[actual] + 1
                
                if proximo not in costo_g or nuevo_costo < costo_g[proximo]:
                    costo_g[proximo] = nuevo_costo
                    prioridad = nuevo_costo + heuristica(proximo, meta)
                    heapq.heappush(frontera, (prioridad, nx, ny))
                    vino_de[proximo] = actual
                    
    return [] # Camino no encontrado

def reconstruir_camino(vino_de, inicio, meta):
    actual = meta
    camino = []
    while actual != inicio:
        camino.append(actual)
        actual = vino_de[actual]
    camino.reverse()
    return camino