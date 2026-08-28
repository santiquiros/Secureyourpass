import base64
import sqlite3
import os
import platform
import uuid
import hashlib
import gzip
import tempfile
from datetime import datetime
from utils.pantalla import fecha_hoy, borrar_pantalla, imprimir_banner, imprimir_caja, pedir_password_con_mascara
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


DB_NAME = os.environ.get("SECUREPASS_DB", "securepass.db")
ITERACIONES_KDF = 390000
PREFIJO_CIFRADO = "enc$"
BACKUP_MAGIC = b"SECUREPASS_BACKUP_V1\0"
BACKUP_SALT_BYTES = 16

_sesion_id = str(uuid.uuid4())[:8]
_fernet = None

class ConexionSecurePass(sqlite3.Connection):
    """Confirma o revierte la operación y libera siempre el archivo SQLite."""
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()

def obtener_conexion():
    """
    Obtiene una conexión a la base de datos.
    """
    return sqlite3.connect(DB_NAME, factory=ConexionSecurePass)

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
        cursor.execute("PRAGMA table_info(credenciales)")
        columnas_cred = [col[1] for col in cursor.fetchall()]
        if "carpeta" not in columnas_cred:
            cursor.execute("ALTER TABLE credenciales ADD COLUMN carpeta TEXT DEFAULT 'General'")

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
        cursor.execute("PRAGMA table_info(historial_generadas)")
        columnas_gen = [col[1] for col in cursor.fetchall()]
        if "usada" not in columnas_gen:
            cursor.execute("ALTER TABLE historial_generadas ADD COLUMN usada INTEGER DEFAULT 0")
        if "fecha_uso" not in columnas_gen:
            cursor.execute("ALTER TABLE historial_generadas ADD COLUMN fecha_uso DATETIME")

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

        # 8. Seguridad de la bóveda
        cursor.execute('''CREATE TABLE IF NOT EXISTS seguridad (
                            id            INTEGER PRIMARY KEY,
                            salt          BLOB NOT NULL,
                            password_hash TEXT NOT NULL,
                            creado        DATETIME DEFAULT CURRENT_TIMESTAMP)''')

        # Valores por defecto — configuración
        cursor.execute("SELECT COUNT(*) FROM configuracion")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''INSERT INTO configuracion
                              (id, longitud, mayusculas, minusculas, numeros, simbolos, simbolo_fijo, ruta_backup)
                              VALUES (1, 16, 1, 1, 1, 1, NULL, NULL)''')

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


# Seguridad de la bóveda

def _derivar_hash(contrasena_maestra: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        contrasena_maestra.encode("utf-8"),
        salt,
        ITERACIONES_KDF
    ).hex()

def _derivar_clave(contrasena_maestra: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERACIONES_KDF,
    )
    return base64.urlsafe_b64encode(kdf.derive(contrasena_maestra.encode("utf-8")))

def _boveda_configurada() -> bool:
    with obtener_conexion() as conn:
        return conn.execute("SELECT COUNT(*) FROM seguridad WHERE id = 1").fetchone()[0] > 0

def configurar_o_desbloquear_boveda() -> bool:
    """
    Pide la contraseña maestra. Si es el primer uso, crea la bóveda.
    """
    global _fernet

    if not _boveda_configurada():
        borrar_pantalla()
        imprimir_banner()
        imprimir_caja("Bóveda bloqueada", [
            "Primera ejecución segura.",
            "Crea una contraseña maestra para proteger tus credenciales.",
            "Mínimo recomendado: 8 caracteres."
        ])
        while True:
            master_1 = pedir_password_con_mascara("\nContraseña maestra nueva: ")
            master_2 = pedir_password_con_mascara("Repite la contraseña maestra: ")
            if len(master_1) < 8:
                print("La contraseña maestra debe tener al menos 8 caracteres.")
                continue
            if master_1 != master_2:
                print("Las contraseñas no coinciden.")
                continue

            salt = os.urandom(16)
            with obtener_conexion() as conn:
                conn.execute(
                    "INSERT INTO seguridad (id, salt, password_hash) VALUES (1, ?, ?)",
                    (salt, _derivar_hash(master_1, salt))
                )
            _fernet = Fernet(_derivar_clave(master_1, salt))
            cifrar_secretos_existentes()
            print("\n[+] Bóveda creada y desbloqueada.")
            return True

    with obtener_conexion() as conn:
        fila = conn.execute("SELECT salt, password_hash FROM seguridad WHERE id = 1").fetchone()

    for intento in range(3):
        borrar_pantalla()
        imprimir_banner()
        imprimir_caja("Bóveda bloqueada", [
            "SecureYourPass está protegido.",
            f"Intentos restantes: {3 - intento}",
            "Introduce tu contraseña maestra para continuar."
        ])
        master = pedir_password_con_mascara("\nContraseña maestra: ")
        if _derivar_hash(master, fila[0]) == fila[1]:
            _fernet = Fernet(_derivar_clave(master, fila[0]))
            cifrar_secretos_existentes()
            print("\n[+] Bóveda desbloqueada.")
            return True
        print("Contraseña incorrecta.")

    return False

def _exigir_boveda():
    if _fernet is None:
        raise RuntimeError("La bóveda no está desbloqueada.")

def cifrar_valor(valor: str) -> str:
    _exigir_boveda()
    if valor is None:
        return None
    texto = str(valor)
    if texto.startswith(PREFIJO_CIFRADO):
        return texto
    return PREFIJO_CIFRADO + _fernet.encrypt(texto.encode("utf-8")).decode("utf-8")

def descifrar_valor(valor: str) -> str:
    _exigir_boveda()
    if valor is None:
        return ""
    texto = str(valor)
    if not texto.startswith(PREFIJO_CIFRADO):
        return texto
    try:
        token = texto[len(PREFIJO_CIFRADO):].encode("utf-8")
        return _fernet.decrypt(token).decode("utf-8")
    except InvalidToken:
        return "[No se pudo descifrar]"

def resumen_secreto(valor: str) -> str:
    huella = hashlib.sha256(valor.encode("utf-8")).hexdigest()[:10]
    return f"No almacenada (len={len(valor)}, sha256={huella})"

def cifrar_secretos_existentes():
    """
    Migra datos antiguos en claro y elimina historiales sensibles.
    """
    _exigir_boveda()
    with obtener_conexion() as conn:
        credenciales = conn.execute("SELECT id, password FROM credenciales").fetchall()
        for id_db, password in credenciales:
            if password and not str(password).startswith(PREFIJO_CIFRADO):
                conn.execute(
                    "UPDATE credenciales SET password=? WHERE id=?",
                    (cifrar_valor(password), id_db)
                )

        generadas = conn.execute("SELECT id, contrasena FROM historial_generadas").fetchall()
        for id_db, password in generadas:
            if not password:
                continue
            password = str(password)
            if password.startswith(PREFIJO_CIFRADO):
                continue
            if password.startswith("No almacenada") or password == "Historial limpiado por seguridad":
                continue
            conn.execute(
                "UPDATE historial_generadas SET contrasena=? WHERE id=?",
                (cifrar_valor(password), id_db)
            )

        ataques = conn.execute("SELECT id, password_analizada FROM historial_ataques").fetchall()
        for id_db, password in ataques:
            if password and not str(password).startswith("No almacenada"):
                conn.execute(
                    "UPDATE historial_ataques SET password_analizada=? WHERE id=?",
                    (resumen_secreto(str(password)), id_db)
                )


# Credenciales 

def guardar_credencial(sitio, usuario, password, carpeta="General"):
    """
    Guarda una nueva credencial en la base de datos.
    """
    carpeta = carpeta.strip() if carpeta and carpeta.strip() else "General"
    with obtener_conexion() as conn:
        conn.execute(
            '''INSERT INTO credenciales
               (sitio, usuario, password, fecha_registro, carpeta)
               VALUES (?, ?, ?, ?, ?)''',
            (sitio, usuario, cifrar_valor(password), datetime.now(), carpeta)
        )

def listar_credenciales(carpeta=None):
    """
    Obtiene todas las credenciales almacenadas en la base de datos.
    """
    with obtener_conexion() as conn:
        if carpeta:
            filas = conn.execute(
                '''SELECT id, sitio, usuario, password, fecha_registro, carpeta
                   FROM credenciales WHERE carpeta = ? ORDER BY carpeta, sitio, usuario''',
                (carpeta,)
            ).fetchall()
        else:
            filas = conn.execute(
                '''SELECT id, sitio, usuario, password, fecha_registro, carpeta
                   FROM credenciales ORDER BY carpeta, sitio, usuario'''
            ).fetchall()
    return [
        (id_db, sitio, usuario, descifrar_valor(password), fecha, carpeta or "General")
        for id_db, sitio, usuario, password, fecha, carpeta in filas
    ]

def listar_carpetas():
    with obtener_conexion() as conn:
        filas = conn.execute(
            "SELECT DISTINCT carpeta FROM credenciales ORDER BY carpeta"
        ).fetchall()
    carpetas = [fila[0] or "General" for fila in filas]
    return carpetas or ["General"]

def actualizar_credencial(id_db, sitio, usuario, password, carpeta="General"):
    carpeta = carpeta.strip() if carpeta and carpeta.strip() else "General"
    with obtener_conexion() as conn:
        conn.execute(
            "UPDATE credenciales SET sitio=?, usuario=?, password=?, carpeta=? WHERE id=?",
            (sitio, usuario, cifrar_valor(password), carpeta, id_db)
        )

def eliminar_credencial(id_db):
    with obtener_conexion() as conn:
        conn.execute("DELETE FROM credenciales WHERE id=?", (id_db,))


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
    Guarda cifrada una contraseña generada hasta que el usuario decida usarla.
    """
    with obtener_conexion() as conn:
        conn.execute(
            "INSERT INTO historial_generadas (contrasena, usada) VALUES (?, 0)",
            (cifrar_valor(password),)
        )

def obtener_ultimas_5_generadas(limite: int = 5, solo_disponibles: bool = False):
    """
    Devuelve las últimas 5 contraseñas generadas almacenadas en el historial.
    """
    with obtener_conexion() as conn:
        sql = '''SELECT id, contrasena, fecha, usada, fecha_uso
                 FROM historial_generadas'''
        params = []
        if solo_disponibles:
            sql += " WHERE usada = 0"
        sql += " ORDER BY id DESC LIMIT ?"
        params.append(limite)
        filas = conn.execute(sql, params).fetchall()

    registros = []
    for id_db, password, fecha, usada, fecha_uso in filas:
        password = password or ""
        recuperable = str(password).startswith(PREFIJO_CIFRADO)
        valor = descifrar_valor(password) if recuperable else password
        registros.append({
            "id": id_db,
            "contrasena": valor,
            "fecha": fecha,
            "usada": bool(usada),
            "fecha_uso": fecha_uso,
            "recuperable": recuperable
        })
    return registros

def marcar_pass_generada_usada(id_db: int):
    with obtener_conexion() as conn:
        conn.execute(
            "UPDATE historial_generadas SET usada = 1, fecha_uso = ? WHERE id = ?",
            (datetime.now(), id_db)
        )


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
                resumen_secreto(resultado["contraseña"]),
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
    Crea un backup consistente, comprimido y cifrado con la clave de la bóveda.
    """
    _exigir_boveda()
    os.makedirs(directorio, exist_ok=True)

    fecha  = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nombre = f"backup_securepass_{fecha}.spbak"
    ruta   = os.path.join(directorio, nombre)

    with obtener_conexion() as origen, sqlite3.connect(
        ":memory:", factory=ConexionSecurePass
    ) as snapshot:
        origen.backup(snapshot)
        datos_db = snapshot.serialize()

    with obtener_conexion() as conn:
        fila_seguridad = conn.execute(
            "SELECT salt FROM seguridad WHERE id = 1"
        ).fetchone()
    if not fila_seguridad:
        raise RuntimeError("La bóveda no tiene configurada una contraseña maestra.")

    contenido_cifrado = _fernet.encrypt(gzip.compress(datos_db))
    with open(ruta, "wb") as f_out:
        f_out.write(BACKUP_MAGIC + fila_seguridad[0] + contenido_cifrado)

    sha256 = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(8192), b""):
            sha256.update(bloque)
    hash_val = sha256.hexdigest()
    tamano_kb = round(os.path.getsize(ruta) / 1024, 2)
    
    with obtener_conexion() as conn:
        conn.execute("INSERT INTO historial_backups (ruta, hash, tamano_kb) VALUES (?, ?, ?)",
                     (ruta, hash_val, tamano_kb))

    return {
        "archivo":   ruta,
        "hash":      hash_val,
        "tamaño_kb": tamano_kb
    }

def es_backup_cifrado(ruta: str) -> bool:
    """Indica si un archivo usa el formato cifrado de SecureYourPass."""
    try:
        with open(ruta, "rb") as archivo:
            return archivo.read(len(BACKUP_MAGIC)) == BACKUP_MAGIC
    except OSError:
        return False

def _validar_base_restaurada(datos_db: bytes):
    """Valida el contenido SQLite antes de tocar la base de datos actual."""
    with sqlite3.connect(":memory:", factory=ConexionSecurePass) as conn:
        conn.deserialize(datos_db)
        if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise sqlite3.DatabaseError("El backup no supera la comprobación de integridad.")
        tabla_seguridad = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='seguridad'"
        ).fetchone()
        if not tabla_seguridad:
            return None
        return conn.execute(
            "SELECT salt, password_hash FROM seguridad WHERE id = 1"
        ).fetchone()

def restaurar_backup(ruta_backup: str, contrasena_maestra: str | None = None) -> bool:
    """
    Descifra, valida y restaura un backup de forma atómica.
    También admite los antiguos .db.gz para no perder copias ya creadas.
    """
    global _fernet

    if not os.path.exists(ruta_backup):
        return False

    ruta_temporal = None
    try:
        with open(ruta_backup, "rb") as archivo:
            contenido = archivo.read()

        fernet_backup = None
        if contenido.startswith(BACKUP_MAGIC):
            inicio_salt = len(BACKUP_MAGIC)
            fin_salt = inicio_salt + BACKUP_SALT_BYTES
            if len(contenido) <= fin_salt:
                return False
            salt = contenido[inicio_salt:fin_salt]
            token = contenido[fin_salt:]
            fernet_backup = (
                Fernet(_derivar_clave(contrasena_maestra, salt))
                if contrasena_maestra is not None else _fernet
            )
            if fernet_backup is None:
                return False
            datos_db = gzip.decompress(fernet_backup.decrypt(token))
        else:
            datos_db = gzip.decompress(contenido)

        seguridad_backup = _validar_base_restaurada(datos_db)
        if seguridad_backup and contrasena_maestra is not None:
            salt_db, hash_db = seguridad_backup
            if _derivar_hash(contrasena_maestra, salt_db) != hash_db:
                return False

        directorio_db = os.path.dirname(os.path.abspath(DB_NAME))
        descriptor, ruta_temporal = tempfile.mkstemp(
            prefix="securepass_restore_", suffix=".db", dir=directorio_db
        )
        with os.fdopen(descriptor, "wb") as archivo_temporal:
            archivo_temporal.write(datos_db)
            archivo_temporal.flush()
            os.fsync(archivo_temporal.fileno())

        os.replace(ruta_temporal, os.path.abspath(DB_NAME))
        ruta_temporal = None
        if fernet_backup is not None:
            _fernet = fernet_backup
        return True
    except (InvalidToken, OSError, EOFError, sqlite3.DatabaseError):
        return False
    finally:
        if ruta_temporal and os.path.exists(ruta_temporal):
            os.remove(ruta_temporal)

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
            backup = dict(reg)
            backup["cifrado"] = es_backup_cifrado(reg["ruta"])
            backups_validos.append(backup)
    return backups_validos
