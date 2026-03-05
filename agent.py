import os
import json


class Agent:
    """
    Clase Agent

    Representa un agente conversacional con memoria
    y capacidad de ejecutar herramientas locales.

    Este agente trabaja junto con un modelo de lenguaje
    (por ejemplo ejecutado mediante Ollama) y utiliza
    un sistema manual de "function calling" basado en JSON.

    Flujo general:
        1. El usuario envía un mensaje.
        2. El modelo responde.
        3. Si la respuesta contiene un JSON con "tool",
           se ejecuta la herramienta correspondiente.
        4. El resultado se envía nuevamente al modelo.
        5. Si no hay herramienta, se muestra la respuesta final.
    """

    def __init__(self):
        """
        Constructor del agente.

        Inicializa el historial de conversación (self.messages)
        incluyendo un mensaje del sistema que define:

        - El comportamiento del asistente.
        - El formato obligatorio para llamar herramientas.
        - Las herramientas disponibles.
        """

        # Historial completo de la conversación.
        # Cada elemento es un diccionario con:
        #   role: "system", "user" o "assistant"
        #   content: texto del mensaje
        self.messages = [
            {
                "role": "system",
                "content": """
Eres un asistente útil que habla español y responde de forma concisa.

Si necesitas usar una herramienta, responde SOLO en JSON válido.
No uses markdown.

Formato obligatorio:

{
  "tool": "nombre_de_la_herramienta",
  "arguments": { ... }
}

Herramientas disponibles:
- list_files_in_dir(directory)
- read_file(path)
- edit_file(path, prev_text, new_text)
"""
            }
        ]

    # =====================================================
    # HERRAMIENTAS DISPONIBLES
    # =====================================================

    def list_files_in_dir(self, directory="."):
        """
        Lista los archivos dentro de un directorio.

        Parámetros:
            directory (str): Ruta del directorio.
                             Por defecto es el directorio actual.

        Retorna:
            dict con:
                {"files": [...]}  si es exitoso
                {"error": "..."}  si ocurre un problema
        """

        print("⚙️ Ejecutando: list_files_in_dir")

        try:
            # Si directory viene vacío, usar "."
            return {"files": os.listdir(directory or ".")}
        except Exception as e:
            return {"error": str(e)}

    def read_file(self, path):
        """
        Lee el contenido de un archivo.

        Parámetros:
            path (str): Ruta del archivo a leer.

        Retorna:
            Texto del archivo (str) si es exitoso.
            {"error": "..."} si ocurre un problema.
        """

        print("⚙️ Ejecutando: read_file")

        try:
            with open(path, encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return {"error": str(e)}

    def edit_file(self, path, prev_text="", new_text=""):
        """
        Edita o crea un archivo.

        Comportamiento:
            - Si el archivo existe y prev_text está definido,
              reemplaza prev_text por new_text.
            - Si el archivo no existe o prev_text está vacío,
              crea o sobrescribe el archivo con new_text.

        Parámetros:
            path (str): Ruta del archivo.
            prev_text (str): Texto que se desea reemplazar.
            new_text (str): Texto nuevo a insertar.

        Retorna:
            {"status": "..."} si fue exitoso.
            {"error": "..."} si ocurre un problema.
        """

        print("⚙️ Ejecutando: edit_file")

        try:
            existed = os.path.exists(path)

            # Caso 1: archivo existe y se quiere reemplazar texto
            if existed and prev_text:
                with open(path, encoding="utf-8") as f:
                    content = f.read()

                if prev_text not in content:
                    return {"error": "Texto no encontrado"}

                content = content.replace(prev_text, new_text)

            # Caso 2: crear o sobrescribir archivo
            else:
                content = new_text

            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

            return {"status": "archivo guardado"}

        except Exception as e:
            return {"error": str(e)}

    # =====================================================
    # PROCESAMIENTO DE RESPUESTAS DEL MODELO
    # =====================================================

    def process_response(self, assistant_text):
        """
        Procesa la respuesta generada por el modelo.

        Flujo:
            1. Limpia posibles bloques markdown (```json).
            2. Intenta convertir la respuesta en JSON.
            3. Si contiene "tool", ejecuta la herramienta.
            4. Si no es JSON válido, se trata como respuesta normal.

        Parámetros:
            assistant_text (str): Texto generado por el modelo.

        Retorna:
            True  -> Si se ejecutó una herramienta.
            False -> Si fue una respuesta final normal.
        """

        # Eliminar espacios innecesarios
        cleaned = assistant_text.strip()

        # Si el modelo envió ```json ... ``` lo limpiamos
        if cleaned.startswith("```"):
            cleaned = cleaned.replace("```json", "")
            cleaned = cleaned.replace("```", "")
            cleaned = cleaned.strip()

        try:
            # Intentar convertir la respuesta en JSON
            data = json.loads(cleaned)

            # Verificar si el modelo quiere usar una herramienta
            if "tool" in data:
                tool_name = data["tool"]
                args = data.get("arguments", {})

                print(f"\n🔧 Llamando herramienta: {tool_name}")
                print(f"📦 Argumentos: {args}")

                # Ejecutar herramienta correspondiente
                if tool_name == "list_files_in_dir":
                    result = self.list_files_in_dir(**args)

                elif tool_name == "read_file":
                    result = self.read_file(**args)

                elif tool_name == "edit_file":
                    result = self.edit_file(**args)

                else:
                    result = {"error": "Herramienta desconocida"}

                # Guardar la llamada del modelo en memoria
                self.messages.append({
                    "role": "assistant",
                    "content": assistant_text
                })

                # Enviar el resultado de la herramienta al modelo
                self.messages.append({
                    "role": "user",
                    "content": f"Resultado de herramienta: {result}"
                })

                return True

        except:
            # Si no es JSON válido, ignoramos el error
            pass

        # Si no se llamó herramienta, es respuesta normal
        print("\nAsistente:", assistant_text)

        # Guardar respuesta en memoria
        self.messages.append({
            "role": "assistant",
            "content": assistant_text
        })

        return False