import streamlit as st
from chat import add_user_message, chat_con_tools
from router import clasificar
from main import SYSTEM

st.set_page_config(page_title="El Capote", page_icon="🍺")
st.title("🍺 Camarero virtual de El Capote")
st.caption("Pregúntame por la carta: platos, bebidas y precios.")

if "messages" not in st.session_state:
    st.session_state.messages = []      
if "pantalla" not in st.session_state:
    st.session_state.pantalla = []      


# Dibuja un mensaje (texto + fotos si tiene)
def pintar(msg):
    with st.chat_message(msg["rol"], avatar=msg["avatar"]):
        st.markdown(msg["texto"])
        for f in msg.get("fotos", []):
            st.image(f["imagen_url"], caption=f"{f['nombre']} · {f['precio']:.2f} €", width=300)


# 1. Pintar todos los mensajes anteriores
for msg in st.session_state.pantalla:
    pintar(msg)


# 2. La caja para escribir
pregunta = st.chat_input("Escribe tu pregunta...")

if pregunta:
    # Enseñar la pregunta del cliente
    msg_user = {"rol": "user", "avatar": "🙂", "texto": pregunta}
    st.session_state.pantalla.append(msg_user)
    pintar(msg_user)

    # Pensar la respuesta
    with st.spinner("Mirando la carta..."):
        tipo = clasificar(pregunta)
        fotos = []

        if tipo == "saludo":
            respuesta = "¡Hola! Soy el camarero virtual de El Capote. ¿Qué te apetece? 😊"
        elif tipo == "fuera_de_tema":
            respuesta = "¡Lo siento! Solo puedo ayudarte con la carta de El Capote. 🍺"
        else:
            add_user_message(st.session_state.messages, pregunta)
            respuesta, fotos = chat_con_tools(st.session_state.messages, system=SYSTEM)

    # Enseñar la respuesta (con fotos)
    msg_bot = {"rol": "assistant", "avatar": "🍺", "texto": respuesta, "fotos": fotos}
    st.session_state.pantalla.append(msg_bot)
    pintar(msg_bot)