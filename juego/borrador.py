import random
import pygame
import sys

# inicializacion 
pygame.init()
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Kenji's Space Adventure ")

# carga de recursos
# Usamos try/except para que el juego no se cierre si falta un archivo
try:
    # Fondos
    img_fondo_juego = pygame.image.load("imagenes/fondo.jpg").convert()
    img_fondo_juego = pygame.transform.scale(img_fondo_juego, (ANCHO, ALTO))
    
    img_fondo_menu = pygame.image.load("imagenes/fondoMenu.webp").convert()
    img_fondo_menu = pygame.transform.scale(img_fondo_menu, (ANCHO, ALTO))
    
    # Personajes
    img_jugador = pygame.image.load("imagenes/naveMejorada.png").convert_alpha()
    img_jugador = pygame.transform.scale(img_jugador, (60, 60))
    
    img_enemigo = pygame.image.load("imagenes/alien.png").convert_alpha()
    img_enemigo = pygame.transform.scale(img_enemigo, (40, 40))
    
    # Sonidos y Música (Nombres exactos de tu carpeta)
    pygame.mixer.music.load("sonidos/musica.wav")
    sonido_disparo = pygame.mixer.Sound("sonidos/clik.mp3")
    sonido_explosion = pygame.mixer.Sound("sonidos/explo.mp3")
    
    # Fuente personalizada
    fuente = pygame.font.Font("fuentes/textooo.ttf", 36)
except Exception as e:
    print(f"Error cargando archivos: {e}")
    # Si falla la carga, cerramos para evitar errores en ejecución
    pygame.quit()
    sys.exit()

# creamos algunas cklses
class Enemigo:
    def __init__(self):
        # Aparece en una X aleatoria y arriba de la pantalla [cite: 565]
        self.rect = pygame.Rect(random.randint(0, ANCHO-40), -50, 40, 40)
        self.velocidad = random.uniform(2, 4)

    def mover(self):
        self.rect.y += self.velocidad
        # Si sale de la pantalla, reaparece arriba
        if self.rect.top > ALTO:
            self.rect.y = -50
            self.rect.x = random.randint(0, ANCHO-40)

# aca vemos el estado del juego 
MENU, JUEGO, PAUSA = 0, 1, 2
estado_actual = MENU

jugador_rect = pygame.Rect(370, 500, 60, 60)
balas = []
enemigos = [Enemigo() for _ in range(6)]
puntos = 0
reloj = pygame.time.Clock()

# -bucle princiapl
while True:
    # gestion de eventos 
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
        if evento.type == pygame.KEYDOWN:
            # Eventos en el Menú
            if estado_actual == MENU:
                if evento.key == pygame.K_SPACE: # Espacio para iniciar [cite: 543]
                    estado_actual = JUEGO
                    pygame.mixer.music.play(-1) # Música en bucle [cite: 540]
            
            # Eventos en el Juego
            elif estado_actual == JUEGO:
                if evento.key == pygame.K_SPACE: # Espacio para disparar
                    # Crear bala justo delante de la nave
                    nueva_bala = pygame.Rect(jugador_rect.centerx - 2, jugador_rect.top, 5, 10)
                    balas.append(nueva_bala)
                    sonido_disparo.play() # ¡CLIK!
                
                if evento.key == pygame.K_p: # Tecla P para PAUSA [cite: 575]
                    estado_actual = PAUSA
                    pygame.mixer.music.pause()
            
            # Eventos en Pausa
            elif estado_actual == PAUSA:
                if evento.key == pygame.K_p: # P para volver a jugar
                    estado_actual = JUEGO
                    pygame.mixer.music.unpause()

    # (solo si el juego está activo
    if estado_actual == JUEGO:
        # Movimiento del jugador con límites de pantalla [cite: 550, 551]
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_LEFT] and jugador_rect.left > 0: jugador_rect.x -= 6
        if teclas[pygame.K_RIGHT] and jugador_rect.right < ANCHO: jugador_rect.x += 6
        if teclas[pygame.K_UP] and jugador_rect.top > 0: jugador_rect.y -= 6
        if teclas[pygame.K_DOWN] and jugador_rect.bottom < ALTO: jugador_rect.y -= 6

        # Lógica de las balas
        for b in balas[:]:
            b.y -= 8
            if b.bottom < 0: balas.remove(b)

        # Lógica de enemigos y colisiones [cite: 566]
        for e in enemigos:
            e.mover()
            
            # ¿Colisiona bala con enemigo? [cite: 567]
            for b in balas[:]:
                if b.colliderect(e.rect):
                    puntos += 10
                    balas.remove(b)
                    e.rect.y = -50 # Reinicia enemigo arriba [cite: 569]
                    e.rect.x = random.randint(0, ANCHO-40)
                    sonido_explosion.play() # ¡BUM! 
            
           
            if jugador_rect.colliderect(e.rect):
                estado_actual = MENU # Al morir, vuelve al menú inicial
                puntos = 0
                balas.clear()
                # Reposicionar enemigos para el siguiente intento
                for en in enemigos: en.rect.y = -50
                pygame.mixer.music.stop()

    #
    if estado_actual == MENU:
        # Dibujamos tu fondoMenu.webp 
        pantalla.blit(img_fondo_menu, (0, 0))
        # Título y mensaje con tu fuente personalizada [cite: 541]
        txt_titulo = fuente.render("SPACE ADVENTURE", True, (255, 255, 255))
        txt_inicio = fuente.render("PULSA ESPACIO PARA COMENZAR", True, (200, 200, 200))
        pantalla.blit(txt_titulo, (ANCHO//2 - 160, ALTO//2 - 40))
        pantalla.blit(txt_inicio, (ANCHO//2 - 250, ALTO//2 + 30))
    
    elif estado_actual == JUEGO or estado_actual == PAUSA:
        # Fondo de juego y entidades [cite: 548]
        pantalla.blit(img_fondo_juego, (0, 0))
        pantalla.blit(img_jugador, jugador_rect)
        
        for b in balas:
            pygame.draw.rect(pantalla, (255, 255, 0), b) # Balas amarillas
            
        for e in enemigos:
            pantalla.blit(img_enemigo, e.rect)
        
        # Marcador de puntos [cite: 553, 554]
        txt_score = fuente.render(f"Score: {puntos}", True, (255, 255, 255))
        pantalla.blit(txt_score, (10, 10))
        
        # Mensaje de Pausa [cite: 575]
        if estado_actual == PAUSA:
            txt_pausa = fuente.render("JUEGO PAUSADO - PULSA 'P'", True, (255, 255, 0))
            pantalla.blit(txt_pausa, (ANCHO//2 - 220, ALTO//2))

    pygame.display.flip() # Actualizar pantalla
    reloj.tick(60) # Limitamos a 60 FPS para que sea fluido [cite: 559]