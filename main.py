from ollama import chat


"""


- Recibir mensajes del usuario por consola.
- Enviarlos al modelo de lenguaje.
- Mostrar la respuesta generada.
- Mantener memoria de la conversación durante la sesión.

Flujo general:
    Usuario → Modelo → Respuesta → Guardar en memoria → Repetir
"""


print("Mi primer agente de IA")


# Lista que almacena el historial completo de la conversación.
# Cada mensaje es un diccionario con:
#   role: "user" o "assistant"
#   content: texto del mensaje
messages = []


# Bucle principal de conversación (chat interactivo)
while True:

    # Solicitar entrada del usuario
    user_input = input("Tú: ").strip()

    # Si el usuario presiona Enter sin escribir nada,
    # se vuelve a pedir entrada
    if not user_input:
        continue

    # Comando para salir del programa
    if user_input.lower() in ("salir", "exit", "bye"):
        print("Hasta luego!")
        break

    # Agregar mensaje del usuario al historial
    messages.append({
        "role": "user",
        "content": user_input
    })

    # Enviar historial completo al modelo de lenguaje
    # model="gemma3:1b" indica el modelo local instalado en Ollama
    response = chat(
        model="gemma3:1b",
        messages=messages
    )

    # Extraer el texto generado por el modelo
    # La estructura de respuesta de Ollama es:
    # response["message"]["content"]
    assistant_message = response["message"]["content"]

    # Mostrar respuesta en consola
    print("Agente:", assistant_message)

    # Guardar respuesta del asistente en el historial
    # Esto permite mantener contexto en futuras preguntas
    messages.append({
        "role": "assistant",
        "content": assistant_message
    })