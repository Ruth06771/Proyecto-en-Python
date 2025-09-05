from flask import Flask, request, redirect, session, flash, url_for
import pymysql

app = Flask(__name__)
app.secret_key = 'TU_SECRETO_AQUI'  # Cambiar por algo seguro

# Configuración de la base de datos
db_config = {
    'host': 'localhost',
    'user': 'tu_usuario',
    'password': 'tu_contraseña',
    'database': 'nombre_base_de_datos'
}

def get_db_connection():
    return pymysql.connect(**db_config)

@app.route('/registrar_tarjeta', methods=['POST'])
def registrar_tarjeta():
 # Verificar autenticación y rol
    if 'usuario' not in session or session.get('rol') != 'admin':
        flash("Acceso no autorizado", "danger")
        return redirect(url_for('login'))  # Ajusta según tu ruta de login

    # Obtener y limpiar datos del formulario
    uid = request.form.get('uid', '').strip()
    nombre_completo = request.form.get('nombre_completo', '').strip()
    correo = request.form.get('correo', '').strip()

    # Validación básica
    if not uid or not nombre_completo or not correo:
        flash("Todos los campos son obligatorios.", "danger")
        return redirect(url_for('nueva_tarjeta'))  # Ajusta según tu ruta

    # Conectar a la base de datos
    conn = get_db_connection()
    cursor = conn.cursor()

    # Validar que el UID no exista
    cursor.execute("SELECT id FROM tarjetas WHERE uid=%s", (uid,))
    if cursor.fetchone():
        flash("El UID ya está registrado.", "danger")
        cursor.close()
        conn.close()
        return redirect(url_for('nueva_tarjeta'))

    # Insertar nueva tarjeta
    try:
        cursor.execute(
            "INSERT INTO tarjetas (uid, nombre_completo, correo) VALUES (%s, %s, %s)",
            (uid, nombre_completo, correo)
        )
        conn.commit()
        flash("Tarjeta registrada correctamente.", "success")
        cursor.close()
        conn.close()
        return redirect(url_for('index'))
    except Exception as e:
        conn.rollback()
        flash(f"Error al guardar la tarjeta: {str(e)}", "danger")
        cursor.close()
        conn.close()
        return redirect(url_for('nueva_tarjeta'))

if __name__ == "__main__":
    app.run(debug=True)
