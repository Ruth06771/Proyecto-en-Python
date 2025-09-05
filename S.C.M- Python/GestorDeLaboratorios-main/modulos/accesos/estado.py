from flask import Blueprint, request, redirect, session, url_for, flash
import pymysql

# Crear blueprint para accesos
accesos_bp = Blueprint("accesos", __name__, url_prefix="/accesos")

# Conexión a MySQL (ajusta con tus credenciales)
def get_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="tu_basedatos",
        cursorclass=pymysql.cursors.DictCursor
    )

@accesos_bp.route("/estado", methods=["POST"])
def cambiar_estado():
    # 1. Verificar sesión y rol
    if "usuario" not in session or session.get("rol") != "admin":
        flash("Acceso no autorizado", "danger")
        return redirect(url_for("auth.login"))

# 2. Validar parámetros
    try:
        tarjeta_id = int(request.form.get("id", 0))
    except ValueError:
        tarjeta_id = 0

    nuevo_estado = request.form.get("estado", "")
    if tarjeta_id <= 0 or nuevo_estado not in ["habilitada", "inhabilitada"]:
        flash("Parámetros inválidos.", "danger")
        return redirect(url_for("accesos.index"))

    conexion = get_db()
    try:
        with conexion.cursor() as cursor:
            # 3. Obtener datos de la tarjeta
            cursor.execute("SELECT uid, nombre_completo FROM tarjetas WHERE id = %s", (tarjeta_id,))
            tarjeta = cursor.fetchone()

            if not tarjeta:
                flash("Tarjeta no encontrada.", "danger")
                return redirect(url_for("accesos.index"))

            uid = tarjeta["uid"]
            nombre_completo = tarjeta["nombre_completo"]

            # 4. Actualizar estado
            cursor.execute("UPDATE tarjetas SET estado = %s WHERE id = %s", (nuevo_estado, tarjeta_id))

            # 5. Registrar historial
            accion = "alta" if nuevo_estado == "habilitada" else "baja"
            usuario = session["usuario"]

            cursor.execute("""
                INSERT INTO historial_tarjetas 
                (tarjeta_id, uid, nombre_completo, accion, ejecutado_por)
                VALUES (%s, %s, %s, %s, %s)
            """, (tarjeta_id, uid, nombre_completo, accion, usuario))

        conexion.commit()

            # 6. Mensaje de éxito
        flash("Tarjeta actualizada correctamente y acción registrada.", "success")
    except Exception as e:
        conexion.rollback()
        flash(f"Error al actualizar tarjeta: {str(e)}", "danger")
    finally:
        conexion.close()

    return redirect(url_for("accesos.index"))