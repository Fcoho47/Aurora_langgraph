from app import handler

if __name__ == "__main__":
    # Pedir la pregunta al usuario
    pregunta_usuario = input("Ingresa tu pregunta: ")

    # Lanzamos el handler estándar.
    respuesta = handler({"user_question": pregunta_usuario}, {})

    print(respuesta)
