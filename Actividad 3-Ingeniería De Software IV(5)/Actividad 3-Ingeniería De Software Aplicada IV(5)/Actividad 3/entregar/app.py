from flask import Flask, render_template, request, redirect, url_for, flash
import re
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'clave-practica2-2025'

DATABASE = 'usuarios.db'
db_path = os.path.join(os.path.dirname(__file__), DATABASE)


def get_db():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                correo TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()


init_db()

EMAIL_REGEX = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"


def validar_usuario(nombre, apellido, correo, password, confirmar, excluir_id=None):
    errores = []

    if not nombre or len(nombre) < 2:
        errores.append('El nombre es obligatorio (mínimo 2 caracteres).')

    if not apellido or len(apellido) < 2:
        errores.append('El apellido es obligatorio (mínimo 2 caracteres).')

    if not correo:
        errores.append('El correo es obligatorio.')
    elif not re.match(EMAIL_REGEX, correo):
        errores.append('Formato de correo inválido.')
    else:
        with get_db() as conn:
            query = 'SELECT id FROM usuarios WHERE correo = ?'
            params = (correo,)

            if excluir_id:
                query += ' AND id != ?'
                params += (excluir_id,)

            if conn.execute(query, params).fetchone():
                errores.append('El correo ya está registrado.')

    if not password or len(password) < 6:
        errores.append('La contraseña debe tener mínimo 6 caracteres.')

    if password != confirmar:
        errores.append('Las contraseñas no coinciden.')

    return errores


# ───────────── INICIO ─────────────
@app.route('/')
def inicio():
    with get_db() as conn:
        total = conn.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0]

    return render_template('index.html', total_usuarios=total)


# ───────────── REGISTRO ─────────────
@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'GET':
        return render_template('registro.html')

    nombre = request.form.get('nombre', '').strip()
    apellido = request.form.get('apellido', '').strip()
    correo = request.form.get('correo', '').strip()
    password = request.form.get('password', '')
    confirmar = request.form.get('confirmar', '')

    errores = validar_usuario(nombre, apellido, correo, password, confirmar)

    if errores:
        return render_template("registro.html", errores=errores)

    with get_db() as conn:
        conn.execute(
            "INSERT INTO usuarios (nombre, apellido, correo, password) VALUES (?, ?, ?, ?)",
            (nombre, apellido, correo, password)
        )
        conn.commit()

    # MENSAJE VERDE
    flash("Usuario registrado correctamente", "success")

    # REDIRECCIÓN OBLIGATORIA
    return redirect(url_for('lista_usuarios'))


# ───────────── LISTA ─────────────
@app.route('/usuarios')
def lista_usuarios():
    with get_db() as conn:
        usuarios = conn.execute('SELECT * FROM usuarios').fetchall()

    return render_template('usuarios.html', usuarios=usuarios)


# ───────────── VER USUARIO ─────────────
@app.route('/usuarios/<int:usuario_id>')
def ver_usuario(usuario_id):
    with get_db() as conn:
        usuario = conn.execute(
            'SELECT * FROM usuarios WHERE id = ?',
            (usuario_id,)
        ).fetchone()

    if not usuario:
        flash('Usuario no encontrado', 'error')
        return redirect(url_for('lista_usuarios'))

    return render_template('ver_usuario.html', usuario=usuario)


# ───────────── EDITAR ─────────────
@app.route('/usuario/<int:usuario_id>/editar', methods=['GET', 'POST'])
def editar_usuario(usuario_id):
    with get_db() as conn:
        usuario = conn.execute(
            'SELECT * FROM usuarios WHERE id = ?',
            (usuario_id,)
        ).fetchone()

    if not usuario:
        flash('Usuario no encontrado', 'error')
        return redirect(url_for('lista_usuarios'))

    if request.method == 'GET':
        return render_template('editar_usuario.html', usuario=usuario)

    nombre = request.form.get('nombre', '').strip()
    apellido = request.form.get('apellido', '').strip()
    correo = request.form.get('correo', '').strip()
    password = request.form.get('password', '')
    confirmar = request.form.get('confirmar', '')

    # VALIDACIÓN
    if password:
        errores = validar_usuario(nombre, apellido, correo, password, confirmar, usuario_id)
    else:
        errores = []

        if not nombre or len(nombre) < 2:
            errores.append('El nombre es obligatorio (mínimo 2 caracteres).')

        if not apellido or len(apellido) < 2:
            errores.append('El apellido es obligatorio (mínimo 2 caracteres).')

        if not correo:
            errores.append('El correo es obligatorio.')
        elif not re.match(EMAIL_REGEX, correo):
            errores.append('Formato de correo inválido.')

    # SI HAY ERRORES
    if errores:
        return render_template(
            "editar_usuario.html",
            errores=errores,
            usuario={
                "id": usuario_id,
                "nombre": nombre,
                "apellido": apellido,
                "correo": correo
            }
        )

    # ACTUALIZAR USUARIO
    with get_db() as conn:

        if password:
            conn.execute("""
                UPDATE usuarios
                SET nombre=?, apellido=?, correo=?, password=?
                WHERE id=?
            """, (nombre, apellido, correo, password, usuario_id))

        else:
            conn.execute("""
                UPDATE usuarios
                SET nombre=?, apellido=?, correo=?
                WHERE id=?
            """, (nombre, apellido, correo, usuario_id))

        conn.commit()

    flash("Usuario actualizado", "success")
    return redirect(url_for('lista_usuarios'))

# ───────────── ELIMINAR ─────────────
@app.route('/usuario/<int:usuario_id>/eliminar', methods=['POST'])
def eliminar_usuario(usuario_id):

    with get_db() as conn:
        usuario = conn.execute(
            'SELECT * FROM usuarios WHERE id = ?',
            (usuario_id,)
        ).fetchone()

    if not usuario:
        flash('Usuario no encontrado', 'error')
        return redirect(url_for('lista_usuarios'))

    with get_db() as conn:
        conn.execute(
            'DELETE FROM usuarios WHERE id = ?',
            (usuario_id,)
        )
        conn.commit()

    flash("Usuario eliminado correctamente", "warning")  # ⚠️ Mensaje amarillo
    return redirect(url_for('lista_usuarios'))

if __name__ == '__main__':
    app.run(debug=True)