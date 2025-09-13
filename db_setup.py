import sqlite3
from werkzeug.security import generate_password_hash

# --- Conexión a la base de datos ---
conn = sqlite3.connect("torneo.db")
cursor = conn.cursor()

# --- Tabla de usuarios (sin cambios) ---
cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    telefono TEXT NOT NULL,
    categoria TEXT NOT NULL,
    pagado INTEGER DEFAULT 0
)
""")

# --- NUEVO: Tabla de administradores ---
print("Creando tabla de administradores si no existe...")
cursor.execute("""
CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
)
""")

# --- NUEVO: Insertar administrador por defecto si no existe ---
print("Verificando si el administrador por defecto existe...")
cursor.execute("SELECT * FROM admins WHERE username = 'admin'")
if cursor.fetchone() is None:
    print("Creando administrador por defecto...")
    # Hashear la contraseña para mayor seguridad
    hashed_password = generate_password_hash('admin123', method='pbkdf2:sha256')
    cursor.execute(
        "INSERT INTO admins (username, password) VALUES (?, ?)",
        ('admin', hashed_password)
    )
    print("Administrador 'admin' con contraseña 'admin123' creado.")
else:
    print("El administrador 'admin' ya existe.")

# --- Guardar cambios y cerrar conexión ---
conn.commit()
conn.close()

print("\nBase de datos lista y actualizada ✅")