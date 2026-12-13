from pydantic import BaseModel
from pathlib import Path
from google.genai import types
from chat import client
from config import MODEL_GEMINI
import json

class Plato(BaseModel):
    categoria: str
    subcategoria: str 
    nombre: str
    descripcion: str
    precio: float
    por_unidad: bool
    alergenos: list[str]


class Carta(BaseModel):
    platos: list[Plato]


PROMPT = """
Extrae TODOS los platos y bebidas de estas fotos de la carta de un bar o restaurante.

<reglas>
- "categoria": el título de la sección donde aparece el plato, tal cual está escrito en la carta (por ejemplo: ENSALADAS, CARNES, MONTADITOS).
- "subcategoria": si dentro de la sección hay apartados (como los tipos de vino), pon el apartado. Si no, déjala vacía.
- "precio" es un número (ejemplo: 5.50). No pongas el símbolo de moneda.
- "por_unidad" es true si el precio es por unidad (ud., uds., unidad).
- "descripcion": los ingredientes o la guarnición que vengan escritos. Vacía si no hay.
- "alergenos": según los iconos o símbolos y la leyenda de la carta, si la hay. Si no estás seguro, déjalo vacío.
- Copia los nombres tal cual aparecen. No inventes nada.
</reglas>
"""

def leer_carta(carpeta="carta"):
    archivos = []
    for ruta in sorted(Path(carpeta).iterdir()):
        if ruta.suffix.lower() in [".jpg", ".jpeg", ".png", ".pdf"]:
            print(f"Subiendo {ruta.name}...")
            archivos.append(client.files.upload(file=ruta))

    print("Leyendo la carta")
    response = client.models.generate_content(
        model = MODEL_GEMINI,
        contents=[*archivos, PROMPT],
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Carta,
        ),
    )

    return response.parsed  

def guardar_json(carta, archivo="carta.json"):
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(carta.model_dump(), f, indent=2, ensure_ascii=False)      
    print(f"✅ {len(carta.platos)} platos guardados en {archivo}")


if __name__ == "__main__":
    carta = leer_carta()
    guardar_json(carta)