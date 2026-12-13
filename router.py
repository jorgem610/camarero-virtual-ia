from typing import Literal
from pydantic import BaseModel
from google.genai import types
from chat import client
from config import MODEL


class Clasificacion(BaseModel):
    tipo: Literal["saludo", "carta", "fuera_de_tema"]


PROMPT_ROUTER = """
Clasifica el mensaje de un cliente de un bar en una de estas categorías:
- saludo: saludos, despedidas o agradecimientos ("hola", "gracias", "adiós")
- carta: preguntas sobre platos, bebidas, precios, ingredientes o alérgenos. También preguntas cortas que continúan la conversación ("¿y el más barato?", "¿y ese lleva gluten?")
- fuera_de_tema: cualquier otra cosa

<mensaje>
{mensaje}
</mensaje>
"""


def clasificar(mensaje):
    response = client.models.generate_content(
        model=MODEL,
        contents=PROMPT_ROUTER.format(mensaje=mensaje),
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
            response_schema=Clasificacion,
        ),
    )
    return response.parsed.tipo