import logging
from typing import Literal
from openai import APIError
from pydantic import BaseModel, ValidationError
from chat import client
from config import MODEL_CHAT


class Clasificacion(BaseModel):
    tipo: Literal["saludo", "carta", "fuera_de_tema"]


PROMPT_ROUTER = """
Clasifica el mensaje de un cliente de un bar en una de estas categorías:
- saludo: saludos, despedidas o agradecimientos ("hola", "gracias", "adiós")
- carta: preguntas sobre platos, bebidas, precios, ingredientes o alérgenos. También preguntas cortas que continúan la conversación ("¿y el más barato?", "¿y ese lleva gluten?")
- fuera_de_tema: cualquier otra cosa
Si dudas, elige "carta".

Responde SOLO con un JSON así: {{"tipo": "carta"}}

<mensaje>
{mensaje}
</mensaje>
"""


def clasificar(mensaje):
    try:
        response = client.chat.completions.create(
            model=MODEL_CHAT,
            messages=[{"role": "user", "content": PROMPT_ROUTER.format(mensaje=mensaje)}],
            temperature=0,
            response_format={"type": "json_object"},
        )
        return Clasificacion.model_validate_json(response.choices[0].message.content).tipo
    except (APIError, ValidationError) as e:
        logging.warning("Error al clasificar, se trata como carta: %s", e)
        return "carta"      