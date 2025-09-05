from flask import Flask, render_template_string, request, redirect, url_for
import pymysql

app = Flask(__name__)
app.secret_key = 'TU_SECRETO_AQUI'

# Configuración de la base de datos
db_config = {
    'host': 'localhost',
    'user': 'tu_usuario',
    'password': 'tu_contraseña',
    'database': 'nombre_base_de_datos',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    return pymysql.connect(**db_config)

# Página principal: listado y búsqueda
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Actualizar estado de tarjeta
        tarjeta_id = request.form.get('id')
        nuevo_estado = request.form.get('estado')
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE tarjetas SET estado=%s WHERE id=%s", (nuevo_estado, tarjeta_id))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('index'))

    # Manejo de búsqueda
    busqueda = request.args.get('buscar', '').strip()
    param = f"%{busqueda}%"

    conn = get_db_connection()
    cursor = conn.cursor()
    
    if busqueda:
        sql = """
        SELECT * FROM tarjetas
        WHERE uid LIKE %s OR nombre_completo LIKE %s OR correo LIKE %s
        ORDER BY creada_en DESC
        """
        cursor.execute(sql, (param, param, param))
    else:
        sql = "SELECT * FROM tarjetas ORDER BY creada_en DESC"
        cursor.execute(sql)

    tarjetas = cursor.fetchall()
    cursor.close()
    conn.close()

   

    return render_template_string(template, tarjetas=tarjetas, busqueda=busqueda)

if __name__ == '__main__':
    app.run(debug=True)
