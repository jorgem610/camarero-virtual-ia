import json
import re
from statistics import mean
from chat import add_user_message, chat_con_tools
from main import SYSTEM


def contiene(texto, palabra):
    # Palabra completa: "no" no debe contar dentro de "provolone"
    return re.search(rf"(?<!\w){re.escape(palabra.lower())}(?!\w)", texto.lower()) is not None


def evaluar_pregunta(caso):
    messages = []
    add_user_message(messages, caso["pregunta"])
    respuesta, fotos, pasos = chat_con_tools(messages, system=SYSTEM)

    tarjetas = " ".join(f"{f['nombre']} {f.get('precio_texto', '')}" for f in fotos)
    texto = respuesta + " " + tarjetas
    encontrados = [p for p in caso["debe_incluir"] if contiene(texto, p)]
    nota = len(encontrados) / len(caso["debe_incluir"]) * 10

    return {
        "pregunta": caso["pregunta"],
        "nota": nota,
        "faltan": [p for p in caso["debe_incluir"] if p not in encontrados],
        "respuesta": respuesta,
    }


def main():
    with open("eval_dataset.json", encoding="utf-8") as f:
        dataset = json.load(f)

    resultados = [evaluar_pregunta(caso) for caso in dataset]

    for r in resultados:
        icono = "✅" if r["nota"] == 10 else "❌"
        print(f"{icono} {r['nota']:.0f}/10  {r['pregunta']}")
        if r["faltan"]:
            print(f"      Faltan: {r['faltan']}")
            print(f"      Respondió: {r['respuesta'][:150]}...")

    print(f"\n📊 Nota media: {mean(r['nota'] for r in resultados):.1f}/10")


if __name__ == "__main__":
    main()