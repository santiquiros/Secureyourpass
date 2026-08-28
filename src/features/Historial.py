import os, platform, re
from colorama import Fore
from utils.pantalla import (
    borrar_pantalla, imprimir_banner, mostrar_categoria, pausa,
    pedir_password_con_mascara, mostrar_exito, mostrar_cancelacion
)
from utils.db_manager import (
    obtener_historial_ataques, obtener_estadisticas,
    obtener_logs, realizar_backup, restaurar_backup, listar_backups,
    obtener_ultimas_5_generadas,
    obtener_ruta_backup_default, actualizar_ruta_backup_default,
    listar_credenciales
)
from utils.db_manager import fecha_hoy
from datetime import datetime



ROJO   = Fore.LIGHTRED_EX
VERDE  = Fore.LIGHTGREEN_EX
BLANCO = Fore.WHITE
AMARILLO = Fore.LIGHTYELLOW_EX
CYAN   = Fore.LIGHTCYAN_EX
AZUL   = Fore.BLUE

def mostrar_historial():
    """
    Punto de entrada desde el menú principal.
    """
    while True:
        try:
            borrar_pantalla()
            imprimir_banner()
            mostrar_categoria("Historial y Sistema")

            print("\n " + ROJO + "[1]" + BLANCO + " Historial de ataques simulados")
            print(" " + ROJO + "[2]" + BLANCO + " Estadísticas globales")
            print(" " + ROJO + "[3]" + BLANCO + " Historial de contraseñas generadas")
            print(" " + ROJO + "[4]" + BLANCO + " Logs de acceso / sesiones")
            print(" " + ROJO + "[5]" + BLANCO + " Auditoría local de bóveda")
            print(" " + ROJO + "[0]" + BLANCO + " Volver al menú principal\n")

            opcion = input(" Elige una opción: ").strip()

            match opcion:
                case "1": _ver_historial_ataques()
                case "2": _ver_estadisticas()
                case "3": _ver_historial_generadas()
                case "4": _ver_logs()
                case "5": _auditar_boveda()
                case "0": break
                case _:
                    print(ROJO + " Opción no válida.")
                    pausa()

        except KeyboardInterrupt:
            mostrar_cancelacion("al menú principal")
            pausa()
            return


def _ver_historial_ataques():
    """
    Muestra el historial de análisis realizados contra la base de datos de filtraciones.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Historial de Análisis de Seguridad")

    # Obtenemos los últimos 15 registros
    registros = obtener_historial_ataques(limite=15)

    if not registros:
        print("\n" + ROJO + " No hay análisis registrados en el historial.")
    else:
        # Encabezado de la tabla con mejor espaciado
        print("\n " + AZUL + f"{'CONTRASEÑA':<22} {'ESTADO':<16} {'APARICIONES':>12} {'TIEMPO':>10}   FECHA" + BLANCO)
        print(" " + "─" * 85)

        for contrasena, fue_encontrada, apariciones, tiempo, fecha_db in registros:
            fecha_legible = fecha_hoy()

            if fue_encontrada in [True, 1, "encontrada"]:
                estado = "VULNERABLE"
                color_estado = ROJO
            else:
                estado = "SEGURA"
                color_estado = VERDE
            # Acortar contraseña si es muy larga para no romper la tabla
            pwd_corta = (contrasena[:19] + "...") if len(contrasena) > 21 else contrasena
            # Formatear la línea (f-string)
            print(" " + BLANCO + f"{pwd_corta:<22}" +
                  color_estado + f"{estado:<16}" +
                  BLANCO + f"{apariciones:>12} " +
                  f"{tiempo:>9.3f}s  " +
                  f"{fecha_legible}")

    print("\n" + BLANCO + " " + "─" * 85)
    pausa("Pulsa Enter para volver al menú principal...")


def _ver_estadisticas():
    """
    Muestra las estadísticas globales de los ataques realizados.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Estadísticas Globales")

    s = obtener_estadisticas()

    if not s:
        print(ROJO + "\n Sin datos todavía.")
    else:
        tasa = (s["ataques_exitosos"] / s["total_ataques"] * 100) if s["total_ataques"] else 0
        media_t = (s["tiempo_acumulado"] / s["total_ataques"]) if s["total_ataques"] else 0

        print("\n " + CYAN + "Total de ataques simulados  " + BLANCO + f": {s['total_ataques']}")
        print(" " + CYAN + "Contraseñas encontradas     " + BLANCO + ": " + VERDE + f"{s['ataques_exitosos']}" + BLANCO)
        print(" " + CYAN + "Tasa de éxito               " + BLANCO + f": {tasa:.1f}%")
        print(" " + CYAN + "Tiempo acumulado            " + BLANCO + f": {s['tiempo_acumulado']:.2f}s")
        print(" " + CYAN + "Tiempo medio por ataque     " + BLANCO + f": {media_t:.4f}s")
        print(" " + CYAN + "Total de intentos           " + BLANCO + f": {s['total_intentos']:,}")

    pausa("Pulsa Enter para volver...")


def _ver_historial_generadas():
    """
    Muestra las últimas 5 contraseñas generadas.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Últimas Generaciones")

    registros = obtener_ultimas_5_generadas(limite=10)

    if not registros:
        print(ROJO + "\n No hay generaciones registradas aún.")
    else:
        print()
        for i, registro in enumerate(registros, 1):
            estado = "USADA" if registro["usada"] else "DISPONIBLE"
            color = AMARILLO if registro["usada"] else VERDE
            pwd = registro["contrasena"] if registro["recuperable"] and not registro["usada"] else "No disponible"
            print(" " + ROJO + f"[{i}]" + BLANCO + f" {pwd:<35} " + color + f"{estado:<10}" + AMARILLO + f" {registro['fecha']}")

    pausa("Pulsa Enter para volver...")


def _ver_logs():
    """
    Muestra los logs de acceso al sistema.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Logs de Acceso")

    logs = obtener_logs(limite=20)

    if not logs:
        print(ROJO + "\n Sin logs registrados.")
    else:
        print(f"\n {'SESIÓN':<10} {'EVENTO':<10} {'PLATAFORMA':<35} FECHA")
        print(" " + "─" * 75)
        for sesion, evento, plataforma, fecha in logs:
            color = VERDE if evento == "inicio" else (ROJO if evento == "error" else AMARILLO)
            plat_corta = (plataforma[:32] + "...") if plataforma and len(plataforma) > 35 else (plataforma or "—")
            print(" " + CYAN + f"{sesion:<10}" + color + f"{evento:<10}" + BLANCO + f"{plat_corta:<35} {fecha}")

    pausa("Pulsa Enter para volver...")


def _validar_ruta(ruta):
    """
    Valida que la ruta sea absoluta y use los separadores correctos según el SO.
    Devuelve (es_valida, mensaje_error).
    """
    if not ruta:
        return False, "La ruta no puede estar vacía."

    sistema = platform.system()

    if sistema == "Windows":
        # En Windows la ruta debe ser absoluta y empezar con letra de unidad
        if not os.path.isabs(ruta) or len(ruta) < 3 or ruta[1] != ':':
            return False, "Debes introducir una ruta absoluta (ej. C:\\Backups\\securepass)."
        # Comprobar que no use barras de Linux
        if '/' in ruta:
            return False, "En Windows debes usar barras invertidas (\\), no barras normales (/)."
    else:
        # En Linux/Mac la ruta debe empezar por /
        if not os.path.isabs(ruta) or not ruta.startswith('/'):
            return False, "Debes introducir una ruta absoluta (ej. /var/backups/securepass)."
        # Comprobar que no use barras de Windows
        if '\\' in ruta:
            return False, "En este sistema debes usar barras normales (/), no barras invertidas (\\)."

    return True, ""


def _pedir_ruta_valida():
    """
    Pide al usuario una ruta, la valida e intenta crear el directorio si no existe.
    Devuelve la ruta validada o None si el usuario cancela.
    """
    ejemplo = "C:\\Backups\\securepass" if platform.system() == "Windows" else "/var/backups/securepass"
    print(" " + AMARILLO + "Ejemplo: " + ejemplo)

    while True:
        ruta = input("\n" + BLANCO + " Ruta: ").strip()

        if ruta == "0":
            return None

        valida, error = _validar_ruta(ruta)
        if not valida:
            print(" " + ROJO + error)
            continue

        try:
            if not os.path.exists(ruta):
                os.makedirs(ruta)
            return ruta
        except Exception as e:
            print(" " + ROJO + f"No se pudo acceder o crear la ruta: {e}")


def _crear_backup():
    """
    Crea un backup comprimido y cifrado de la base de datos.
    Permite al usuario elegir la ruta por defecto o una personalizada.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Crear Backup")

    ruta_default = obtener_ruta_backup_default()

    # Si no hay ruta por defecto configurada, pedirla por primera vez
    if not ruta_default:
        print(" " + BLANCO + "  Aún no has configurado dónde guardar las copias")
        print(" " + BLANCO + f"  de seguridad de tu base de datos.\n" )
        print(" " + CYAN + "  ¿Qué es esto?" + BLANCO + " Es la carpeta donde SecureYourPass")
        print("  almacenará los backups cifrados (.spbak) para")
        print(f"  que puedas restaurarlos si algo sale mal.\n")
        print(" " + BLANCO + "  Introduce una ruta absoluta de tu sistema:")
        print(" " + AMARILLO + "  Pulsa 0 en cualquier momento para cancelar." + BLANCO)

        ruta_default = _pedir_ruta_valida()
        if ruta_default is None:
            return

        actualizar_ruta_backup_default(ruta_default)
        mostrar_exito("Ruta por defecto guardada: " + ruta_default)

    # Menú: usar ruta por defecto o personalizada
    print("\n" + BLANCO + " ¿Dónde deseas guardar el backup?\n")
    print(" " + ROJO + "[1]" + BLANCO + " Usar ruta por defecto: " + CYAN + ruta_default)
    print(" " + ROJO + "[2]" + BLANCO + " Especificar ruta personalizada")
    print(" " + ROJO + "[3]" + BLANCO + " Cambiar ruta por defecto")
    print(" " + ROJO + "[4]" + BLANCO + " Eliminar ruta por defecto")
    print(" " + ROJO + "[0]" + BLANCO + " Cancelar\n")

    eleccion = input(" Elige una opción: ").strip()

    if eleccion == "0":
        return
    elif eleccion == "1":
        ruta_dst = ruta_default
        # Asegurarse de que la carpeta sigue existiendo
        if not os.path.exists(ruta_dst):
            try:
                os.makedirs(ruta_dst)
            except Exception as e:
                print(" " + ROJO + f"Error al acceder a la ruta por defecto: {e}")
                pausa("Pulsa Enter para volver...")
                return
    elif eleccion == "2":
        print("\n" + BLANCO + " Introduce la ruta completa (0 para cancelar):")
        ruta_dst = _pedir_ruta_valida()
        if ruta_dst is None:
            return
    elif eleccion == "3":
        print("\n" + BLANCO + " Introduce la nueva ruta por defecto (0 para cancelar):")
        nueva_ruta = _pedir_ruta_valida()
        if nueva_ruta is not None:
            actualizar_ruta_backup_default(nueva_ruta)
            mostrar_exito("Ruta por defecto actualizada: " + nueva_ruta)
        pausa("Pulsa Enter para volver...")
        return
    elif eleccion == "4":
        actualizar_ruta_backup_default(None)
        mostrar_exito("Ruta por defecto eliminada.")
        pausa("Pulsa Enter para volver...")
        return
    else:
        print(ROJO + " Opción no válida.")
        pausa("Pulsa Enter para volver...")
        return

    print("\n" + BLANCO + " Creando backup cifrado en " + CYAN + ruta_dst + BLANCO + " ...")
    info = realizar_backup(ruta_dst)
    mostrar_exito("Backup cifrado creado correctamente.")
    print("\n " + VERDE + "Archivo  : " + BLANCO + f"{info['archivo']}")
    print(" " + VERDE + "Cifrado  : " + BLANCO + "Fernet autenticado")
    print(" " + VERDE + "Hash     : " + BLANCO + f"{info['hash'][:16]}...")
    print(" " + VERDE + "Tamaño   : " + BLANCO + f"{info['tamaño_kb']} KB")

    pausa("Pulsa Enter para volver...")

def _restaurar_backup():
    """
    Restaura la base de datos desde un backup.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Restaurar Backup")

    backups = listar_backups()

    if not backups:
        print(ROJO + "\n No se encontraron backups en la base de datos.")
        pausa("Pulsa Enter para volver...")
        return

    print("\n " + BLANCO + "Backups disponibles:\n")
    for i, b in enumerate(backups, 1):
        nombre = os.path.basename(b["ruta"])
        tamaño = b["tamano_kb"]
        fecha = b["fecha"]
        proteccion = VERDE + "CIFRADO" if b["cifrado"] else AMARILLO + "ANTIGUO SIN CIFRAR"
        print(" " + ROJO + f"[{i}]" + BLANCO + f" {nombre}  ({tamaño} KB) | " +
              proteccion + BLANCO + f" | {fecha}")

    print(" " + ROJO + "[0]" + BLANCO + " Cancelar\n")

    eleccion = input(" Elige backup a restaurar: ").strip()

    if eleccion == "0":
        return

    if eleccion.isdigit() and 1 <= int(eleccion) <= len(backups):
        backup_seleccionado = backups[int(eleccion) - 1]
        ruta_archivo = backup_seleccionado["ruta"]
        confirmacion = input("\n" + AMARILLO + " ¿Seguro? Esto sobreescribirá la BD actual (s/n): " + BLANCO).strip().lower()

        if confirmacion == "s":
            contrasena = pedir_password_con_mascara(
                " Contraseña maestra con la que se creó el backup: "
            )
            ok = restaurar_backup(ruta_archivo, contrasena)
            if ok:
                mostrar_exito("Backup restaurado correctamente.")
            else:
                print(ROJO + "\n  [X] No se pudo restaurar. Revisa la contraseña o el archivo.")
    else:
        print(ROJO + " Opción no válida.")

    pausa("Pulsa Enter para volver...")

def mostrar_backups():
    """
    Menú separado para copias de seguridad.
    """
    try:
        while True:
            borrar_pantalla()
            imprimir_banner()
            mostrar_categoria("Backups")
            print("\n " + ROJO + "[1]" + BLANCO + " Crear backup cifrado")
            print(" " + ROJO + "[2]" + BLANCO + " Restaurar backup")
            print(" " + ROJO + "[0]" + BLANCO + " Volver al menú principal\n")

            opcion = input(" Elige una opción: ").strip()
            match opcion:
                case "1": _crear_backup()
                case "2": _restaurar_backup()
                case "0": return
                case _:
                    print(ROJO + " Opción no válida.")
                    pausa()
    except KeyboardInterrupt:
        mostrar_cancelacion("al menú principal")
        pausa()
        return

def _auditar_boveda():
    """
    Revisa las credenciales guardadas sin enviar datos fuera del equipo.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Auditoría Local de Bóveda")

    registros = listar_credenciales()
    if not registros:
        print(ROJO + "\n No hay credenciales para auditar.")
        pausa("Pulsa Enter para volver...")
        return

    repetidas = {}
    debiles = []
    antiguas = []
    ahora = datetime.now()

    for id_db, sitio, usuario, password, fecha, carpeta in registros:
        repetidas.setdefault(password, []).append((carpeta, sitio, usuario))

        problemas = []
        if len(password) < 12:
            problemas.append("menos de 12 caracteres")
        if not re.search(r"[A-ZÁÉÍÓÚÑÜ]", password):
            problemas.append("sin mayúsculas")
        if not re.search(r"[a-záéíóúüñ]", password):
            problemas.append("sin minúsculas")
        if not re.search(r"\d", password):
            problemas.append("sin números")
        if not re.search(r"\W", password):
            problemas.append("sin símbolos")
        if problemas:
            debiles.append((carpeta, sitio, usuario, ", ".join(problemas)))

        try:
            fecha_dt = datetime.fromisoformat(str(fecha))
            if (ahora - fecha_dt).days >= 180:
                antiguas.append((carpeta, sitio, usuario, (ahora - fecha_dt).days))
        except ValueError:
            pass

    repetidas = [items for items in repetidas.values() if len(items) > 1]

    print("\n " + CYAN + "Credenciales revisadas" + BLANCO + f": {len(registros)}")
    print(" " + CYAN + "Contraseñas repetidas " + BLANCO + f": {sum(len(g) for g in repetidas)}")
    print(" " + CYAN + "Contraseñas débiles   " + BLANCO + f": {len(debiles)}")
    print(" " + CYAN + "Credenciales antiguas " + BLANCO + f": {len(antiguas)}")

    if repetidas:
        print("\n " + ROJO + "Repetidas:" + BLANCO)
        for grupo in repetidas:
            sitios = ", ".join(f"{carpeta}/{sitio}/{usuario}" for carpeta, sitio, usuario in grupo)
            print("  - " + sitios)

    if debiles:
        print("\n " + ROJO + "Débiles:" + BLANCO)
        for carpeta, sitio, usuario, problemas in debiles[:10]:
            print(f"  - {carpeta}/{sitio}/{usuario}: {problemas}")

    if antiguas:
        print("\n " + AMARILLO + "Antiguas (+180 días):" + BLANCO)
        for carpeta, sitio, usuario, dias in antiguas[:10]:
            print(f"  - {carpeta}/{sitio}/{usuario}: {dias} días")

    pausa("Pulsa Enter para volver...")
