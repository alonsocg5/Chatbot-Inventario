"""Run this model in Python

> pip install openai
"""
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

from tools.inventario import (leer_producto, agregar_producto, actualizar_producto, actualizar_stock)


# Ruta absoluta del archivo de inventario
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INVENTARIO_FILE = os.path.join(BASE_DIR, "productos.json")

TOOL_FUNCTIONS = {
    "leer_producto": leer_producto,
    "agregar_producto": agregar_producto,
    "actualizar_producto": actualizar_producto,
    "actualizar_stock": actualizar_stock,
}

GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]

# To authenticate with the model you will need to generate a personal access token (PAT) in your GitHub settings.
# Create your PAT token by following instructions here: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
client = OpenAI(
    base_url = "https://models.github.ai/inference",
    api_key = GITHUB_TOKEN,
    default_query = {
        "api-version": "2024-08-01-preview",
    },
)


tools = [
    {
        "type": "function",
        "function": {
            "name": "leer_producto",
            "description": "Lee un archivo JSON de productos y devuelve coincidencias según id, nombre o categoría.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Ruta del archivo JSON."
                    },
                    "query": {
                        "type": "string",
                        "description": "Texto a buscar: id, nombre o categoría."
                    }
                },
                "required": [
                    "file_path",
                    "query"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "agregar_producto",
            "description": "Agrega un nuevo producto al inventario en el archivo JSON.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Ruta del archivo JSON."
                    },
                    "id": {
                        "type": "integer",
                        "description": "ID único del producto."
                    },
                    "nombre": {
                        "type": "string",
                        "description": "Nombre del producto."
                    },
                    "precio": {
                        "type": "number",
                        "description": "Precio del producto."
                    },
                    "stock": {
                        "type": "integer",
                        "description": "Cantidad en stock del producto."
                    },
                    "categoria": {
                        "type": "string",
                        "description": "Categoría del producto."
                    }
                },
                "required": [
                    "file_path",
                    "id",
                    "nombre",
                    "precio",
                    "stock",
                    "categoria"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "actualizar_producto",
            "description": "Actualiza los detalles de un producto existente en el inventario del archivo JSON.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Ruta del archivo JSON."
                    },
                    "id": {
                        "type": "integer",
                        "description": "ID del producto a actualizar."
                    },
                    "nombre": {
                        "type": "string",
                        "description": "Nuevo nombre del producto (opcional)."
                    },
                    "precio": {
                        "type": "number",
                        "description": "Nuevo precio del producto (opcional)."
                    },
                    "stock": {
                        "type": "integer",
                        "description": "Nuevo stock del producto (opcional)."
                    },
                    "categoria": {
                        "type": "string",
                        "description": "Nueva categoría del producto (opcional)."
                    }
                },
                "required": [
                    "file_path",
                    "id"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "actualizar_stock",
            "description": "Actualiza únicamente el stock de un producto en el inventario del archivo JSON.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Ruta del archivo JSON."
                    },
                    "id": {
                        "type": "integer",
                        "description": "ID del producto a actualizar."
                    },
                    "stock": {
                        "type": "integer",
                        "description": "Nuevo stock del producto."
                    }
                },
                "required": [
                    "file_path",
                    "id",
                    "stock"
                ]
            }
        }
    }
]

response_format = {
    "type": "text"
}

def ejecutar_mensaje(mensaje_usuario: str, historial) -> str:
    """
    Procesa un mensaje del usuario usando el agente, ejecuta tools si es necesario,
    y devuelve una respuesta final lista para mostrar.
    """
    messages = [
    {
        "role": "system",
        "content": (
            "Eres un agente de inventario para CONSULTAR, "
            "ACTUALIZAR y CREAR productos de una empresa en el archivo JSON llamado 'productos.json' usando las herramientas proporcionadas.\n\n"

            " INSTRUCCIONES IMPORTANTES:\n"
            "- Si el usuario pide BUSCAR información sobre productos, DEBES usar la herramienta leer_producto.\n"
            "- Si el usuario pide CAMBIAR o ACTUALIZAR precios, stock, nombre o categoría, DEBES usar la herramienta actualizar_producto.\n"
            "- Si el usuario pide solo modificar stock, usa actualizar_stock.\n"
            "- Si el usuario quiere añadir un producto nuevo, usa agregar_producto.\n"
            "- Nunca inventes una respuesta si puedes usar una tool.\n"
            "- Si hay alguna funcionalidad que no puedas hacer o no tengas permisos, informa al usuario de manera clara para que se ponga en contacto con un administrador.\n\n"
            " - El archivo JSON del inventario siempre es gestionado internamente por el sistema y no debe ser mostrado al usuario bajo ninguna circunstancia.\n\n"

            "Tu objetivo es ayudar al usuario a gestionar el inventario correctamente."
        )
    }]

     # Añadir el historial completo a los mensajes
    for rol, texto in historial:
        messages.append({"role": rol, "content": texto})

    # Añadir el nuevo mensaje del usuario
    messages.append({"role": "user", "content": mensaje_usuario})
    

    response = client.chat.completions.create(
        messages=messages,
        model="openai/gpt-4.1",
        tools=tools,
        response_format={"type": "text"},
        temperature=0.7,
    )

    msg = response.choices[0].message

    # Si el modelo llama a una tool:
    if msg.tool_calls:
        for tool_call in msg.tool_calls:
            nombre_tool = tool_call.function.name
            argumentos = json.loads(tool_call.function.arguments)
            argumentos["file_path"] = INVENTARIO_FILE

            # Ejecutamos la función Python correspondiente
            resultado_tool = TOOL_FUNCTIONS[nombre_tool](**argumentos)

            # Añadimos la respuesta de la tool
            messages.append(msg)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": [{"type": "text", "text": resultado_tool}],
            })

            # Llamada final del modelo con la información de la tool
            final = client.chat.completions.create(
                messages=messages,
                model="openai/gpt-4.1",
                temperature=0.7,
            )

            return final.choices[0].message.content

    # Si NO usa tools (respuesta normal)
    return msg.content