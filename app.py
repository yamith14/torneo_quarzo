from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from werkzeug.security import check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta_aqui_muy_segura'

# --- Conexión a la Base de Datos ---
def get_db_connection():
    conn = sqlite3.connect("torneo.db")
    conn.row_factory = sqlite3.Row
    return conn

# --- Decorador para Proteger Rutas de Admin ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash("Debes iniciar sesión para acceder a esta página.", "error")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Rutas Públicas (para usuarios) ---

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/registrar", methods=["POST"])
def registrar():
    nombre = request.form["nombre"]
    email = request.form["email"]
    telefono = request.form["telefono"]
    categoria = request.form["categoria"]
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO usuarios (nombre, email, telefono, categoria) VALUES (?, ?, ?, ?)",
                (nombre, email, telefono, categoria)
            )
            user_id = cursor.lastrowid
            conn.commit()
        flash("¡Te has registrado con éxito! Ahora puedes proceder al pago.", "success")
        return redirect(url_for("pago", user_id=user_id))
    except sqlite3.IntegrityError:
        flash("El correo electrónico ya está registrado. Por favor, utiliza otro.", "error")
        return redirect(url_for("index"))
    except Exception as e:
        flash(f"Ha ocurrido un error inesperado: {e}", "error")
        return redirect(url_for("index"))

@app.route("/pago/<int:user_id>")
def pago(user_id):
    return render_template("pago.html", user_id=user_id)

@app.route("/confirmar_pago/<int:user_id>")
def confirmar_pago(user_id):
    try:
        with get_db_connection() as conn:
            conn.execute("UPDATE usuarios SET pagado = 1 WHERE id = ?", (user_id,))
            conn.commit()
        flash("¡Pago confirmado con éxito!", "success")
        return redirect(url_for("index"))
    except Exception as e:
        flash(f"Error al confirmar el pago: {e}", "error")
        return redirect(url_for("pago", user_id=user_id))

# --- Rutas de Administrador ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        with get_db_connection() as conn:
            admin = conn.execute('SELECT * FROM admins WHERE username = ?', (username,)).fetchone()

        if admin and check_password_hash(admin['password'], password):
            session['admin_id'] = admin['id']
            session['username'] = admin['username']
            flash('Inicio de sesión exitoso.', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Usuario o contraseña incorrectos.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Has cerrado la sesión.', 'success')
    return redirect(url_for('login'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    with get_db_connection() as conn:
        users = conn.execute('SELECT * FROM usuarios ORDER BY id DESC').fetchall()
    return render_template('admin_dashboard.html', users=users)

@app.route('/admin/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    conn = get_db_connection()
    # Primero, obtenemos los datos del usuario para mostrarlos en el formulario (método GET)
    user = conn.execute('SELECT * FROM usuarios WHERE id = ?', (user_id,)).fetchone()

    if request.method == 'POST':
        # Si el método es POST, procesamos los datos del formulario
        nombre = request.form['nombre']
        email = request.form['email']
        telefono = request.form['telefono']
        categoria = request.form['categoria']
        pagado = 1 if 'pagado' in request.form else 0
        
        try:
            conn.execute(
                'UPDATE usuarios SET nombre = ?, email = ?, telefono = ?, categoria = ?, pagado = ? WHERE id = ?',
                (nombre, email, telefono, categoria, pagado, user_id)
            )
            conn.commit()
            flash('Usuario actualizado correctamente.', 'success')
            return redirect(url_for('admin_dashboard'))
        except sqlite3.IntegrityError:
            flash('El correo electrónico ya está en uso por otro participante.', 'error')
        except Exception as e:
            flash(f'Error al actualizar: {e}', 'error')
        finally:
            conn.close()
        # Si hay un error, no redirigimos para que el usuario pueda corregir los datos
    
    conn.close()
    return render_template('edit_user.html', user=user)

@app.route('/admin/delete/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    try:
        with get_db_connection() as conn:
            conn.execute('DELETE FROM usuarios WHERE id = ?', (user_id,))
            conn.commit()
        flash('Usuario eliminado correctamente.', 'success')
    except Exception as e:
        flash(f'Error al eliminar el usuario: {e}', 'error')
    
    return redirect(url_for('admin_dashboard'))

# Esta es la línea que te daba el error
if __name__ == "__main__":
    app.run(debug=True, port=5001)