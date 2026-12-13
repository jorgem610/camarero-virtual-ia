from sqlalchemy import text
from db import engine

with engine.begin() as conn:
    conn.execute(text("UPDATE platos SET imagen_url = 'imagenes/torrezno.webp'"))

print("✅ Fotos de ejemplo puestas")