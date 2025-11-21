import threading
import time
import random
import config

class HiloObjetivos(threading.Thread):
    def __init__(self, robot, lista_objetivos, obstaculos, lock_objetivos):
        super().__init__()
        self.robot = robot
        self.lista_objetivos = lista_objetivos
        self.obstaculos = obstaculos
        self.lock = lock_objetivos
        self.ejecutando = True
        self.daemon = True

    def obtener_distancia(self, p1, p2):
        """Distancia Manhattan"""
        return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

    def encontrar_mejor_fuga(self, ox, oy, robot_x, robot_y):
        """
        Busca la mejor posición para huir dentro del rango de movimiento.
        Retorna (nuevo_x, nuevo_y)
        """
        mejor_pos = (ox, oy)
        max_distancia = self.obtener_distancia((ox, oy), (robot_x, robot_y))
        
        # Direcciones posibles (Arriba, Abajo, Izq, Der)
        direcciones = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        
        # Probamos huir en cada dirección posible
        for dx, dy in direcciones:
            # Intentamos dar hasta PASOS_MAXIMOS_ESCAPE en esa dirección
            pos_actual_x, pos_actual_y = ox, oy
            
            for paso in range(1, config.PASOS_MAXIMOS_ESCAPE + 1):
                nx, ny = pos_actual_x + dx, pos_actual_y + dy
                
                # 1. Validar limites
                dentro_x = 0 <= nx < config.GRID_ANCHO
                dentro_y = 0 <= ny < config.GRID_ALTO
                if not (dentro_x and dentro_y):
                    break # Chocó con el borde del mapa, deja de correr en esta dirección
                
                # 2. Validar obstáculos y cargador
                if (nx, ny) in self.obstaculos or (nx, ny) == (0, 0):
                    break # Chocó con obstáculo, se detiene aquí
                
                # Si la casilla es válida, calculamos si es mejor que donde estábamos
                dist_al_robot = self.obtener_distancia((nx, ny), (robot_x, robot_y))
                
                # Actualizamos la posición temporal para el siguiente paso del bucle
                pos_actual_x, pos_actual_y = nx, ny
                
                # ¿Esta nueva posición me aleja más del robot que la mejor que tenía antes?
                if dist_al_robot > max_distancia:
                    max_distancia = dist_al_robot
                    mejor_pos = (nx, ny)
        
        return mejor_pos

    def run(self):
        while self.ejecutando:
            time.sleep(config.TIEMPO_MOVIMIENTO_OBJETIVOS)
            
            with self.lock:
                nuevas_posiciones = []
                robot_pos = (self.robot.x, self.robot.y)
                
                # Para evitar que dos objetivos salten a la misma casilla, llevamos un registro
                posiciones_ocupadas = set(self.lista_objetivos) 
                # Nota: Esto es una aproximación, para ser perfectos deberíamos actualizar
                # el set paso a paso, pero para efectos visuales funciona bien.

                for (ox, oy) in self.lista_objetivos:
                    distancia_actual = self.obtener_distancia((ox, oy), robot_pos)
                    
                    # Si el robot está lejos, no se mueve
                    if distancia_actual > config.DISTANCIA_HUIDA:
                        nuevas_posiciones.append((ox, oy))
                        continue
                    
                    # Lógica de huida inteligente
                    nuevo_x, nuevo_y = self.encontrar_mejor_fuga(ox, oy, self.robot.x, self.robot.y)
                    
                    # Verificar que no saltamos encima de otro objetivo que ya se movió
                    # (Pequeña validación extra para evitar superposición masiva)
                    if (nuevo_x, nuevo_y) in nuevas_posiciones:
                        # Si la mejor posición ya está tomada por un compañero, nos quedamos quietos
                        # o intentamos movernos solo 1 paso random (lógica simple de fallback)
                        nuevas_posiciones.append((ox, oy))
                    else:
                        nuevas_posiciones.append((nuevo_x, nuevo_y))
                
                # Actualizar lista original
                self.lista_objetivos.clear()
                self.lista_objetivos.extend(nuevas_posiciones)

    def detener(self):
        self.ejecutando = False