from utils.pantalla import borrar_pantalla, imprimir_banner, mostrar_categoria, elegir_opcion, fecha_hoy
from colorama import Fore
import sys, random
from utils.db_manager import obtener_config_db, actualizar_config_db, guardar_pass_generada, obtener_ultimas_5_generadas

ROJO = Fore.LIGHTRED_EX
VERDE = Fore.LIGHTGREEN_EX
BLANCO = Fore.WHITE
AZUL = Fore.BLUE

MINUSCULAS = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s",
            "t", "u", "v", "w", "x", "y", "z"]
MAYUSCULAS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S",
            "T", "U", "V", "W", "X", "Y", "Z"]
NUMEROS = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
SIMBOLOS = ["!", "@", "#", "$", "%", "^", "&", "*"]

CONFIG_DEFAULT = {
    "longitud": 16,
    "mayusculas": True,
    "minusculas": True,
    "numeros": True,
    "simbolos": True,
    "simbolo_fijo": None,
}

def menu_generar_contrasena():
    """
    Muestra el menú principal de generación de contraseñas y gestiona la navegación.
    """
    try:
        while True:
            borrar_pantalla()
            imprimir_banner()
            mostrar_categoria("Generar contraseña")

            print("\n", ROJO + "[1]", Fore.WHITE + "Generar contraseña automática")
            print(ROJO + " [2]", Fore.WHITE + "Aplicar normas personalizadas")
            print(ROJO + " [3]", Fore.WHITE + "Mostrar configuración actual")
            print(ROJO + " [4]", Fore.WHITE + "Restaurar configuración por defecto")
            print(ROJO + " [5]", Fore.WHITE + "Ver historial (Últimas 5)")
            print(ROJO + " [0]", Fore.WHITE + "Salir")

            opcion = elegir_opcion(0,5)
            match opcion:
                case 0:
                    return
                case 1:
                    generar_contrasena()
                case 2:
                    aplicar_normas()
                case 3:
                    mostrar_configuracion()
                case 4:
                    restaurar_configuracion()
                case 5:
                    ver_historial_pantalla()
    except KeyboardInterrupt:
        print(f"\tSaliendo del programa")
        sys.exit()


def estado(valor):
    """
    Muestra el valor actual la clave del diccionario CONFIG
    """
    try:
        config = obtener_config_db()
        if config[valor]:
            return VERDE + "[✓]" + BLANCO
        else:
            return ROJO + "[✗]" + BLANCO
    except KeyboardInterrupt:
        print(f"\tSaliendo del programa")
        sys.exit()


def aplicar_normas():
    """
    Permite al usuario modificar las normas de seguridad de la contraseña desde un menú interactivo.
    """
    try:
        while True:
            config = obtener_config_db()
            borrar_pantalla()
            imprimir_banner()
            mostrar_categoria("Normas de seguridad")

            print("\n " + ROJO + "[1]" + BLANCO + " Longitud mínima " + VERDE + str(config["longitud"]) + " caracteres" + BLANCO)
            print(" "  + ROJO + "[2]" + BLANCO + " Mayúsculas "        + estado("mayusculas"))
            print(" "  + ROJO + "[3]" + BLANCO + " Minúsculas "        + estado("minusculas"))
            print(" "  + ROJO + "[4]" + BLANCO + " Números "           + estado("numeros"))
            print(" "  + ROJO + "[5]" + BLANCO + " Símbolos "          + estado("simbolos"))
            print(" "  + ROJO + "[6]" + BLANCO + " Símbolo obligatorio " + VERDE + str(config["simbolo_fijo"] or ROJO + "Ninguno") + BLANCO)
            print(" "  + ROJO + "[0]" + BLANCO + " Volver")

            opcion = elegir_opcion(0, 6)

            match opcion:
                case 1:
                    longitud = input("\n Nueva longitud [" + str(config["longitud"]) + "]: ").strip()
                    if longitud.isdigit() and int(longitud) <= 128 and int(longitud) >= 8:
                        config["longitud"] = int(longitud)
                    else:
                        print(ROJO + "\tError: La longitud debe ser un número entre 8 y 128." + BLANCO)
                        input("\n  Pulsa Enter para continuar...")
                    actualizar_config_db(config)
                case 2:
                    config["mayusculas"] = not config["mayusculas"]
                    actualizar_config_db(config)
                case 3:
                    config["minusculas"] = not config["minusculas"]
                    actualizar_config_db(config)
                case 4:
                    config["numeros"] = not config["numeros"]
                    actualizar_config_db(config)
                case 5:
                    config["simbolos"] = not config["simbolos"]
                    actualizar_config_db(config)
                case 6:
                    simbolo = input("\n Símbolo obligatorio (Enter para quitar): ").strip()
                    if not simbolo:
                        config["simbolo_fijo"] = None
                    elif len(simbolo) == 1:
                        config["simbolo_fijo"] = simbolo
                    else:
                        print(ROJO + "\tError: Debe ser un único símbolo válido." + BLANCO)
                        input("\n  Pulsa Enter para continuar...")
                    actualizar_config_db(config)
                case 0:
                    break

    except KeyboardInterrupt:
        sys.exit()


def mostrar_configuracion():
    """
    Muestra por pantalla la configuración actual almacenada en la base de datos.
    """
    try:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Configuración actual")
        config = obtener_config_db()

        def estado_check(clave):
            return VERDE + "[✓]" + BLANCO if config[clave] else ROJO + "[✗]" + BLANCO

        print("\n " + BLANCO + "Longitud    : " + VERDE + str(config["longitud"]) + " caracteres" + BLANCO)
        print(" " + BLANCO + "Mayúsculas  : " + estado_check("mayusculas"))
        print(" " + BLANCO + "Minúsculas  : " + estado_check("minusculas"))
        print(" " + BLANCO + "Números     : " + estado_check("numeros"))
        print(" " + BLANCO + "Símbolos Asc : " + estado_check("simbolos"))
        print(" " + BLANCO + "Símbolo fijo: " + VERDE + str(config["simbolo_fijo"] or "Ninguno") + BLANCO)

        input("\n  Pulsa Enter para continuar...")
    except KeyboardInterrupt:
        sys.exit()


def restaurar_configuracion():
    """
    Restablece la configuración a los valores por defecto y la guarda en la base de datos.
    """
    try:
        actualizar_config_db(CONFIG_DEFAULT)

        print(VERDE + "\n  ✔ Configuración restaurada a valores por defecto." + BLANCO)
        input("\n  Pulsa Enter para continuar...")
    except KeyboardInterrupt:
        sys.exit()


def ver_historial_pantalla():
    """
    Muestra las últimas 5 contraseñas generadas almacenadas en la base de datos.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria("Historial: Últimas 5 contraseñas")

    historial = obtener_ultimas_5_generadas()

    if not historial:
        print("\n  No hay contraseñas en el historial.")
    else:
        print("")
        for i, registro in enumerate(historial, 1):
            pwd = registro[0]
            fecha = registro[1]
            print(ROJO + f" [{i}]" + BLANCO + f" {pwd:<30}" + AZUL + f" ({fecha})" + BLANCO)

    input("\n  Pulsa Enter para volver...")


def generar_contrasena():
    """
    Genera una contraseña aleatoria según la configuración activa y la guarda en la base de datos.
    """
    try:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Generar contraseña")

        config = obtener_config_db()
        lista = []
        if config["mayusculas"]: lista.extend(MAYUSCULAS)
        if config["minusculas"]: lista.extend(MINUSCULAS)
        if config["numeros"]: lista.extend(NUMEROS)
        if config["simbolos"]: lista.extend(SIMBOLOS)

        if not lista:
            print(ROJO + "\n  Error: No hay caracteres seleccionados en la configuración." + BLANCO)
            input("\n  Pulsa Enter para continuar...")
            return

        longitud = config["longitud"]
        if config["simbolo_fijo"]:
            longitud -= len(config["simbolo_fijo"])

        contrasena = "".join(random.choice(lista) for c in range(longitud))

        if config["simbolo_fijo"]:
            contrasena += str(config["simbolo_fijo"])
        
        guardar_pass_generada(contrasena)

        print(VERDE + "\n  [+] " + BLANCO + contrasena)
        input("\n  Pulsa Enter para continuar...")
    except KeyboardInterrupt:
        sys.exit()

