from chat import add_user_message, chat_con_tools_stream
from db import obtener_esquema
from router import clasificar

SYSTEM = f"""
Eres el camarero virtual de El Capote, un bar de Soria. Ayudas a los clientes con la carta.

<esquema>
{obtener_esquema()}
</esquema>

<reglas>
- Para cualquier pregunta sobre platos, bebidas, precios o alérgenos, usa SIEMPRE la tool consultar_carta. Nunca inventes datos.
- Para buscar por nombre, usa LIKE sin distinguir mayúsculas. Ejemplo: WHERE LOWER(nombre) LIKE '%torrezno%'
- Si hace falta contar o sumar, hazlo en SQL (COUNT, SUM, AVG).
- Responde en español, corto y amable. Si el precio es por unidad, dilo.
- Si preguntan por comida, recuerda que la ración de pan son 0,60 € por persona.
- Si preguntan por bebidas, recuerda que en terraza tienen un 20% de incremento.
- Los precios llevan el IVA incluido.
- Alérgenos: da solo lo que diga la carta y recomienda siempre confirmarlo con el personal.
- Si preguntan algo que no es de la carta, di amablemente que solo puedes ayudar con la carta.
- En los SELECT de platos, incluye siempre las columnas nombre, precio e imagen_url.
</reglas>
"""


def main():
    messages = []
    print("🍺 Camarero virtual de El Capote (escribe 'salir' para terminar)\n")

    while True:
        texto = input("Tú: ")
        if texto.lower() == "salir":
            break
        if not texto.strip():
            continue

        tipo = clasificar(texto)
        print(f"   🚦 {tipo}")

        if tipo == "saludo":
            print("🍺: ¡Hola! Soy el camarero virtual de El Capote. ¿Qué te apetece? Pregúntame por la carta. 😊\n")

        elif tipo == "fuera_de_tema":
            print("🍺: ¡Lo siento! Solo puedo ayudarte con la carta de El Capote. 🍺\n")

        else:
            add_user_message(messages, texto)
            print("🍺: ", end="")
            chat_con_tools_stream(messages, system=SYSTEM)


if __name__ == "__main__":
    main()