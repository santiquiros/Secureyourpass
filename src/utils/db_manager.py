import sqlite3
import shutil
import os
import platform
import uuid
import hashlib
import gzip
from datetime import datetime
from utils.pantalla import fecha_hoy


DB_NAME = "securepass.db"

_sesion_id = str(uuid.uuid4())[:8]

def obtener_conexion():
    """
    Obtiene una conexión a la base de datos.
    """
    return sqlite3.connect(DB_NAME)

def inicializar_db():
    """
    Crea todas las tablas si no existen.
    """
    with obtener_conexion() as conn:
        cursor = conn.cursor()

        # 1. Credenciales (Opción 6)
        cursor.execute('''CREATE TABLE IF NOT EXISTS credenciales (
                            id              INTEGER PRIMARY KEY AUTOINCREMENT,
                            sitio           TEXT NOT NULL,
                            usuario         TEXT NOT NULL,
                            password        TEXT NOT NULL,
                            fecha_registro  DATETIME)''')

        # 2. Historial de ataques (Opción 4)
        cursor.execute('''CREATE TABLE IF NOT EXISTS historial_ataques (
                            id                 INTEGER PRIMARY KEY AUTOINCREMENT,
                            password_analizada TEXT,
                            resultado          TEXT,
                            intentos           INTEGER,
                            tiempo_total       REAL,
                            fecha              DATETIME)''')

        # Parche para añadir columna de tiempo_total si no existe (Opción 4)        
        cursor.execute("PRAGMA table_info(historial_ataques)")
        columnas = [col[1] for col in cursor.fetchall()]
        if "tiempo_total" not in columnas:
            cursor.execute("ALTER TABLE historial_ataques ADD COLUMN tiempo_total REAL DEFAULT 0.0")

        # 3. Configuración de generación (Apartado 3)
        cursor.execute('''CREATE TABLE IF NOT EXISTS configuracion (
                            id           INTEGER PRIMARY KEY,
                            longitud     INTEGER,
                            mayusculas   BOOLEAN,
                            minusculas   BOOLEAN,
                            numeros      BOOLEAN,
                            simbolos     BOOLEAN,
                            simbolo_fijo TEXT,
                            ruta_backup  TEXT)''')

        # Parche para añadir columna ruta_backup a la tabla existente
        cursor.execute("PRAGMA table_info(configuracion)")
        columnas_conf = [col[1] for col in cursor.fetchall()]
        if "ruta_backup" not in columnas_conf:
            cursor.execute("ALTER TABLE configuracion ADD COLUMN ruta_backup TEXT DEFAULT NULL")

        # 4. Historial de contraseñas generadas (últimas 5)
        cursor.execute('''CREATE TABLE IF NOT EXISTS historial_generadas (
                            id        INTEGER PRIMARY KEY AUTOINCREMENT,
                            contrasena TEXT,
                            fecha     DATETIME DEFAULT CURRENT_TIMESTAMP)''')

        # 5. Logs de acceso por sesión
        cursor.execute('''CREATE TABLE IF NOT EXISTS logs_acceso (
                            id         INTEGER PRIMARY KEY AUTOINCREMENT,
                            sesion_id  TEXT NOT NULL,
                            evento     TEXT NOT NULL,
                            plataforma TEXT,
                            fecha      DATETIME DEFAULT CURRENT_TIMESTAMP)''')

        # 6. Estadísticas globales acumuladas
        cursor.execute('''CREATE TABLE IF NOT EXISTS estadisticas_globales (
                            id               INTEGER PRIMARY KEY,
                            total_ataques    INTEGER DEFAULT 0,
                            ataques_exitosos INTEGER DEFAULT 0,
                            tiempo_acumulado REAL    DEFAULT 0.0,
                            total_intentos   INTEGER DEFAULT 0)''')

        # Valores por defecto — configuración
        cursor.execute("SELECT COUNT(*) FROM configuracion")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO configuracion VALUES (1, 16, 1, 1, 1, 1, NULL)")

        # Valores por defecto — estadísticas
        cursor.execute("SELECT COUNT(*) FROM estadisticas_globales")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO estadisticas_globales VALUES (1, 0, 0, 0.0, 0)")

        # 7. Historial de backups
        cursor.execute('''CREATE TABLE IF NOT EXISTS historial_backups (
                            id          INTEGER PRIMARY KEY AUTOINCREMENT,
                            ruta        TEXT NOT NULL,
                            hash        TEXT,
                            tamano_kb   REAL,
                            fecha       DATETIME DEFAULT CURRENT_TIMESTAMP)''')

        conn.commit()


# Credenciales 

def guardar_credencial(sitio, usuario, password):
    """
    Guarda una nueva credencial en la base de datos.
    """
    with obtener_conexion() as conn:
        conn.execute("INSERT INTO credenciales VALUES (NULL, ?, ?, ?, ?)",
                     (sitio, usuario, password, datetime.now()))

def listar_credenciales():
    """
    Obtiene todas las credenciales almacenadas en la base de datos.
    """
    with obtener_conexion() as conn:
        return conn.execute("SELECT * FROM credenciales").fetchall()


# Configuración 

def obtener_config_db():
    """
    Obtiene la configuración actual de generación de contraseñas de la base de datos.
    """
    with obtener_conexion() as conn:
        conn.row_factory = sqlite3.Row
        return dict(conn.execute("SELECT * FROM configuracion WHERE id = 1").fetchone())

def actualizar_config_db(c):
    """
    Actualiza la configuración de generación de contraseñas en la base de datos.
    """
    with obtener_conexion() as conn:
        conn.execute('''UPDATE configuracion SET
                        longitud = ?, mayusculas = ?, minusculas = ?,
                        numeros = ?, simbolos = ?, simbolo_fijo = ?, ruta_backup = ?
                        WHERE id = 1''',
                     (c["longitud"], c["mayusculas"], c["minusculas"],
                      c["numeros"], c["simbolos"], c["simbolo_fijo"], c.get("ruta_backup")))

def obtener_ruta_backup_default() -> str:
    with obtener_conexion() as conn:
        fila = conn.execute("SELECT ruta_backup FROM configuracion WHERE id = 1").fetchone()
        return fila[0] if fila and fila[0] else None

def actualizar_ruta_backup_default(ruta: str):
    with obtener_conexion() as conn:
        conn.execute("UPDATE configuracion SET ruta_backup = ? WHERE id = 1", (ruta,))


# Contraseñas generadas 

def guardar_pass_generada(password):
    """
    Guarda silenciosamente una contraseña recién generada en el historial.
    """
    with obtener_conexion() as conn:
        conn.execute("INSERT INTO historial_generadas (contrasena) VALUES (?)", (password,))

def obtener_ultimas_5_generadas():
    """
    Devuelve las últimas 5 contraseñas generadas almacenadas en el historial.
    """
    with obtener_conexion() as conn:
        return conn.execute(
            "SELECT contrasena, fecha FROM historial_generadas ORDER BY id DESC LIMIT 5"
        ).fetchall()


# Historial de ataques

def guardar_historial_ataque(resultado: dict):
    """
    Guarda silenciosamente el resultado de simular un ataque por fuerza bruta.
    """
    encontrada = 1 if resultado["encontrada"] else 0
    with obtener_conexion() as conn:
        conn.execute(
            '''INSERT INTO historial_ataques
               (password_analizada, resultado, intentos, tiempo_total, fecha)
               VALUES (?, ?, ?, ?, ?)''',
            (
                resultado["contraseña"],
                "encontrada" if resultado["encontrada"] else "no encontrada",
                resultado["intentos"],
                round(resultado["tiempo_total"], 4),
                datetime.now()
            )
        )
        conn.execute(
            '''UPDATE estadisticas_globales SET
               total_ataques    = total_ataques    + 1,
               ataques_exitosos = ataques_exitosos + ?,
               tiempo_acumulado = tiempo_acumulado + ?,
               total_intentos   = total_intentos   + ?
               WHERE id = 1''',
            (encontrada, resultado["tiempo_total"], resultado["intentos"])
        )

def obtener_historial_ataques(limite: int = 15):
    """
    Obtiene el historial reciente de los simulacros de ataques a contraseñas.
    """
    with obtener_conexion() as conn:
        return conn.execute(
            '''SELECT password_analizada, resultado, intentos, tiempo_total, fecha
               FROM historial_ataques ORDER BY id DESC LIMIT ?''',
            (limite,)
        ).fetchall()

def obtener_estadisticas():
    """
    Obtiene las estadísticas globales y totales acumuladas a partir de los ataques.
    """
    with obtener_conexion() as conn:
        conn.row_factory = sqlite3.Row
        fila = conn.execute("SELECT * FROM estadisticas_globales WHERE id=1").fetchone()
        return dict(fila) if fila else {}


# Logs de sesión 

def registrar_log(evento: str):
    """
    Registra en sesión distintos eventos del sistema ('inicio', 'cierre', 'error').
    """
    info = f"{platform.system()} {platform.release()} | Python {platform.python_version()}"
    with obtener_conexion() as conn:
        conn.execute(
            "INSERT INTO logs_acceso (sesion_id, evento, plataforma) VALUES (?, ?, ?)",
            (_sesion_id, evento, info)
        )

def obtener_logs(limite: int = 20):
    """
    Obtiene el historial de eventos registrados (logs) correspondientes de inicio de sesión.
    """
    with obtener_conexion() as conn:
        return conn.execute(
            "SELECT sesion_id, evento, plataforma, fecha FROM logs_acceso ORDER BY id DESC LIMIT ?",
            (limite,)
        ).fetchall()


# Backups
def realizar_backup(directorio: str = "backups") -> dict:
    """
    Crea un backup comprimido de la base de datos con hash SHA-256 para verificar la integridad.
    """
    if not os.path.exists(directorio):
        os.makedirs(directorio)

    fecha  = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nombre = f"backup_securepass_{fecha}.db.gz"
    ruta   = os.path.join(directorio, nombre)

    with open(DB_NAME, "rb") as f_in, gzip.open(ruta, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)

    sha256 = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(8192), b""):
            sha256.update(bloque)
    hash_val = sha256.hexdigest()[:16]
    tamano_kb = round(os.path.getsize(ruta) / 1024, 2)
    
    with obtener_conexion() as conn:
        conn.execute("INSERT INTO historial_backups (ruta, hash, tamano_kb) VALUES (?, ?, ?)",
                     (ruta, hash_val, tamano_kb))

    return {
        "archivo":   ruta,
        "hash":      hash_val,
        "tamaño_kb": tamano_kb
    }

def restaurar_backup(ruta_gz: str) -> bool:
    """
    Descomprime y restaura un backup desde la ruta especificada hacia el archivo principal.
    """
    if not os.path.exists(ruta_gz):
        return False
        
    with gzip.open(ruta_gz, "rb") as f_in, open(DB_NAME, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    return True

def listar_backups() -> list:
    """
    Devuelve los backups desde la base de datos ordenados desde el más reciente al más antiguo.
    Comprueba si los ficheros listados existen realmente antes de devolverlos.
    """
    with obtener_conexion() as conn:
        conn.row_factory = sqlite3.Row
        registros = conn.execute("SELECT ruta, hash, tamano_kb, fecha FROM historial_backups ORDER BY id DESC").fetchall()
    
    backups_validos = []
    for reg in registros:
        if os.path.exists(reg["ruta"]):
            backups_validos.append(dict(reg))
    return backups_validos