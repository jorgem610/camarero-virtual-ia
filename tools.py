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
                "description": "Consulta SQL SELECT válida para SQLite, usando las tablas y columnas del esquema.",
            }
        },
        "required": ["sql"],
    },
}


# 2. El paquete de tools (DESPUÉS del schema)
TOOLS_CONFIG = types.Tool(function_declarations=[consultar_carta_schema])


# 3. La agenda nombre → función
tools_disponibles = {
    "consultar_carta": ejecutar_consulta,
}


# 4. Ejecutar la tool que pida el LLM
def run_tool(llamada):
    funcion = tools_disponibles[llamada.name]
    try:
        resultado = funcion(**llamada.args)
    except Exception as e:
        resultado = f"Error: {e}"
    return resultado