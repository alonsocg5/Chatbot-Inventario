import streamlit as st
from AgenteInventario import ejecutar_mensaje 

# --- Configuración de página ---
st.set_page_config(
    page_title="Control de inventario",
    page_icon="🧩",
    layout="centered"
)

# --- Estilos CSS personalizados ---
st.markdown("""
<style>
.chat-container {
    max-width: 700px;
    margin: auto;
}

.user-bubble {
    background-color: #DCF8C6;
    padding: 12px 18px;
    border-radius: 12px;
    margin-bottom: 8px;
    width: fit-content;
    max-width: 80%;
}

.bot-bubble {
    background-color: #F1F0F0;
    padding: 12px 18px;
    border-radius: 12px;
    margin-bottom: 8px;
    width: fit-content;
    max-width: 80%;
}

.user-label {
    font-size: 12px;
    color: #555;
    margin-bottom: -4px;
}

.bot-label {
    font-size: 12px;
    color: #555;
    margin-bottom: -4px;
}
</style>
""", unsafe_allow_html=True)

# --- Título ---
st.title("Chatbot para el control de inventario")
st.write("Consulta, actualiza o crea productos de tu inventario de forma natural.")

# --- Inicializar estado ---
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

# --- Zona de mensajes ---
st.markdown("<div class='chat-container'>", unsafe_allow_html=True)

for rol, texto in st.session_state.mensajes:
    if rol == "user":
        st.markdown(f"""
        <div class='user-label'>Tú</div>
        <div class='user-bubble'>{texto}</div>
        """, unsafe_allow_html=True)
    elif rol == "assistant":
        st.markdown(f"""
        <div class='bot-label'>Asistente</div>
        <div class='bot-bubble'>{texto}</div>
        """, unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# --- Entrada del usuario ---
user_input = st.chat_input("Escribe tu consulta aquí...")

if user_input:
    # Guardar mensaje del usuario
    st.session_state.mensajes.append(("user", user_input))

    # Procesar respuesta
    respuesta = ejecutar_mensaje(user_input, st.session_state.mensajes)

    # Guardar respuesta del bot
    st.session_state.mensajes.append(("assistant", respuesta))

    # Refrescar interfaz
    st.rerun()