import config

class Robot:
    def __init__(self):
        self.x = config.START_X
        self.y = config.START_Y
        self.bateria = config.BATERIA_MAXIMA
        self.camino_pendiente = []
        
        # Variables de estado
        self.haciendo_recarga = False
        self.timer_recarga = 0
    
    @property
    def esta_vivo(self):
        # CORRECCIÓN AQUÍ: El robot está vivo si tiene batería O si se está recargando
        return self.bateria > 0 or self.haciendo_recarga
    
    @property
    def pos(self):
        return (self.x, self.y)

    def asignar_ruta(self, ruta):
        self.camino_pendiente = ruta

    def dar_paso(self):
        # Si está recargando o muerto real, no se mueve
        if self.haciendo_recarga or not self.esta_vivo:
            return

        if self.camino_pendiente:
            next_x, next_y = self.camino_pendiente.pop(0)
            self.x = next_x
            self.y = next_y
            self.consumir_bateria(1)

    def consumir_bateria(self, cantidad):
        self.bateria -= cantidad
        if self.bateria < 0: self.bateria = 0

    def iniciar_recarga(self):
        self.haciendo_recarga = True
        self.timer_recarga = 0
        self.bateria = 0 # Esto ya no "matará" al robot gracias a la corrección arriba

    def actualizar_recarga(self):
        if not self.haciendo_recarga:
            return False

        self.timer_recarga += 1
        
        # Animación de barra subiendo
        progreso = self.timer_recarga / config.TIEMPO_RECARGA
        self.bateria = int(config.BATERIA_MAXIMA * progreso)

        if self.timer_recarga >= config.TIEMPO_RECARGA:
            self.bateria = config.BATERIA_MAXIMA
            self.haciendo_recarga = False
            self.timer_recarga = 0
            return True
        
        return False
    
    def seleccionar_objetivo_mas_cercano(self, lista_objetivos):
        """
        Recibe una lista de coordenadas [(x,y), (x,y)...]
        Retorna la coordenada del objetivo más cercano a la posición actual.
        """
        if not lista_objetivos:
            return None
            
        mejor_objetivo = None
        menor_distancia = float('inf')
        
        for obj in lista_objetivos:
            # Distancia Manhattan: |x1-x2| + |y1-y2|
            dist = abs(self.x - obj[0]) + abs(self.y - obj[1])
            
            if dist < menor_distancia:
                menor_distancia = dist
                mejor_objetivo = obj
                
        return mejor_objetivo