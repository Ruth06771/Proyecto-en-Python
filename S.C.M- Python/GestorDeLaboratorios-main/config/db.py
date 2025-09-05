from flask import Flask, request, redirect, session
import pymysql

app = Flask(__name__)
app.secret_key = "TU_SECRETO_AQUI"  # Necesario para manejar sesiones

# Configuración de conexión a MySQL
db = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="tu_basededatos",
    cursorclass=pymysql.cursors.DictCursor
)

@app.route("/login", methods=["POST"])
def login():
    correo = request.form.get("correo", "").strip()
    password = request.form.get("password", "").strip()

    # Paso 2: Validar que no estén vacíos
    if not correo or not password:
        return redirect("/login?error=Debes completar todos los campos.")

    with db.cursor() as cursor:
        # Paso 3: Consultar en la base de datos
        sql = "SELECT id, nombre, password, rol, estado FROM usuarios WHERE correo = %s"
        cursor.execute(sql, (correo,))
        usuario = cursor.fetchone()

    if usuario:
        # Paso 4: Verificar estado
        if usuario["estado"] != "activo":
            return redirect("/login?error=El usuario está inactivo.")

        # Paso 5: Verificar contraseña
        if usuario["password"] == password:  # ← solo pruebas, luego usar hashing
            # Paso 6: Guardar sesión y redirigir
            session["usuario"] = usuario["nombre"]
            session["rol"] = usuario["rol"]
            session["id"] = usuario["id"]

            return redirect(f"/dashboard/{usuario['rol']}")
        else:
            return redirect("/login?error=Contraseña incorrecta.")
    else:
        return redirect("/login?error=Correo no registrado.")

if __name__ == "__main__":
    app.run(debug=True)
