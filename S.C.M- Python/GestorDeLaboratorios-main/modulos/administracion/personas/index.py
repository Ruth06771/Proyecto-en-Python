from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql

app = Flask(__name__)
app.secret_key = "TU_SECRETO_AQUI"  # Cambiar por algo seguro

# Configuración de la base de datos
db_config = {
    "host": "localhost",
    "user": "tu_usuario",
    "password": "tu_contraseña",
    "database": "nombre_base_de_datos"
}

# Función para obtener conexión
def get_db_connection():
    return pymysql.connect(
        host=db_config["host"],
        user=db_config["user"],
        password=db_config["password"],
        database=db_config["database"],
        cursorclass=pymysql.cursors.DictCursor
    )

# Ruta para listar personas y búsqueda
@app.route('/personas', methods=['GET'])
def personas_index():
    if 'usuario' not in session or session.get('rol') != 'admin':
        return redirect(url_for('login', error="Acceso no autorizado"))

    buscar = request.args.get('buscar', '').strip()
    personas = []

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            if buscar:
                param = f"%{buscar}%"
                sql = """
                SELECT * FROM personas
                WHERE nombre_completo LIKE %s
                OR documento_identidad LIKE %s
                OR correo LIKE %s
                ORDER BY nombre_completo ASC
                """
                cursor.execute(sql, (param, param, param))
            else:
                cursor.execute("SELECT * FROM personas ORDER BY nombre_completo ASC")
            
            personas = cursor.fetchall()
    finally:
        conn.close()

    return render_template("personas.html", personas=personas, buscar=buscar)

# Ruta para eliminar persona
@app.route('/personas/eliminar', methods=['POST'])
def eliminar_persona():
    if 'usuario' not in session or session.get('rol') != 'admin':
        return redirect(url_for('login', error="Acceso no autorizado"))

    persona_id = request.form.get('id')
    if not persona_id:
        flash("ID inválido para eliminación.", "error")
        return redirect(url_for('personas_index'))

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM personas WHERE id=%s", (persona_id,))
        conn.commit()
        flash("Persona eliminada correctamente.", "success")
    finally:
        conn.close()

    return redirect(url_for('personas_index'))

