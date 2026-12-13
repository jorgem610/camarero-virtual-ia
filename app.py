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


def pintar(msg):
    with st.chat_message(msg["rol"], avatar=msg["avatar"]):
        st.markdown(msg["texto"])

        fotos = msg.get("fotos", [])
        for i in range(0, len(fotos), 3):
            columnas = st.columns(3)
            for col, f in zip(columnas, fotos[i:i + 3]):
                with col:
                    if f.get("imagen_url"):
                        st.image(f["imagen_url"], width="stretch")
                    st.markdown(f"**{f['nombre']}**")
                    st.caption(f.get("precio_texto", ""))

        pasos = msg.get("pasos", [])
        if pasos:
            with st.expander("🔍 Qué ha hecho por detrás"):
                for p in pasos:
                    st.code(p["sql"], language="sql")
                    st.caption(f"Resultados: {p['filas']}")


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
        pasos = []

        if tipo == "saludo":
            respuesta = "¡Hola! Soy el camarero virtual de El Capote. ¿Qué te apetece? 😊"
        elif tipo == "fuera_de_tema":
            respuesta = "¡Lo siento! Solo puedo ayudarte con la carta de El Capote. 🍺"
        else:
            add_user_message(st.session_state.messages, pregunta)
            respuesta, fotos, pasos = chat_con_tools(st.session_state.messages, system=SYSTEM)   

    # Enseñar la respuesta (con fotos)
    msg_bot = {"rol": "assistant", "avatar": "🍺", "texto": respuesta, "fotos": fotos, "pasos": pasos}
    st.session_state.pantalla.append(msg_bot)
    pintar(msg_bot)