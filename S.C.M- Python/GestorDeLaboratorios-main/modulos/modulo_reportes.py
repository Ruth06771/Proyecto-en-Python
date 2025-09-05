from flask import Flask, render_template
import pymysql

app = Flask(__name__)

# Configuración de la base de datos
db_config = {
    'host': 'localhost',
    'user': 'tu_usuario',
    'password': 'tu_contraseña',
    'database': 'nombre_base_de_datos',
    'cursorclass': pymysql.cursors.DictCursor
}

@app.route('/historial_accesos')
def historial_accesos():
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        sql = "SELECT * FROM historial_accesos ORDER BY fecha DESC"
        cursor.execute(sql)
        resultados = cursor.fetchall()
    connection.close()

    return render_template('historial_accesos.html', resultados=resultados)

if __name__ == '__main__':
    app.run(debug=True)
