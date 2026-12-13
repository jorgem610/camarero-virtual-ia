from sqlalchemy import MetaData, Table, Column, Integer, Text, Float, Boolean
from db import engine

metadata = MetaData()

platos = Table(
    "platos", metadata,
    Column("id", Integer, primary_key=True),
    Column("categoria", Text),
    Column("subcategoria", Text),
    Column("nombre", Text, nullable=False),
    Column("descripcion", Text),
    Column("precio", Float),
    Column("por_unidad", Boolean),
    Column("alergenos", Text),
    Column("imagen_url", Text),
)

if __name__ == "__main__":
    metadata.drop_all(engine)
    metadata.create_all(engine)
    print("✅ Tabla platos creada")