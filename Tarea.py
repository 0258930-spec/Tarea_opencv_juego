import cv2
import random

# Inicializar cámara
cap = cv2.VideoCapture(0)

# Clasificador de rostro
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# Parámetros de pantalla
ANCHO, ALTO = 640, 480

# ==========================
# Función para reiniciar juego
# ==========================
def reiniciar_juego():
    return {
        "bola_x": random.randint(100, 540),
        "bola_y": 50,
        "vel_x": 7,
        "vel_y": 7,
        "puntos": 0,
        "game_over": False
    }

# Inicializar juego
estado = reiniciar_juego()

# Parámetros de la barra
barra_ancho = 100
barra_alto = 15
barra_y = ALTO - 40
jugador_x = ANCHO // 2
vel_incremento = 0.5   # cada rebote en la barra aumenta velocidad

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.resize(frame, (ANCHO, ALTO))
    gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detectar cara
    caras = face_cascade.detectMultiScale(gris, 1.3, 5)
    for (x, y, w, h) in caras:
        jugador_x = x + w // 2
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)

    # Posición de la barra
    barra_x = max(0, min(ANCHO - barra_ancho, jugador_x - barra_ancho // 2))
    cv2.rectangle(frame, (barra_x, barra_y), (barra_x + barra_ancho, barra_y + barra_alto), (255, 0, 0), -1)

    if not estado["game_over"]:
        # Movimiento de la bola
        estado["bola_x"] += int(estado["vel_x"])
        estado["bola_y"] += int(estado["vel_y"])

        # Rebote en paredes
        if estado["bola_x"] - 15 <= 0 or estado["bola_x"] + 15 >= ANCHO:
            estado["vel_x"] *= -1
        if estado["bola_y"] - 15 <= 0:
            estado["vel_y"] *= -1

        # Colisión con la barra
        if barra_y <= estado["bola_y"] + 15 <= barra_y + barra_alto and barra_x <= estado["bola_x"] <= barra_x + barra_ancho:
            estado["vel_y"] *= -1
            estado["puntos"] += 1

            # 🔥 aumentar velocidad progresivamente
            if estado["vel_y"] > 0:
                estado["vel_y"] += vel_incremento
            else:
                estado["vel_y"] -= vel_incremento
            if estado["vel_x"] > 0:
                estado["vel_x"] += vel_incremento
            else:
                estado["vel_x"] -= vel_incremento

        # Si la bola cae → Game Over
        if estado["bola_y"] + 15 >= ALTO:
            estado["game_over"] = True

    # Dibujar bola
    cv2.circle(frame, (estado["bola_x"], estado["bola_y"]), 15, (0,0,255), -1)

    # Texto
    if not estado["game_over"]:
        cv2.putText(frame, f"Puntos: {estado['puntos']}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
    else:
        cv2.putText(frame, "GAME OVER", (200, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (0,0,255), 4)
        cv2.putText(frame, "Presiona N para reiniciar", (120, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

    # Mostrar ventana
    cv2.imshow("Pong con tu cara", frame)

    key = cv2.waitKey(30) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('n') and estado["game_over"]:  # Reiniciar con N
        estado = reiniciar_juego()

cap.release()
cv2.destroyAllWindows()