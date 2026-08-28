from collections import defaultdict
from datetime import datetime

from colorama import Fore

from utils.pantalla import (
    borrar_pantalla, imprimir_banner, elegir_opcion, mostrar_categoria,
    pedir_password_con_mascara, pausa, mostrar_menu, copiar_temporal,
    mostrar_cancelacion
)
from utils.db_manager import (
    guardar_credencial, listar_credenciales, actualizar_credencial,
    eliminar_credencial, listar_carpetas
)


ROJO = Fore.LIGHTRED_EX
VERDE = Fore.LIGHTGREEN_EX
BLANCO = Fore.WHITE
AZUL = Fore.BLUE
AMARILLO = Fore.YELLOW


def menu_gestionar():
    """
    Menú principal de la bóveda de credenciales.
    """
    try:
        while True:
            mostrar_menu("Bóveda de credenciales", [
                (1, "Nueva entrada"),
                (2, "Ver por carpetas"),
                (3, "Buscar"),
                (4, "Modificar"),
                (5, "Eliminar"),
            ], volver="Volver al menú principal")

            opcion = elegir_opcion(0, 5)
            match opcion:
                case 1: crear_entrada()
                case 2: ver_detalles()
                case 3: buscar_entrada()
                case 4: modificar_entrada()
                case 5: eliminar_entrada()
                case 0: return
    except KeyboardInterrupt:
        mostrar_cancelacion("al menú principal")
        pausa()
        return


def pedir_datos_credencial(password_previa: str | None = None):
    """
    Pide datos de una credencial de forma consistente.
    """
    carpeta = input("  Carpeta [General]: ").strip() or "General"
    web = input("  Web/Sitio         : ").strip()
    usuario = input("  Usuario           : ").strip()

    if password_previa:
        print("  Contraseña        : usando contraseña generada")
        contrasena = password_previa
    else:
        contrasena = pedir_password_con_mascara("  Contraseña        : ").strip()

    return carpeta, web, usuario, contrasena


def crear_entrada(password_previa: str | None = None, id_generada: int | None = None):
    """
    Crea una nueva credencial. Puede recibir una contraseña generada desde historial.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Nueva entrada")

    carpeta, web, usuario, contrasena = pedir_datos_credencial(password_previa)
    if not web or not usuario or not contrasena:
        print(ROJO + "\n  Error: web, usuario y contraseña son obligatorios." + BLANCO)
        pausa()
        return False

    guardar_credencial(web, usuario, contrasena, carpeta)

    if id_generada is not None:
        from utils.db_manager import marcar_pass_generada_usada
        marcar_pass_generada_usada(id_generada)

    print(VERDE + f"\n  [+] Entrada guardada en la carpeta '{carpeta}'." + BLANCO)
    pausa()
    return True


def ver_detalles():
    """
    Lista credenciales agrupadas y permite ver/copiar detalles.
    """
    registros = listar_credenciales()
    if not registros:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Bóveda")
        print(ROJO + "\n  No hay entradas guardadas." + BLANCO)
        pausa()
        return

    indice = seleccionar(registros)
    if indice is None:
        return

    _mostrar_detalle_credencial(registros[indice])


def _mostrar_detalle_credencial(entrada):
    while True:
        id_db, sitio, usuario, password, fecha, carpeta = entrada
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Detalles de credencial")

        fecha_legible = _formatear_fecha(fecha)
        print("\n" + AZUL + "  ──── Credencial ────" + BLANCO)
        print(f"  Carpeta   : {carpeta}")
        print(f"  Sitio Web : {sitio}")
        print(f"  Usuario   : {usuario}")
        print(f"  Registrado: {fecha_legible}")
        print(f"  Contraseña: {'•' * len(password)}")

        print("\n " + ROJO + "[1]" + BLANCO + " Mostrar contraseña")
        print(" " + ROJO + "[2]" + BLANCO + " Copiar contraseña 15s")
        print(" " + ROJO + "[0]" + BLANCO + " Volver\n")

        opcion = elegir_opcion(0, 2)
        if opcion == 0:
            return
        if opcion == 1:
            print(AMARILLO + f"\n  Contraseña: {password}" + BLANCO)
            pausa()
        elif opcion == 2:
            copiar_temporal(password)
            pausa()


def modificar_entrada():
    """
    Modifica una credencial existente manteniendo valores si se deja vacío.
    """
    registros = listar_credenciales()
    if not registros:
        print(ROJO + "\n  No hay entradas." + BLANCO)
        pausa()
        return

    indice = seleccionar(registros)
    if indice is None:
        return

    id_db, sitio, usuario, password, fecha, carpeta = registros[indice]
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Modificar entrada")
    print("  Deja vacío para conservar el valor actual.\n")

    nueva_carpeta = input(f"  Carpeta [{carpeta}]: ").strip() or carpeta
    nuevo_sitio = input(f"  Web/Sitio [{sitio}]: ").strip() or sitio
    nuevo_usuario = input(f"  Usuario [{usuario}]: ").strip() or usuario
    nueva_password = pedir_password_con_mascara("  Contraseña: ").strip() or password

    actualizar_credencial(id_db, nuevo_sitio, nuevo_usuario, nueva_password, nueva_carpeta)
    print(VERDE + "\n  [+] Entrada modificada correctamente." + BLANCO)
    pausa()


def eliminar_entrada():
    """
    Elimina una credencial seleccionada.
    """
    registros = listar_credenciales()
    if not registros:
        return

    indice = seleccionar(registros)
    if indice is None:
        return

    id_db, sitio, usuario, password, fecha, carpeta = registros[indice]
    confirmacion = input(f"\n  ¿Seguro que quieres eliminar '{sitio}' de '{carpeta}'? [s/N]: ").strip().lower()

    if confirmacion == "s":
        eliminar_credencial(id_db)
        print(VERDE + "\n  [-] Entrada eliminada correctamente." + BLANCO)
    else:
        print(BLANCO + "\n  Operación cancelada.")
    pausa()


def buscar_entrada():
    """
    Busca credenciales por carpeta, sitio web o usuario.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Buscar credenciales")

    termino = input("\n  Buscar por carpeta, web o usuario: ").strip().lower()
    if not termino:
        return

    resultados = [
        reg for reg in listar_credenciales()
        if termino in reg[1].lower()
        or termino in reg[2].lower()
        or termino in reg[5].lower()
    ]

    if not resultados:
        print(ROJO + "\n  No se encontraron coincidencias." + BLANCO)
        pausa()
        return

    indice = seleccionar(resultados, titulo="Resultados de búsqueda")
    if indice is not None:
        _mostrar_detalle_credencial(resultados[indice])


def seleccionar(registros, titulo="Gestionar credenciales"):
    """
    Permite seleccionar una credencial de una lista agrupada por carpeta.
    """
    while True:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria(titulo)
        listar_visual(registros)

        try:
            numero = int(input("\n  Selecciona una entrada (0 para cancelar): ").strip())
            if numero == 0:
                return None
            if 1 <= numero <= len(registros):
                return numero - 1
            print(ROJO + "  Número fuera de rango." + BLANCO)
            pausa()
        except ValueError:
            print(ROJO + "  Introduce un número válido." + BLANCO)
            pausa()


def listar_visual(registros):
    """
    Imprime credenciales agrupadas por carpeta.
    """
    print("\n", AZUL + "──── Entradas guardadas ────" + BLANCO)
    agrupadas = defaultdict(list)
    for indice, reg in enumerate(registros, start=1):
        agrupadas[reg[5] or "General"].append((indice, reg))

    for carpeta in sorted(agrupadas):
        print("\n " + AMARILLO + f"[{carpeta}]" + BLANCO)
        for indice, reg in agrupadas[carpeta]:
            print(ROJO + f"  [{indice}]" + BLANCO + f" {reg[1]:<24} — {reg[2]}")

    print("\n" + ROJO + " [0]" + BLANCO + " Volver")


def _formatear_fecha(fecha):
    try:
        return datetime.fromisoformat(str(fecha)).strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return str(fecha)
