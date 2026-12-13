import json
from sqlalchemy import text
from db import engine


def cargar_carta(archivo="carta.json"):
    with open(archivo, encoding="utf-8") as f:
        carta = json.load(f)

    with engine.begin() as conn:
        conn.execute(text("DELETE FROM platos"))
        for plato in carta["platos"]:
            conn.execute(
                text("""
                    INSERT INTO platos (categoria, subcategoria, nombre, descripcion, precio, por_unidad, alergenos)
                    VALUES (:categoria, :subcategoria, :nombre, :descripcion, :precio, :por_unidad, :alergenos)
                """),
                {**plato, "alergenos": ", ".join(plato["alergenos"])},
            )

    print(f"✅ {len(carta['platos'])} platos cargados en la base de datos")


if __name__ == "__main__":
    cargar_carta()