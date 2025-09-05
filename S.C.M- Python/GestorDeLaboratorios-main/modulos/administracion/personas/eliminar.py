from flask import Flask, request, redirect, session, url_for, flash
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

# Ruta para eliminar persona
@app.route("/personas/eliminar", methods=["POST"])
def eliminar_persona():
    # Verificar sesión de admin
    if "usuario" not in session or session.get("rol") != "admin":
        return redirect(url_for("login", error="Acceso no autorizado"))

    # Obtener ID
    try:
        id = int(request.form.get("id", 0))
    except ValueError:
        id = 0

    if id <= 0:
        flash("ID inválido para eliminación.", "error")
        return redirect(url_for("index"))

    # Conectar a la base de datos
    try:
        conn = pymysql.connect(**db_config)
        cursor = conn.cursor()
        
        # Preparar y ejecutar la consulta
        sql = "DELETE FROM personas WHERE id = %s"
        cursor.execute(sql, (id,))
        conn.commit()

        flash("Registro eliminado correctamente.", "success")
    except pymysql.MySQLError as e:
        flash(f"Error al eliminar el registro: {e}", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("index"))


