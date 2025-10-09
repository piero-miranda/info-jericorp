import streamlit as st
import streamlit_authenticator as stauth
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import base64

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Informes Jericorp", page_icon="🧰", layout="centered")

# --- USUARIOS REGISTRADOS ---
usuarios = {
    "piero": {"name": "Piero Miranda", "password": "1234"},
    "angello": {"name": "Angello Tapia", "password": "5678"},
    "valeria": {"name": "Valeria López", "password": "abcd"}
}

# --- AUTENTICACIÓN ---
authenticator = stauth.Authenticate(
    credentials={"usernames": usuarios},
    cookie_name="jericorp_app",
    key="jericorp_auth",
    cookie_expiry_days=1
)

# --- LOGIN ---
login_info = authenticator.login(location="main")

# Manejo seguro del login_info
nombre_usuario = None
nombre = None
autenticado = False

if login_info:
    nombre_usuario = login_info.get("username")
    nombre = login_info.get("name")
    autenticado = login_info.get("authenticated")

# --- VERIFICACIÓN DE AUTENTICACIÓN ---
if not autenticado:
    st.warning("Por favor, inicia sesión para generar informes.")
    st.stop()

# --- CONTENIDO PRINCIPAL ---
authenticator.logout("Cerrar sesión", "sidebar")
st.sidebar.write(f"👤 Usuario: {nombre}")

st.title("🧾 Generador de Informes Técnicos - Jericorp")
st.markdown(f"Bienvenido, **{nombre}**. Completa el formulario para generar tu informe técnico en PDF.")

with st.form("informe_form"):
    st.subheader("Información general")
    cliente = st.text_input("Nombre del cliente")
    equipo = st.text_input("Nombre del equipo")
    marca = st.text_input("Marca")
    modelo = st.text_input("Modelo")
    serie = st.text_input("Serie")

    st.subheader("Detalles del servicio")
    fecha_inicio = st.date_input("Fecha de inicio de servicio")
    hora_inicio = st.time_input("Hora de inicio de servicio")
    fecha_fin = st.date_input("Fecha de fin de servicio")
    hora_fin = st.time_input("Hora de fin de servicio")

    tipo_trabajo = st.selectbox(
        "Tipo de trabajo realizado",
        ["Mantenimiento correctivo", "Mantenimiento preventivo", "Instalación", "Inspección"]
    )

    problema = st.text_area("Problema o evento reportado")
    actividades = st.text_area("Descripción de actividades realizadas")
    observaciones = st.text_area("Observaciones")
    estado_final = st.selectbox("Estado final del equipo", ["Operativo", "Inoperativo", "Observado"])

    generar = st.form_submit_button("📄 Generar y descargar PDF")

# --- FUNCIÓN PARA GENERAR EL PDF ---
def generar_pdf(datos, tecnico):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    elementos = []

    styles = getSampleStyleSheet()
    titulo = ParagraphStyle(name="Titulo", fontSize=16, leading=20, alignment=1, spaceAfter=20, bold=True)
    normal = styles["Normal"]

    # Título principal
    elementos.append(Paragraph("<b>Informe de servicio técnico</b>", titulo))
    elementos.append(Spacer(1, 12))

    # Tabla con información del equipo
    data = [
        ["Cliente:", datos["cliente"]],
        ["Equipo:", datos["equipo"]],
        ["Modelo:", datos["modelo"]],
        ["Marca:", datos["marca"]],
        ["Serie:", datos["serie"]],
        ["Fecha de inicio:", f"{datos['fecha_inicio']} {datos['hora_inicio']}"],
        ["Fecha de fin:", f"{datos['fecha_fin']} {datos['hora_fin']}"],
        ["Tipo de trabajo:", datos["tipo_trabajo"]],
        ["Estado final:", datos["estado_final"]],
    ]

    table = Table(data, colWidths=[5*cm, 10*cm])
    table.setStyle(TableStyle([
        ("BOX", (0,0), (-1,-1), 1, colors.black),
        ("INNERGRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("BACKGROUND", (0,0), (0,-1), colors.whitesmoke),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE")
    ]))
    elementos.append(table)
    elementos.append(Spacer(1, 20))

    # Secciones de texto
    secciones = [
        ("Problema o evento reportado", datos["problema"]),
        ("Descripción de actividades realizadas", datos["actividades"]),
        ("Observaciones", datos["observaciones"]),
    ]

    for titulo, contenido in secciones:
        elementos.append(Paragraph(f"<b>{titulo}:</b>", normal))
        elementos.append(Paragraph(contenido or "—", normal))
        elementos.append(Spacer(1, 12))

    # Pie de página
    elementos.append(Spacer(1, 40))
    fecha_hoy = datetime.now().strftime("%d/%m/%Y %H:%M")
    elementos.append(Paragraph(f"<i>Informe generado por {tecnico} el {fecha_hoy}</i>", normal))

    doc.build(elementos)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

# --- GENERAR Y DESCARGAR ---
if generar:
    if not cliente or not equipo:
        st.error("Por favor, completa al menos el nombre del cliente y del equipo.")
    else:
        datos = {
            "cliente": cliente,
            "equipo": equipo,
            "modelo": modelo,
            "marca": marca,
            "serie": serie,
            "fecha_inicio": fecha_inicio,
            "hora_inicio": hora_inicio.strftime("%H:%M"),
            "fecha_fin": fecha_fin,
            "hora_fin": hora_fin.strftime("%H:%M"),
            "tipo_trabajo": tipo_trabajo,
            "problema": problema,
            "actividades": actividades,
            "observaciones": observaciones,
            "estado_final": estado_final
        }

        tecnico = nombre
        pdf_bytes = generar_pdf(datos, tecnico)

        # Codificar PDF para descarga automática
        b64 = base64.b64encode(pdf_bytes).decode()
        href = f'<a href="data:application/pdf;base64,{b64}" download="Informe_{cliente}_{equipo}.pdf">Haz clic aquí si la descarga no inicia automáticamente</a>'

        st.success(f"✅ Informe generado correctamente por {tecnico}.")
        st.markdown(href, unsafe_allow_html=True)

        js = f"""
        <script>
        const link = document.createElement('a');
        link.href = 'data:application/pdf;base64,{b64}';
        link.download = 'Informe_{cliente}_{equipo}.pdf';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        </script>
        """
        st.markdown(js, unsafe_allow_html=True)
