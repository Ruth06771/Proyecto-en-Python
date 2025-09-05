from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql

app = Flask(__name__)
app.secret_key = "TU_SECRETO_AQUI"

# Configuración de la base de datos
db_config = {
    'host': 'localhost',
    'user': 'tu_usuario',
    'password': 'tu_contraseña',
    'database': 'nombre_base_datos'
}

def get_connection():
    return pymysql.connect(**db_config)

@app.route("/personas/nuevo", methods=["GET", "POST"])
def registrar_persona():
    if request.method == "POST":
        datos = {
            "nombre_completo": request.form.get("nombre_completo", "").strip(),
            "fecha_nacimiento": request.form.get("fecha_nacimiento", ""),
            "correo": request.form.get("correo", "").strip(),
            "telefono_personal": request.form.get("telefono_personal", "").strip(),
            "documento_identidad": request.form.get("documento_identidad", "").strip(),
            "sexo": request.form.get("sexo", ""),
            "tipo_sangre": request.form.get("tipo_sangre", ""),
            "persona_emergencia": request.form.get("persona_emergencia", "").strip(),
            "telefono_emergencia": request.form.get("telefono_emergencia", "").strip(),
        }

        # Validar campos obligatorios
        if not all([datos["nombre_completo"], datos["fecha_nacimiento"], datos["correo"],
                    datos["documento_identidad"], datos["sexo"],
                    datos["persona_emergencia"], datos["telefono_emergencia"]]):
            flash("Debes completar todos los campos obligatorios.", "danger")
            return redirect(url_for("registrar_persona"))

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO personas 
                (nombre_completo, fecha_nacimiento, correo, telefono_personal, 
                documento_identidad, sexo, tipo_sangre, persona_emergencia, telefono_emergencia)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                datos["nombre_completo"], datos["fecha_nacimiento"], datos["correo"],
                datos["telefono_personal"], datos["documento_identidad"], datos["sexo"],
                datos["tipo_sangre"], datos["persona_emergencia"], datos["telefono_emergencia"]
            ))
            conn.commit()
            conn.close()
            flash("Persona registrada con éxito.", "success")
            return redirect(url_for("registrar_persona"))
        except Exception as e:
            flash(f"Error al registrar persona: {str(e)}", "danger")
            return redirect(url_for("registrar_persona"))

    return render_template("personas/registrar.html")

if __name__ == "__main__":
    app.run(debug=True)
