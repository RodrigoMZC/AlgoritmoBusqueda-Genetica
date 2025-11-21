import pygame
import sys
import config
import logic
import algorithm as astar
from player import Robot

def obtener_centro_celda(grid_x, grid_y):
    x = (config.MARGEN + config.TAMANO_CELDA) * grid_x + config.MARGEN + (config.TAMANO_CELDA // 2)
    y = (config.MARGEN + config.TAMANO_CELDA) * grid_y + config.MARGEN + (config.TAMANO_CELDA // 2)
    return (x, y)

def dibujar_todo(pantalla, obstaculos, robot, objetivo_actual, lista_objetivos, modo_emergencia):
    pantalla.fill(config.BACKGROUND_COLOR)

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
            elif (c, f) == objetivo_actual:
                 color_obj = config.CHARGING_STATION_COLOR if modo_emergencia else config.OBJETIVO_COLOR
                 pygame.draw.rect(pantalla, color_obj, rect)
                 pygame.draw.rect(pantalla, config.BLANCO, rect, 2)
            elif (c, f) in lista_objetivos:
                pygame.draw.rect(pantalla, (100, 0, 100), rect) 
            else:
                pygame.draw.rect(pantalla, config.FRAME_COLOR, rect)

    if robot.camino_pendiente and not robot.haciendo_recarga:
        puntos_ruta = [obtener_centro_celda(robot.x, robot.y)]
        for (px, py) in robot.camino_pendiente:
            puntos_ruta.append(obtener_centro_celda(px, py))
        if len(puntos_ruta) > 1:
            pygame.draw.lines(pantalla, config.PATH_LINE_COLOR, False, puntos_ruta, config.PATH_LINE_WIDTH)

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

    ancho_barra = config.TAMANO_CELDA - 4
    pct = robot.bateria / config.BATERIA_MAXIMA
    color_bat = config.COLOR_AURA_RECARGA if robot.haciendo_recarga else config.VERDE_BATERIA
    if not robot.haciendo_recarga and pct < config.UMBRAL_RETORNO: color_bat = config.ROJO_BATERIA
    
    pygame.draw.rect(pantalla, config.NEGRO, (rx + 2, ry - 6, ancho_barra, 4))
    pygame.draw.rect(pantalla, color_bat, (rx + 2, ry - 6, int(ancho_barra * pct), 4))


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((config.VENTANA_ANCHO, config.VENTANA_ALTO))
    pygame.display.set_caption("Robot Decision Maker")
    reloj = pygame.time.Clock()

    obstaculos = logic.generar_obstaculos()
    robot = Robot()
    lista_objetivos = logic.generar_lista_objetivos(obstaculos, robot.pos, config.CANTIDAD_OBJETIVOS)
    objetivo_actual = None
    
    timer_pasos = 0
    modo_emergencia = False

    ejecutando = True
    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT: ejecutando = False

        if robot.esta_vivo:
            
            # --- A. RECARGA ---
            if robot.haciendo_recarga:
                if robot.actualizar_recarga():
                    print("Recarga lista. Volviendo a la misión.")
                    modo_emergencia = False
                    objetivo_actual = None # Aseguramos que no haya objetivo al terminar
            
            else:
                # --- B. LÓGICA DE DECISIÓN ---
                
                # 1. Chequeo Emergencia (Si llega manualmente o por suerte)
                if robot.pos == (0, 0) and robot.bateria < config.BATERIA_MAXIMA:
                     robot.iniciar_recarga()
                     objetivo_actual = None #### CORRECCIÓN IMPORTANTE ####
                
                elif not modo_emergencia and robot.bateria < (config.BATERIA_MAXIMA * config.UMBRAL_RETORNO) and robot.pos != (0,0):
                    print("¡Batería baja! Ignorando objetivos restantes.")
                    modo_emergencia = True
                    objetivo_actual = (0, 0)
                    robot.camino_pendiente = []

                # 2. Selección de Objetivo
                elif not modo_emergencia and objetivo_actual is None:
                    if not lista_objetivos:
                        print("¡Nivel Completado! Generando nuevos objetivos...")
                        lista_objetivos = logic.generar_lista_objetivos(obstaculos, robot.pos, config.CANTIDAD_OBJETIVOS)
                    
                    objetivo_actual = robot.seleccionar_objetivo_mas_cercano(lista_objetivos)
                    # print(f"Robot decide ir a: {objetivo_actual}") # Comentado para no saturar consola
                    robot.camino_pendiente = [] 

                # 3. Cálculo de Ruta
                if objetivo_actual and not robot.camino_pendiente and robot.pos != objetivo_actual:
                    ruta = astar.encontrar_camino(robot.pos, objetivo_actual, obstaculos)
                    if ruta:
                        robot.asignar_ruta(ruta)
                    else:
                        if modo_emergencia:
                            print("¡Pánico! No llego al cargador.")
                        else:
                            print(f"Objetivo {objetivo_actual} inalcanzable.")
                            if objetivo_actual in lista_objetivos:
                                lista_objetivos.remove(objetivo_actual)
                            objetivo_actual = None

                # 4. Movimiento
                timer_pasos += 1
                if timer_pasos >= config.VELOCIDAD_ROBOT:
                    robot.dar_paso()
                    timer_pasos = 0
                
                # 5. Verificar Llegada
                if objetivo_actual and robot.pos == objetivo_actual:
                    if objetivo_actual == (0, 0):
                        # LLEGADA AL CARGADOR
                        robot.iniciar_recarga()
                        objetivo_actual = None #### CORRECCIÓN CRÍTICA AQUÍ ####
                        # Al ponerlo en None, en el próximo frame entrará en "Selección de Objetivo"
                        # en lugar de volver a entrar aquí.
                    else:
                        # LLEGADA A OBJETIVO NORMAL
                        print(f"Objetivo capturado en {objetivo_actual}")
                        if objetivo_actual in lista_objetivos:
                            lista_objetivos.remove(objetivo_actual)
                        objetivo_actual = None 

        dibujar_todo(pantalla, obstaculos, robot, objetivo_actual, lista_objetivos, modo_emergencia)
        pygame.display.flip()
        reloj.tick(config.FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()