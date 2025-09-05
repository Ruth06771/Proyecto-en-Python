from flask import Flask, request, render_template
import pymysql
from urllib.parse import urlencode

app = Flask(__name__)

# Configuración de la base de datos
db_config = {
    'host': 'localhost',
    'user': 'tu_usuario',
    'password': 'tu_contraseña',
    'database': 'nombre_base_de_datos',
    'cursorclass': pymysql.cursors.DictCursor
}

@app.route('/historial_tarjetas')
def historial_tarjetas():
    # Capturar filtros
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    accion = request.args.get('accion', '')
    usuario = request.args.get('usuario', '')
    tarjeta = request.args.get('tarjeta', '')

    # Construir query dinámico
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

    # Ejecutar consulta
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        cursor.execute(query, params)
        resultados = cursor.fetchall()
    connection.close()

    # Construir query string para exportar
    query_string = urlencode(request.args)

    return render_template('historial_tarjetas.html',
                           resultados=resultados,
                           fecha_desde=fecha_desde,
                           fecha_hasta=fecha_hasta,
                           accion=accion,
                           usuario=usuario,
                           tarjeta=tarjeta,
                           query_string=query_string)

if __name__ == "__main__":
    app.run(debug=True)
