import json
from pathlib import Path
from pydantic import BaseModel
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, MODEL_GEMINI

client = genai.Client(                                   
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(api_version="v1beta"),
)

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
- "alergenos": muchas cartas indican los alérgenos con iconos pequeños junto a cada plato.
  1. Primero busca la LEYENDA de la carta, que dice qué alérgeno es cada icono o color.
     La leyenda puede aparecer solo en UNA de las fotos: úsala para TODAS las fotos.
  2. Después, mira los iconos que hay al lado de cada plato y tradúcelos con esa leyenda.
  3. Escribe los alérgenos en minúsculas: "gluten", "lácteos", "huevos"...
  4. Si un plato no tiene iconos, o no lo ves claro, déjalo vacío. Es mejor vacío que mal.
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