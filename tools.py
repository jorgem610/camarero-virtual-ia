from google.genai import types
from db import ejecutar_consulta



consultar_carta_schema = {
    "name": "consultar_carta",
    "description": (
        "Ejecuta una consulta SQL SELECT sobre la carta del bar y devuelve los resultados. "
        "Úsala siempre que el cliente pregunte por platos, bebidas, precios, categorías o alérgenos. "
        "Devuelve una lista de filas con sus columnas."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "sql": {
                "type": "string",
                "description": "Consulta SQL SELECT compatible con PostgreSQL y SQLite, usando las tablas y columnas del esquema.",
            }
        },
        "required": ["sql"],
    },
}


TOOLS_CONFIG = [
    {"type": "function", "function": consultar_carta_schema},
]


# 3. La agenda nombre → función
tools_disponibles = {
    "consultar_carta": ejecutar_consulta,
}


def run_tool(nombre, args):
    funcion = tools_disponibles[nombre]
    try:
        resultado = funcion(**args)
    except Exception as e:
        resultado = f"Error: {e}"
    return resultado