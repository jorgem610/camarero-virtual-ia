import json

with open("carta.json", encoding="utf-8") as f:
    carta = json.load(f)

con = [p for p in carta["platos"] if p["alergenos"]]
print(f"Platos: {len(carta['platos'])} | Con alérgenos: {len(con)}\n")

categoria_actual = ""
for p in carta["platos"]:
    if p["categoria"] != categoria_actual:
        categoria_actual = p["categoria"]
        print(f"\n=== {categoria_actual} ===")
    alergenos = ", ".join(p["alergenos"]) or "—"
    print(f"{p['nombre']:<45} {alergenos}")