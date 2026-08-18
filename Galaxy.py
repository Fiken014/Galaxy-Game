import pygame
import random
import math
from pygame import mixer
import time

pygame.init()

#region Inicializa la pantalla
icono = pygame.image.load("ovni.png")
pygame.display.set_icon(icono)
fondo = pygame.image.load("Fondo.jpg")

mixer.music.load("MusicaFondo.mp3")
mixer.music.play(-1)
mixer.music.set_volume(0.3)


pantalla = pygame.display.set_mode((800,600))

pygame.display.set_caption("Conquerors of the Galaxy")

pantalla.fill((89, 29, 149))

#endregion

#region Elementos de texto en pantalla
puntaje = 0
fuente = pygame.font.Font('freesansbold.ttf',32)
texto_x = 10
texto_y = 10

fuente_final = pygame.font.Font('freesansbold.ttf',40)

#funcion de fin de juego
def texto_final():
    mi_fuente_final = fuente_final.render("JUEGO TERMINADO", True, (255,255,255))
    pantalla.blit(mi_fuente_final,(200,200))

#funcion Mostrar puntaje
def mostrar_puntaje(x, y):
    texto = fuente.render(f"Puntaje: {puntaje}", True, (255,255,255))
    pantalla.blit(texto,(x,y))
#endregion

#region Propiedades de Jugador

#Variables del Jugador
icono_jugador = pygame.image.load("cohete.png")
jugador_x = 368
jugador_y = 500
jugador_x_cambio = 0

#funcion jugador
def jugador(x, y):
    pantalla.blit(icono_jugador, (x, y))

#endregion

# region Propiedades de los disparos

# Variables del Disparo
balas = []
icono_bala = pygame.image.load("bala.png")
bala_x = 0
bala_y = 500
bala_x_cambio = 0
bala_y_cambio = 2
bala_visible = False


# funcion disparar balas
def disparar_bala(x, y):
    global bala_visible
    bala_visible = True

    pantalla.blit(icono_bala, (x + 16, y + 10))


#endregion

#region Propiedades de los enemigos

#Variables del Enemigo
icono_enemigo = []
enemigo_x = []
enemigo_y = []
enemigo_x_cambio = []
enemigo_y_cambio = []
estado_explosion = []
tiempo_explosion = []
cantidad_enemigos = 8

for enemigo in range(cantidad_enemigos):
    icono_enemigo.append(pygame.image.load("enemigo.png"))
    enemigo_x.append(random.randint(0,736))
    enemigo_y.append(random.randint(50,200))
    enemigo_x_cambio.append(0.5)
    enemigo_y_cambio.append(50)
    estado_explosion.append(False)  # Estado inicial de "no explotando"
    tiempo_explosion.append(0)  # Contador de tiempo para la explosión

# Variables del tiempo de explosión
TIEMPO_EXPLOSION = 30  # Duración de la explosión en frames

#funcion enemigo
def controla_enemigo(x, y, ene):
    pantalla.blit(icono_enemigo[ene], (x, y))

#funcion detectar colisiones
def hay_colision(x_1,y_1,x_2,y_2):
    distancia = math.sqrt(math.pow(x_2-x_1,2)+math.pow(y_2-y_1,2))
    if distancia < 27:
        return True
    else:
        return False

#endregion

en_ejecucion = True

while en_ejecucion:

    pantalla.blit(fondo, (0, 0))

    # iterar los eventos
    for evento in pygame.event.get():
        # evento cerrar
        if evento.type == pygame.QUIT:
            en_ejecucion = False

        # evento presionar teclas
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_LEFT:
                jugador_x_cambio = -0.3
            if evento.key == pygame.K_RIGHT:
                jugador_x_cambio = 0.3

            if evento.key == pygame.K_SPACE:
                sonido_bala = mixer.Sound("disparo.mp3")
                sonido_bala.play()

                nueva_bala = {
                    "x": jugador_x,
                    "y": jugador_y,
                    "velocidad": -5
                }
                balas.append(nueva_bala)

                if bala_visible == False:
                    bala_x = jugador_x
                    disparar_bala(bala_x, bala_y)

        # evento soltar teclas
        if evento.type == pygame.KEYUP:
            if evento.key == pygame.K_LEFT or evento.key == pygame.K_RIGHT:
                jugador_x_cambio = 0

    # modficar ubicacion del enemigo
    for enemigo in range(cantidad_enemigos):
        if estado_explosion[enemigo]:
            # Mostrar la explosión durante el tiempo definido
            pantalla.blit(pygame.image.load("nuclear-explosion.png"), (enemigo_x[enemigo], enemigo_y[enemigo]))
            tiempo_explosion[enemigo] += 1
            if tiempo_explosion[enemigo] > TIEMPO_EXPLOSION:
                estado_explosion[enemigo] = False
                tiempo_explosion[enemigo] = 0
                enemigo_x[enemigo] = random.randint(0, 736)
                enemigo_y[enemigo] = random.randint(50, 200)

        else:
            # Fin del juego si el enemigo llega a la parte inferior
            if enemigo_y[enemigo] > 500:
                for k in range(cantidad_enemigos):
                    enemigo_y[k] = 1000
                texto_final()
                break

            enemigo_x[enemigo] += enemigo_x_cambio[enemigo]
            if enemigo_x[enemigo] <= 0:
                enemigo_x_cambio[enemigo] = 0.3
                enemigo_y[enemigo] += enemigo_y_cambio[enemigo]
            elif enemigo_x[enemigo] >= 736:
                enemigo_x_cambio[enemigo] = -0.3
                enemigo_y[enemigo] += enemigo_y_cambio[enemigo]

            # Colisiones
            for bala in balas:
                colision_bala_enemigo = hay_colision(enemigo_x[enemigo], enemigo_y[enemigo], bala["x"], bala["y"])
                if colision_bala_enemigo:
                    sonido_colision = mixer.Sound("Golpe.mp3")
                    sonido_colision.play()
                    balas.remove(bala)
                    puntaje += 1
                    estado_explosion[enemigo] = True  # Inicia la explosión
                    break

            # Mostrar enemigo solo si no está explotando
            if not estado_explosion[enemigo]:
                controla_enemigo(enemigo_x[enemigo], enemigo_y[enemigo], enemigo)


    # Movimiento bala
    for bala in balas:
        bala["y"] += bala["velocidad"]
        pantalla.blit(icono_bala, (bala["x"] + 16, bala["y"] + 10))
        if bala["y"] < 0:
            balas.remove(bala)

    # modficar ubicacion del jugador
    jugador_x += jugador_x_cambio

    # mantener dentro de los bordes al jugador
    if jugador_x <= 0:
        jugador_x = 0
    elif jugador_x >= 736:
        jugador_x = 736


    jugador(jugador_x, jugador_y)

    mostrar_puntaje(texto_x, texto_y)
    #actualizar
    pygame.display.update()

