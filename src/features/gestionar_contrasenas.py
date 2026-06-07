from colorama import Fore, init
from utils.pantalla import borrar_pantalla, imprimir_banner, elegir_opcion, mostrar_categoria
from utils.db_manager import obtener_conexion, guardar_credencial, listar_credenciales
from datetime import datetime

# Inicialización de colores
ROJO = Fore.LIGHTRED_EX
VERDE = Fore.LIGHTGREEN_EX
BLANCO = Fore.WHITE
AZUL = Fore.BLUE

def menu_gestionar():
    """
    Muestra el menú principal de gestión de credenciales y redirige a las funciones
    de creación, visualización, modificación o eliminación.
    """
    while True:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Gestionar credenciales")
        print("\n", ROJO + "[1]", Fore.WHITE + "Nueva entrada")
        print(ROJO + " [2]", Fore.WHITE + "Detalles")
        print(ROJO + " [3]", Fore.WHITE + "Modificar")
        print(ROJO + " [4]", Fore.WHITE + "Eliminar")
        print(ROJO + " [0]", Fore.WHITE + "Volver")

        opcion = elegir_opcion(0, 4)
        match opcion:
            case 1: crear_entrada()
            case 2: ver_detalles()
            case 3: modificar_entrada()
            case 4: eliminar_entrada()
            case 0: return

def crear_entrada():
    """
    Solicita al usuario los datos de una nueva credencial (usuario, contraseña y web)
    y los almacena de forma persistente en la base de datos.
    """
    print("\n", VERDE + "──── Nueva entrada ────" + BLANCO)

    usuario    = input("  Usuario   : ").strip()
    contrasena = input("  Contraseña: ").strip()
    web        = input("  Web       : ").strip()

    guardar_credencial(web, usuario, contrasena)

    print(Fore.GREEN + "\n  [+] Entrada guardada correctamente en la base de datos.")
    input("\tPulse Enter para continuar")

def ver_detalles():
    """
    Muestra la lista de sitios guardados y, tras la selección del usuario,
    expone los detalles completos incluyendo la fecha de registro y la contraseña.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Detalles")
    
    registros = listar_credenciales()
    if not registros:
        print(Fore.RED + "\n  No hay entradas guardadas.")
        input("\n  Presiona Enter para volver...")
        return

    indice = seleccionar(registros)
    if indice is None: return

    entrada = registros[indice]
    fecha = datetime.fromisoformat(entrada[4])

    print("\n", AZUL + "──── Detalles ────" + BLANCO)
    print(f"  Sitio Web : {entrada[1]}")
    print(f"  Usuario   : {entrada[2]}")
    print(f"  Registrado: {fecha.strftime('%H:%M:%S')}")
    print(f"  Contraseña: {'•' * len(entrada[3])}")

    mostrar = input("\n  ¿Mostrar contraseña? [s/N]: ").strip().lower()
    if mostrar == "s":
        print(Fore.YELLOW + f"  Contraseña: {entrada[3]}" + BLANCO)
        input("\tPulse Enter para continuar ")

def modificar_entrada():
    """
    Permite actualizar los campos de una credencial existente. Si el usuario 
    deja un campo vacío, se conserva el valor original de la base de datos.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Modificar entrada")
    
    registros = listar_credenciales()
    if not registros:
        print(Fore.RED + "\n  No hay entradas.")
        input(); return

    indice = seleccionar(registros)
    if indice is None: return

    entrada = registros[indice]
    id_db = entrada[0]

    print("\n", ROJO + "──── Modificar entrada ────" + BLANCO)
    print("  (Deja vacío para no cambiar el valor)\n")
    
    nuevo_u = input(f"  Usuario [{entrada[2]}]: ").strip()
    nueva_p = input(f"  Contraseña: ").strip()
    nuevo_w = input(f"  Web     [{entrada[1]}]: ").strip()

    usuario_f = nuevo_u if nuevo_u else entrada[2]
    pass_f    = nueva_p if nueva_p else entrada[3]
    web_f     = nuevo_w if nuevo_w else entrada[1]

    with obtener_conexion() as conn:
        conn.execute("UPDATE credenciales SET sitio=?, usuario=?, password=? WHERE id=?",
                     (web_f, usuario_f, pass_f, id_db))

    print(Fore.GREEN + "\n  [+] Entrada modificada correctamente.")
    input("\tPulse Enter para continuar ")

def eliminar_entrada():
    """
    Solicita la selección de una credencial y, tras una confirmación de seguridad,
    la elimina permanentemente de la base de datos.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Eliminar entrada")
    
    registros = listar_credenciales()
    if not registros: return

    indice = seleccionar(registros)
    if indice is None: return

    id_db = registros[indice][0]
    web = registros[indice][1]
    
    confirmacion = input(f"\n  ¿Seguro que quieres eliminar '{web}'? [s/N]: ").strip().lower()

    if confirmacion == "s":
        with obtener_conexion() as conn:
            conn.execute("DELETE FROM credenciales WHERE id=?", (id_db,))
        print(Fore.GREEN + "\n  [-] Entrada eliminada correctamente.")
    else:
        print(Fore.WHITE + "\n  Operación cancelada.")
    input("\n  Presiona Enter para continuar...")


def seleccionar(registros):
    """
    Gestiona la entrada por teclado para elegir un elemento de la lista mostrada.

    Args:
        registros (list): Lista de tuplas obtenidas de la base de datos.

    Returns:
        int: El índice de la lista seleccionado, o None si la selección es cancelada.
    """
    while True:
        try:
            borrar_pantalla()
            imprimir_banner()
            mostrar_categoria("Gestionar credenciales")
            listar_visual(registros)
            numero = int(input("\n  Selecciona una entrada (0 para cancelar): ").strip())

            if numero == 0:
                return None

            if 1 <= numero <= len(registros):
                return numero - 1

            print(Fore.RED + "  Número fuera de rango.")
            input("Pulsa Enter para continuar...")

        except ValueError:
            print(Fore.RED + "  Introduce un número válido.")
            input("Pulsa Enter para continuar...")

def listar_visual(registros):
    """
    Imprime en pantalla de forma formateada la lista de sitios y usuarios
    disponibles en los registros proporcionados.
    
    Args:
        registros (list): Lista de registros (tuplas) a visualizar.
    """
    print("\n", AZUL + "──── Entradas guardadas ────" + BLANCO)
    for i, reg in enumerate(registros, start=1):
        # reg[1] es el sitio, reg[2] es el usuario
        print(ROJO + f" [{i}]", Fore.WHITE + f"{reg[1]:<20} — {reg[2]}")
    print(ROJO + f" [0]", Fore.WHITE + "Volver")