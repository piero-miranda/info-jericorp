import streamlit as st
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import base64
from reportlab.platypus import Image
from pathlib import Path
import requests


# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Informes de servicio técnico y aplicaciones", page_icon="🧰", layout="centered")

st.title("🧾 Generador de Informes")
st.markdown("Completa el siguiente formulario para generar y descargar automáticamente tu informe técnico en PDF.")

# --- FORMULARIO ---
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
def generar_pdf(datos):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    elementos = []

    styles = getSampleStyleSheet()
    titulo = ParagraphStyle(name="Titulo", fontSize=16, leading=20, alignment=1, spaceAfter=20, bold=True)
    normal = styles["Normal"]

    # --- LOGO DESDE GITHUB ---
    logo_url = "https://raw.githubusercontent.com/tu_usuario/tu_repo/main/logo_3.png"  # cambia por tu permalink
    try:
        response = requests.get(logo_url)
        if response.status_code == 200:
            logo_bytes = BytesIO(response.content)
            logo = Image(logo_bytes, width=4*cm, height=4*cm)
            logo.hAlign = "CENTER"
            elementos.append(logo)
            elementos.append(Spacer(1, 12))
        else:
            elementos.append(Paragraph("<i>⚠️ No se pudo cargar el logo (error de conexión)</i>", normal))
            elementos.append(Spacer(1, 12))
    except Exception as e:
        elementos.append(Paragraph(f"<i>⚠️ Error al cargar el logo: {e}</i>", normal))
        elementos.append(Spacer(1, 12))

    # --- TÍTULO ---
    elementos.append(Paragraph("<b>Informe de servicio técnico</b>", titulo))
    elementos.append(Spacer(1, 12))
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
    elementos.append(Paragraph(f"<i>Informe generado automáticamente por Jericorp el {fecha_hoy}</i>", normal))

    doc.build(elementos)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

# --- GENERAR Y DESCARGAR AUTOMÁTICAMENTE ---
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

        pdf_bytes = generar_pdf(datos)

        # Codificar PDF para descarga inmediata
        b64 = base64.b64encode(pdf_bytes).decode()
        href = f'<a href="data:application/pdf;base64,{b64}" download="Informe_{cliente}_{equipo}.pdf">Haz clic aquí si la descarga no inicia automáticamente</a>'

        st.success("✅ Informe generado correctamente. La descarga debería comenzar en breve.")
        st.markdown(href, unsafe_allow_html=True)

        # Auto-descarga (mediante un script)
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

