import pygame
import sys
import threading
import config
import logic
import algorithm as astar
from player import Robot
from threads import HiloObjetivos

def obtener_centro_celda(grid_x, grid_y):
    x = (config.MARGEN + config.TAMANO_CELDA) * grid_x + config.MARGEN + (config.TAMANO_CELDA // 2)
    y = (config.MARGEN + config.TAMANO_CELDA) * grid_y + config.MARGEN + (config.TAMANO_CELDA // 2)
    return (x, y)

def dibujar_todo(pantalla, obstaculos, robot, objetivo_actual, lista_objetivos, modo_emergencia, lock):
    pantalla.fill(config.BACKGROUND_COLOR)

    # 1. Dibujar Grid y Obstáculos
    for f in range(config.GRID_ALTO):
        for c in range(config.GRID_ANCHO):
            x = (config.MARGEN + config.TAMANO_CELDA) * c + config.MARGEN
            y = (config.MARGEN + config.TAMANO_CELDA) * f + config.MARGEN
            rect = pygame.Rect(x, y, config.TAMANO_CELDA, config.TAMANO_CELDA)

            if (c, f) in obstaculos:
                pygame.draw.rect(pantalla, config.OBSTACLE_COLOR, rect)
                pygame.draw.rect(pantalla, config.OBSTACLE_BORDER_COLOR, rect, 2)
            elif (c, f) == (0, 0):
                pygame.draw.rect(pantalla, config.CHARGING_STATION_COLOR, rect)
            else:
                pygame.draw.rect(pantalla, config.FRAME_COLOR, rect)

    # 2. Dibujar Objetivos (Usando Lock para evitar parpadeos o lecturas a medias)
    with lock:
        for obj in lista_objetivos:
            x = (config.MARGEN + config.TAMANO_CELDA) * obj[0] + config.MARGEN
            y = (config.MARGEN + config.TAMANO_CELDA) * obj[1] + config.MARGEN
            rect = pygame.Rect(x, y, config.TAMANO_CELDA, config.TAMANO_CELDA)
            
            # Si es el que persigue el robot, se ve diferente
            if obj == objetivo_actual:
                color = config.CHARGING_STATION_COLOR if modo_emergencia else config.OBJETIVO_COLOR
                pygame.draw.rect(pantalla, color, rect)
                pygame.draw.rect(pantalla, config.BLANCO, rect, 2) # Borde blanco
            else:
                pygame.draw.rect(pantalla, config.OBJETIVO_COLOR, rect)

    # 3. Dibujar Ruta (Línea azul)
    # Solo dibujamos si hay camino Y si el objetivo sigue existiendo (anti-ghosting visual)
    validar_camino = True
    if objetivo_actual and objetivo_actual != (0,0):
        with lock:
            if objetivo_actual not in lista_objetivos:
                validar_camino = False
    
    if robot.camino_pendiente and not robot.haciendo_recarga and validar_camino:
        puntos_ruta = [obtener_centro_celda(robot.x, robot.y)]
        for (px, py) in robot.camino_pendiente:
            puntos_ruta.append(obtener_centro_celda(px, py))
        if len(puntos_ruta) > 1:
            pygame.draw.lines(pantalla, config.PATH_LINE_COLOR, False, puntos_ruta, config.PATH_LINE_WIDTH)

    # 4. Dibujar Robot
    rx = (config.MARGEN + config.TAMANO_CELDA) * robot.x + config.MARGEN
    ry = (config.MARGEN + config.TAMANO_CELDA) * robot.y + config.MARGEN
    robot_rect = pygame.Rect(rx, ry, config.TAMANO_CELDA, config.TAMANO_CELDA)

    if robot.haciendo_recarga:
        centro = obtener_centro_celda(robot.x, robot.y)
        radio = (robot.timer_recarga % 20) + 10 
        pygame.draw.circle(pantalla, config.COLOR_AURA_RECARGA, centro, radio, width=2)
        color_robot = config.BLANCO if (robot.timer_recarga // 5) % 2 == 0 else config.CHARGING_STATION_COLOR
    else:
        color_robot = config.ROBOT_COLOR
        if modo_emergencia: color_robot = config.ROBOT_EMERGENCIA
        if not robot.esta_vivo: color_robot = (80, 80, 80)

    pygame.draw.rect(pantalla, color_robot, robot_rect)
    pygame.draw.rect(pantalla, config.ROBOT_CONTORNO_COLOR, robot_rect, 2)

    # 5. UI Batería
    ancho_barra = config.TAMANO_CELDA - 4
    pct = robot.bateria / config.BATERIA_MAXIMA
    color_bat = config.COLOR_AURA_RECARGA if robot.haciendo_recarga else config.VERDE_BATERIA
    if not robot.haciendo_recarga and pct < config.UMBRAL_RETORNO: color_bat = config.ROJO_BATERIA
    
    pygame.draw.rect(pantalla, config.NEGRO, (rx + 2, ry - 6, ancho_barra, 4))
    pygame.draw.rect(pantalla, color_bat, (rx + 2, ry - 6, int(ancho_barra * pct), 4))


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((config.VENTANA_ANCHO, config.VENTANA_ALTO))
    pygame.display.set_caption("Robot Hunter Pro")
    reloj = pygame.time.Clock()

    obstaculos = logic.generar_obstaculos()
    robot = Robot()
    lista_objetivos = logic.generar_lista_objetivos(obstaculos, robot.pos, config.CANTIDAD_OBJETIVOS)
    
    lock_objetivos = threading.Lock()
    hilo_escape = HiloObjetivos(robot, lista_objetivos, obstaculos, lock_objetivos)
    hilo_escape.start()

    objetivo_actual = None
    timer_pasos = 0
    modo_emergencia = False

    ejecutando = True
    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT: 
                ejecutando = False
                hilo_escape.detener()

        if robot.esta_vivo:
            if robot.haciendo_recarga:
                if robot.actualizar_recarga():
                    modo_emergencia = False
                    objetivo_actual = None
            else:
                # --- ZONA DE VALIDACIÓN ANTI-GHOSTING (NUEVO) ---
                # Si estamos persiguiendo un objetivo normal (no el cargador)
                if objetivo_actual and objetivo_actual != (0,0):
                    objetivo_sigue_ahi = False
                    with lock_objetivos:
                        if objetivo_actual in lista_objetivos:
                            objetivo_sigue_ahi = True
                    
                    # Si el objetivo desapareció (porque se movió), reiniciamos TODO inmediatamente
                    if not objetivo_sigue_ahi:
                        # print("¡El objetivo se movió! Recalculando...") 
                        objetivo_actual = None      # Olvida el objetivo viejo
                        robot.camino_pendiente = [] # Borra la línea azul vieja
                # -----------------------------------------------

                # DECISIONES
                if robot.pos == (0, 0) and robot.bateria < config.BATERIA_MAXIMA:
                     robot.iniciar_recarga()
                     objetivo_actual = None
                
                elif not modo_emergencia and robot.bateria < (config.BATERIA_MAXIMA * config.UMBRAL_RETORNO) and robot.pos != (0,0):
                    modo_emergencia = True
                    objetivo_actual = (0, 0)
                    robot.camino_pendiente = []

                elif not modo_emergencia and objetivo_actual is None:
                    with lock_objetivos:
                        if not lista_objetivos:
                             nuevos = logic.generar_lista_objetivos(obstaculos, robot.pos, config.CANTIDAD_OBJETIVOS)
                             lista_objetivos.extend(nuevos)
                        copia_lista = list(lista_objetivos)
                    
                    objetivo_actual = robot.seleccionar_objetivo_mas_cercano(copia_lista)
                    robot.camino_pendiente = [] 

                # CÁLCULO RUTA
                if objetivo_actual and not robot.camino_pendiente and robot.pos != objetivo_actual:
                    ruta = astar.encontrar_camino(robot.pos, objetivo_actual, obstaculos)
                    if ruta: robot.asignar_ruta(ruta)
                    else:
                        if not modo_emergencia:
                            objetivo_actual = None

                # MOVIMIENTO
                timer_pasos += 1
                if timer_pasos >= config.VELOCIDAD_ROBOT:
                    robot.dar_paso()
                    timer_pasos = 0
                
                # LLEGADA
                if objetivo_actual and robot.pos == objetivo_actual:
                    if objetivo_actual == (0, 0):
                        robot.iniciar_recarga()
                        objetivo_actual = None
                    else:
                        with lock_objetivos:
                            if objetivo_actual in lista_objetivos:
                                lista_objetivos.remove(objetivo_actual)
                        objetivo_actual = None

        dibujar_todo(pantalla, obstaculos, robot, objetivo_actual, lista_objetivos, modo_emergencia, lock_objetivos)
        
        pygame.display.flip()
        reloj.tick(config.FPS)

    hilo_escape.detener()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()