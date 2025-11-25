from flask import Flask, send_file, render_template_string, request
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from datetime import datetime
import io, os

app = Flask(__name__)

# ==========================================================
# CONFIGURACIÓN
# ==========================================================
LOGO_PATH = "static/img/logo_empresa.png"  # reemplaza si tu logo tiene otra ruta
COLOR_PRINCIPAL = colors.HexColor("#154360")  # Azul corporativo
COLOR_SECUNDARIO = colors.HexColor("#1F618D")
COLOR_TEXTO = colors.HexColor("#212F3D")

# ==========================================================
# FORMULARIO INICIAL
# ==========================================================
@app.route("/")
def home():
    return render_template_string("""
    <h2>📄 Generador de PDF Profesional - Laboratorio</h2>
    <form action="/pdf" method="get">
        <label>Equipo: <input type="text" name="equipo" value="Servidor-Linux"></label><br><br>
        <label>Código: <input type="text" name="codigo" value="4672"></label><br><br>
        <label>Responsable: <input type="text" name="responsable" value="Departamento de Seguridad TI"></label><br><br>
        <label>Descripción:<br><textarea name="descripcion" cols="60" rows="5">Intento de autenticación fallido por usuario root detectado en /var/log/secure.</textarea></label><br><br>
        <button type="submit">Generar PDF</button>
    </form>
    """)

# ==========================================================
# FUNCIÓN PARA GENERAR PDF
# ==========================================================
@app.route("/pdf")
def generar_pdf():
    equipo = request.args.get("equipo", "Equipo-Desconocido")
    codigo = request.args.get("codigo", "0000")
    responsable = request.args.get("responsable", "Sin asignar")
    descripcion = request.args.get("descripcion", "Sin descripción disponible.")
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # ==========================================================
    # ENCABEZADO
    # ==========================================================
    c.setFillColor(COLOR_PRINCIPAL)
    c.rect(0, height - 80, width, 80, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 50, "ACTA DE INCIDENCIA - SISTEMA LINUX")

    if os.path.exists(LOGO_PATH):
        c.drawImage(LOGO_PATH, width - 150, height - 70, width=100, height=50, mask='auto')

    # ==========================================================
    # BLOQUE DE INFORMACIÓN PRINCIPAL
    # ==========================================================
    y = height - 120
    c.setFillColor(COLOR_TEXTO)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Datos del Incidente")
    y -= 10
    c.setStrokeColor(COLOR_SECUNDARIO)
    c.setLineWidth(1)
    c.line(50, y, 550, y)
    y -= 25

    c.setFont("Helvetica", 11)
    c.drawString(60, y, f"Equipo: {equipo}")
    y -= 15
    c.drawString(60, y, f"Código de evento: {codigo}")
    y -= 15
    c.drawString(60, y, f"Responsable: {responsable}")
    y -= 15
    c.drawString(60, y, f"Fecha de generación: {fecha}")

    # ==========================================================
    # BLOQUE DE DESCRIPCIÓN
    # ==========================================================
    y -= 40
    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(COLOR_TEXTO)
    c.drawString(50, y, "Descripción del Evento")
    y -= 10
    c.setStrokeColor(COLOR_SECUNDARIO)
    c.line(50, y, 550, y)
    y -= 20

    c.setFont("Helvetica", 11)
    text = c.beginText(60, y)
    text.setLeading(14)
    for line in descripcion.split("\n"):
        text.textLine(line)
    c.drawText(text)
    y = text.getY() - 30

    # ==========================================================
    # BLOQUE DE ANÁLISIS Y CONCLUSIÓN
    # ==========================================================
    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(COLOR_TEXTO)
    c.drawString(50, y, "Análisis y Conclusión")
    y -= 10
    c.setStrokeColor(COLOR_SECUNDARIO)
    c.line(50, y, 550, y)
    y -= 20
    c.setFont("Helvetica", 11)
    c.drawString(60, y, "Tras el análisis de registros, se confirma que la incidencia requiere revisión manual.")
    y -= 15
    c.drawString(60, y, "Se recomienda verificar credenciales de acceso, reforzar políticas PAM y revisar autenticaciones SSH.")

    # ==========================================================
    # FIRMA / PIE DE PÁGINA
    # ==========================================================
    y -= 70
    c.setStrokeColor(colors.grey)
    c.line(300, y, 550, y)
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.grey)
    c.drawString(320, y - 12, "Firma del Responsable de Seguridad")

    c.setFont("Helvetica-Oblique", 8)
    c.setFillColor(colors.grey)
    c.drawString(50, 40, "Documento generado automáticamente por LogWatch AI - Laboratorio de Formatos v2.0")

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=False, download_name="acta_profesional.pdf", mimetype="application/pdf")

# ==========================================================
# EJECUCIÓN LOCAL
# ==========================================================
if __name__ == "__main__":
    app.run(debug=True, port=5005)
