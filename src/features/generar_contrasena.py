import secrets
from colorama import Fore

from utils.pantalla import (
    borrar_pantalla, imprimir_banner, mostrar_categoria, elegir_opcion,
    pausa, mostrar_menu, copiar_temporal, mostrar_cancelacion, mostrar_exito
)
from utils.db_manager import (
    obtener_config_db, actualizar_config_db, guardar_pass_generada,
    obtener_ultimas_5_generadas
)


ROJO = Fore.LIGHTRED_EX
VERDE = Fore.LIGHTGREEN_EX
BLANCO = Fore.WHITE
AZUL = Fore.BLUE

MINUSCULAS = list("abcdefghijklmnopqrstuvwxyz")
MAYUSCULAS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
NUMEROS = list("0123456789")
SIMBOLOS = list("!@#$%^&*")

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
    Menú principal de generación de contraseñas.
    """
    try:
        while True:
            mostrar_menu("Generar contraseña", [
                (1, "Generar contraseña automática"),
                (2, "Aplicar normas personalizadas"),
                (3, "Mostrar configuración actual"),
                (4, "Restaurar configuración por defecto"),
                (5, "Ver historial disponible"),
            ], volver="Volver")

            opcion = elegir_opcion(0, 5)
            match opcion:
                case 0: return
                case 1: generar_contrasena()
                case 2: aplicar_normas()
                case 3: mostrar_configuracion()
                case 4: restaurar_configuracion()
                case 5: ver_historial_pantalla()
    except KeyboardInterrupt:
        mostrar_cancelacion("al menú principal")
        pausa()
        return


def estado(valor):
    config = obtener_config_db()
    return VERDE + "[✓]" + BLANCO if config[valor] else ROJO + "[✗]" + BLANCO


def aplicar_normas():
    """
    Permite modificar las normas de generación.
    """
    try:
        while True:
            config = obtener_config_db()
            borrar_pantalla()
            imprimir_banner()
            mostrar_categoria("Normas de seguridad")

            print("\n " + ROJO + "[1]" + BLANCO + " Longitud mínima " + VERDE + str(config["longitud"]) + " caracteres" + BLANCO)
            print(" " + ROJO + "[2]" + BLANCO + " Mayúsculas " + estado("mayusculas"))
            print(" " + ROJO + "[3]" + BLANCO + " Minúsculas " + estado("minusculas"))
            print(" " + ROJO + "[4]" + BLANCO + " Números " + estado("numeros"))
            print(" " + ROJO + "[5]" + BLANCO + " Símbolos " + estado("simbolos"))
            print(" " + ROJO + "[6]" + BLANCO + " Símbolo obligatorio " + VERDE + str(config["simbolo_fijo"] or "Ninguno") + BLANCO)
            print(" " + ROJO + "[0]" + BLANCO + " Volver")

            opcion = elegir_opcion(0, 6)
            match opcion:
                case 1:
                    longitud = input("\n Nueva longitud [" + str(config["longitud"]) + "]: ").strip()
                    if longitud.isdigit() and 8 <= int(longitud) <= 128:
                        config["longitud"] = int(longitud)
                    else:
                        print(ROJO + "\tError: La longitud debe ser un número entre 8 y 128." + BLANCO)
                        pausa()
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
                        pausa()
                    actualizar_config_db(config)
                case 0:
                    return
    except KeyboardInterrupt:
        mostrar_cancelacion()
        pausa()
        return


def mostrar_configuracion():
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
    print(" " + BLANCO + "Símbolos    : " + estado_check("simbolos"))
    print(" " + BLANCO + "Símbolo fijo: " + VERDE + str(config["simbolo_fijo"] or "Ninguno") + BLANCO)
    pausa()


def restaurar_configuracion():
    actualizar_config_db(CONFIG_DEFAULT)
    mostrar_exito("Configuración restaurada a valores por defecto.")
    pausa()


def ver_historial_pantalla():
    """
    Muestra contraseñas generadas aún disponibles.
    """
    while True:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Historial: contraseñas disponibles")

        historial = obtener_ultimas_5_generadas(limite=10, solo_disponibles=True)
        historial = [registro for registro in historial if registro["recuperable"]]

        if not historial:
            print("\n  No hay contraseñas disponibles en el historial.")
            pausa()
            return

        for i, registro in enumerate(historial, 1):
            print(ROJO + f" [{i}]" + BLANCO + f" {registro['contrasena']:<32}" + AZUL + f" ({registro['fecha']})" + BLANCO)
        print(ROJO + " [0]" + BLANCO + " Volver")

        try:
            seleccion = int(input("\n  Selecciona una contraseña: ").strip())
        except ValueError:
            print(ROJO + "  Introduce un número válido." + BLANCO)
            pausa()
            continue

        if seleccion == 0:
            return
        if 1 <= seleccion <= len(historial):
            _acciones_password_generada(historial[seleccion - 1])
        else:
            print(ROJO + "  Número fuera de rango." + BLANCO)
            pausa()


def generar_contrasena():
    """
    Genera una contraseña segura y la guarda cifrada en historial.
    """
    try:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Generar contraseña")

        config = obtener_config_db()
        grupos = []
        if config["mayusculas"]: grupos.append(MAYUSCULAS)
        if config["minusculas"]: grupos.append(MINUSCULAS)
        if config["numeros"]: grupos.append(NUMEROS)
        if config["simbolos"]: grupos.append(SIMBOLOS)

        lista = [caracter for grupo in grupos for caracter in grupo]
        if not lista:
            print(ROJO + "\n  Error: No hay caracteres seleccionados en la configuración." + BLANCO)
            pausa()
            return

        longitud = config["longitud"]
        if config["simbolo_fijo"]:
            longitud -= len(config["simbolo_fijo"])

        if longitud < len(grupos):
            print(ROJO + "\n  Error: La longitud no permite incluir todos los tipos seleccionados." + BLANCO)
            pausa()
            return

        caracteres = [secrets.choice(grupo) for grupo in grupos]
        caracteres.extend(secrets.choice(lista) for _ in range(longitud - len(caracteres)))
        secrets.SystemRandom().shuffle(caracteres)
        contrasena = "".join(caracteres)

        if config["simbolo_fijo"]:
            contrasena += str(config["simbolo_fijo"])

        guardar_pass_generada(contrasena)

        print(VERDE + "\n  [+] " + BLANCO + contrasena)
        print(AZUL + "  [i] " + BLANCO + "Queda guardada cifrada en el historial hasta que la uses.")
        if input("\n  ¿Copiar al portapapeles durante 15 segundos? [s/N]: ").strip().lower() == "s":
            copiar_temporal(contrasena)
        pausa()
    except RuntimeError as re:
        print(ROJO + f"\n  [!] Error de bóveda: {re}" + BLANCO)
        print(AZUL + "  [i] Para guardar la contraseña cifrada debes abrir la bóveda." + BLANCO)
        pausa()
        return
    except KeyboardInterrupt:
        mostrar_cancelacion()
        pausa()
        return


def _acciones_password_generada(registro):
    """
    Permite copiar o usar una contraseña generada.
    """
    while True:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Contraseña generada")
        print(VERDE + f"\n  {registro['contrasena']}" + BLANCO)
        print(AZUL + f"  Generada: {registro['fecha']}" + BLANCO)
        print("\n " + ROJO + "[1]" + BLANCO + " Copiar al portapapeles")
        print(" " + ROJO + "[2]" + BLANCO + " Usar para crear credencial")
        print(" " + ROJO + "[0]" + BLANCO + " Volver\n")

        opcion = elegir_opcion(0, 2)
        if opcion == 0:
            return
        if opcion == 1:
            copiar_temporal(registro["contrasena"])
            pausa()
        elif opcion == 2:
            from features.gestionar_contrasenas import crear_entrada
            if crear_entrada(registro["contrasena"], registro["id"]):
                return
