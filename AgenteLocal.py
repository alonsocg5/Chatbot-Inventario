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

            "Tu objetivo es ayudar al usuario a gestionar el inventario correctamente, con respuestas amables y claras."
        )
    }]

print("Agente de Inventario iniciado.")
print("Escribe tu pregunta. Escribe 'salir' para terminar.\n")

while True:
    
    user_input = input("Tú: ")

    if user_input.lower() in ["salir", "exit", "quit"]:
        print("Adiós!")
        break

    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        messages = messages,
        model = "openai/gpt-4.1",
        tools = tools,
        response_format = response_format,
        temperature = 1,
        top_p = 1,
    )

    msg = response.choices[0].message

    if msg.tool_calls:
        for tool_call in msg.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments)

            result = locals()[tool_name](**tool_args)

            messages.append(msg)
            messages.append({  
                "role": "tool",
                "tool_call_id": tool_call.id,  
                "content": [{
                    "type": "text",
                    "text": str(result),
                }],
            })

            final_response = client.chat.completions.create(
                messages = messages,
                model = "openai/gpt-4.1",
                temperature = 1,
                top_p = 1,
            )

            print("Respuesta: " + final_response.choices[0].message.content)
            break
    else:
        print("Respuesta: " + msg.content)