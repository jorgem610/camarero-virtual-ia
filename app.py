import streamlit as st
from chat import add_user_message, chat_con_tools_stream
from router import clasificar
from main import SYSTEM

st.set_page_config(page_title="Camarero virtual", page_icon="🍺")
st.title("🍺 Camarero virtual")
st.caption("Pregúntame por la carta: platos, bebidas y precios.")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pantalla" not in st.session_state:
    st.session_state.pantalla = []


def pintar_extras(fotos, pasos):
    for i in range(0, len(fotos), 3):
        columnas = st.columns(3)
        for col, f in zip(columnas, fotos[i:i + 3]):
            with col:
                if f.get("imagen_url"):
                    st.image(f["imagen_url"], width="stretch")
                st.markdown(f"**{f['nombre']}**")
                st.caption(f.get("precio_texto", ""))

    if pasos:
        with st.expander("🔍 Qué ha hecho por detrás"):
            for p in pasos:
                st.code(p["sql"], language="sql")
                st.caption(f"Resultados: {p['filas']}")


def pintar(msg):
    with st.chat_message(msg["rol"], avatar=msg["avatar"]):
        st.markdown(msg["texto"])
        pintar_extras(msg.get("fotos", []), msg.get("pasos", []))


for msg in st.session_state.pantalla:
    pintar(msg)

pregunta = st.chat_input("Escribe tu pregunta...")

if pregunta:
    msg_user = {"rol": "user", "avatar": "🙂", "texto": pregunta}
    st.session_state.pantalla.append(msg_user)
    pintar(msg_user)

    with st.spinner("Pensando..."):
        tipo = clasificar(pregunta)

    fotos = []
    pasos = []
    with st.chat_message("assistant", avatar="🍺"):
        if tipo == "saludo":
            respuesta = "¡Hola! Soy el camarero virtual. ¿Qué te apetece? 😊"
            st.markdown(respuesta)
        elif tipo == "fuera_de_tema":
            respuesta = "¡Lo siento! Solo puedo ayudarte con la carta. 🍺"
            st.markdown(respuesta)
        else:
            add_user_message(st.session_state.messages, pregunta)
            respuesta = st.write_stream(
                chat_con_tools_stream(st.session_state.messages, fotos, pasos, system=SYSTEM)
            )
            pintar_extras(fotos, pasos)

    st.session_state.pantalla.append(
        {"rol": "assistant", "avatar": "🍺", "texto": respuesta, "fotos": fotos, "pasos": pasos}
    )