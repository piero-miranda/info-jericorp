import streamlit as st
import streamlit_authenticator as stauth

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Inicio de sesión - Jericorp", page_icon="🧰", layout="centered")

# --- TÍTULO Y DESCRIPCIÓN ---
st.title("🔐 Inicio de sesión en Jericorp")
st.markdown("Por favor, inicia sesión para acceder al generador de informes técnicos.")

# --- USUARIOS REGISTRADOS ---
nombres = ["Piero Miranda", "Angello Tapia"]
usuarios = ["pmiranda", "atapia"]

# --- CONTRASEÑAS HASHED (usa las que generes con stauth.Hasher) ---
hashed_passwords = [
    "$2b$12$EjemploHash1...",  # Hash de piero123
    "$2b$12$EjemploHash2..."   # Hash de ange123
]

# --- CREDENCIALES ---
credentials = {
    "usernames": {
        usuarios[0]: {"name": nombres[0], "password": hashed_passwords[0]},
        usuarios[1]: {"name": nombres[1], "password": hashed_passwords[1]},
    }
}

# --- AUTENTICADOR ---
authenticator = stauth.Authenticate(
    credentials,
    cookie_name="jericorp_app",
    key="jericorp_auth",
    cookie_expiry_days=1
)

# --- LOGIN ---
try:
    authenticator.login(location="main")
except Exception as e:
    st.error(f"Error de autenticación: {e}")

# --- LÓGICA DESPUÉS DEL LOGIN ---
if st.session_state.get("authentication_status"):
    nombre = st.session_state["name"]
    usuario = st.session_state["username"]
    st.success(f"Bienvenido, {nombre} 👋")
    st.toast("Redirigiendo al generador de informes...", icon="🧾")
    st.switch_page("report.py")

elif st.session_state.get("authentication_status") is False:
    st.error("❌ Usuario o contraseña incorrectos.")

elif st.session_state.get("authentication_status") is None:
    st.info("Por favor, ingresa tus credenciales para continuar.")
