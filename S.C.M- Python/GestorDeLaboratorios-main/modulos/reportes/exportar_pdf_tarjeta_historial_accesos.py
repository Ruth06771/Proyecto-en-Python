from flask import Flask, request, render_template, make_response
import pymysql
from weasyprint import HTML

app = Flask(__name__)

db_config = {
    'host': 'localhost',
    'user': 'tu_usuario',
    'password': 'tu_contraseña',
    'database': 'nombre_base_de_datos',
    'charset': 'utf8mb4'
}

@app.route('/reporte_tarjetas')
def reporte_tarjetas():
    fecha_desde = request.args.get('fecha_desde')
    fecha_hasta = request.args.get('fecha_hasta')
    accion = request.args.get('accion')
    usuario = request.args.get('usuario')
    tarjeta = request.args.get('tarjeta')

    conn = pymysql.connect(**db_config)
    cursor = conn.cursor(pymysql.cursors.DictCursor)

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

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    # Renderizar HTML usando template separado
    html_out = render_template('reporte_tarjetas.html', rows=rows)

    pdf = HTML(string=html_out).write_pdf()

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=reporte_tarjetas.pdf'
    return response

if __name__ == '__main__':
    app.run(debug=True)
