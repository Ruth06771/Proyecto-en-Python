from flask import Flask, request, make_response, render_template_string
import pymysql
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)

# Configuración de la base de datos
db_config = {
    'host': 'localhost',
    'user': 'tu_usuario',
    'password': 'tu_contraseña',
    'database': 'tu_base_de_datos',
    'cursorclass': pymysql.cursors.DictCursor
}

@app.route('/reporte_tarjetas')
def reporte_tarjetas():
    # Obtener filtros
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    accion = request.args.get('accion', '')
    usuario = request.args.get('usuario', '')
    tarjeta = request.args.get('tarjeta', '')

    # Construir consulta
    query = "SELECT * FROM historial_tarjetas WHERE 1=1"
    params = []

    if fecha_desde:
        query += " AND ejecutado_en >= %s"
        params.append(fecha_desde + " 00:00:00")
    if fecha_hasta:
        query += " AND ejecutado_en <= %s"
        params.append(fecha_hasta + " 23:59:59")
    if accion:
        query += " AND accion = %s"
        params.append(accion)
    if usuario:
        query += " AND ejecutado_por LIKE %s"
        params.append(f"%{usuario}%")
    if tarjeta:
        query += " AND UID LIKE %s"
        params.append(f"%{tarjeta}%")

    query += " ORDER BY ejecutado_en DESC"

    # Conectar y ejecutar consulta
    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor() as cursor:
            cursor.execute(query, params)
            resultados = cursor.fetchall()
    finally:
        connection.close()

    # Crear PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []

    styles = getSampleStyleSheet()
    title = Paragraph("Reporte de Altas y Bajas de Tarjetas RFID", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    # Construir tabla de datos
    data = [['ID', 'UID', 'Nombre', 'Acción', 'Ejecutado por', 'Fecha y Hora']]
    for row in resultados:
        data.append([
            row['id'],
            row['uid'],
            row['nombre_completo'],
            row['accion'],
            row['ejecutado_por'],
            str(row['ejecutado_en'])
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold')
    ]))
    elements.append(table)

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()

    # Responder PDF
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=reporte_tarjetas.pdf'
    return response

if __name__ == '__main__':
    app.run(debug=True)
