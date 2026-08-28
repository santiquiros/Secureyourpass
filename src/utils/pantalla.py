import os, threading, time
from colorama import Fore, Style
from datetime import datetime

try:
    import msvcrt
except ImportError:
    msvcrt = None

try:
    import pyperclip
except ImportError:
    pyperclip = None

def borrar_pantalla():
    """
    Limpia la pantalla
    """
    os.system("cls")


def imprimir_banner():
    """
    Imprime Banner CyberCLI
    """
    try:
        print(Fore.RED + r"""
   _____                       __     __              _____              
  / ____|                      \ \   / /             |  __ \             
 | (___   ___  ___ _   _ _ __ __\ \_/ /__  _   _ _ __| |__) |_ _ ___ ___ 
  \___ \ / _ \/ __| | | | '__/ _ \   / _ \| | | | '__|  ___/ _` / __/ __|
  ____) |  __/ (__| |_| | | |  __/| | (_) | |_| | |  | |  | (_| \__ \__ \
 |_____/ \___|\___|\__,_|_|  \___||_|\___/ \__,_|_|  |_|   \__,_|___/___/
                                                                         
                                                                         
        """)
    except KeyboardInterrupt:
        print()
        raise


def mostrar_creditos():
    """
    Muestra los creditos
    """
    try:
        print(Fore.WHITE + "─" * 79)
        print(
            Fore.WHITE + "─" + Fore.YELLOW + Style.BRIGHT + "       Proyecto realizado por Saúl Ruiz Plaza & Santiago Quirós Arenas       " + Fore.WHITE + "─")
        print(Fore.WHITE + "─" * 79)
    except KeyboardInterrupt:
        print()
        raise


def elegir_opcion(min: int, max: int):
    """
    Comprueba que la opción sea entero y válida que corresponda entre las opciones proporcionadas
    Control + C se propaga para que cada menú decida a dónde volver.
    :param min: Valor mínimo posible
    :param max: Valor máximo posible
    :return: Opción válida
    """
    while True:
        try:
            opcion = int(input("Selecciona una opción: "))
            if min <= opcion and opcion <= max:
                return opcion
            else:
                print(Fore.LIGHTRED_EX + "\tError: Valor no válido" + Fore.WHITE)
        except ValueError:
            print(Fore.LIGHTRED_EX + "\tError: Valor no válido" + Fore.WHITE)
        except KeyboardInterrupt:
            print()
            raise

def imprimir_caja(titulo: str, lineas: list[str]):
    """
    Imprime una caja sencilla con el estilo visual del proyecto.
    """
    ancho = max([len(titulo)] + [len(linea) for linea in lineas] + [36]) + 4
    print(Fore.WHITE + "+" + "-" * ancho + "+")
    print(Fore.WHITE + "| " + Fore.YELLOW + Style.BRIGHT + titulo.center(ancho - 2) + Fore.WHITE + " |")
    print(Fore.WHITE + "+" + "-" * ancho + "+")
    for linea in lineas:
        print(Fore.WHITE + "| " + Fore.WHITE + linea.ljust(ancho - 2) + Fore.WHITE + " |")
    print(Fore.WHITE + "+" + "-" * ancho + "+")

def pedir_password_con_mascara(prompt: str = "Contraseña: ") -> str:
    """
    Pide una contraseña mostrando un punto por cada carácter escrito.
    """
    if msvcrt is None:
        return input(prompt)

    print(prompt, end="", flush=True)
    password = ""
    while True:
        tecla = msvcrt.getwch()
        if tecla in ("\r", "\n"):
            print()
            return password
        if tecla == "\003":
            raise KeyboardInterrupt
        if tecla == "\b":
            if password:
                password = password[:-1]
                print("\b \b", end="", flush=True)
            continue
        if tecla in ("\x00", "\xe0"):
            msvcrt.getwch()
            continue
        password += tecla
        print("•", end="", flush=True)

def pausa(mensaje: str = "Pulsa Enter para continuar..."):
    try:
        input("\n  " + mensaje)
    except KeyboardInterrupt:
        print()

def mostrar_exito(mensaje: str):
    """Muestra una confirmación visual consistente."""
    print("\n" + Fore.LIGHTGREEN_EX + "  [✓] " + Fore.WHITE + mensaje)

def mostrar_cancelacion(destino: str = "al menú anterior"):
    """Informa de una cancelación sin mostrar una traza de error."""
    print("\n" + Fore.LIGHTYELLOW_EX + "  [!] " + Fore.WHITE +
          f"Operación cancelada. Volviendo {destino}.")

def mostrar_menu(titulo: str, opciones: list[tuple[int, str]], volver: str = "Volver"):
    """
    Muestra un menú numerado consistente.
    """
    borrar_pantalla()
    imprimir_banner()
    mostrar_categoria(titulo)
    print()
    for numero, texto in opciones:
        print(" " + Fore.LIGHTRED_EX + f"[{numero}]" + Fore.WHITE + f" {texto}")
    print(" " + Fore.LIGHTRED_EX + "[0]" + Fore.WHITE + f" {volver}\n")

def copiar_temporal(texto: str, segundos: int = 15) -> bool:
    """
    Copia texto al portapapeles y lo limpia automáticamente después.
    """
    if pyperclip is None:
        print(Fore.BLUE + "  [i] " + Fore.WHITE + "Instala pyperclip para copiar al portapapeles.")
        return False

    pyperclip.copy(texto)
    print(Fore.LIGHTGREEN_EX + f"  [+] Copiado al portapapeles durante {segundos} segundos." + Fore.WHITE)

    def limpiar():
        time.sleep(segundos)
        try:
            if pyperclip.paste() == texto:
                pyperclip.copy("")
        except Exception:
            pass

    threading.Thread(target=limpiar, daemon=True).start()
    return True

def mostrar_categoria(categoria: str):
    """
    Muestra una categoría con un banner decorativo.
    """
    TOTAL = 52 #Restamos los signos
    long = (TOTAL - len(categoria)) // 2
    print(Fore.WHITE + "─" * 54)
    print(Fore.WHITE + "─" + " " * long + Fore.YELLOW + Style.BRIGHT + categoria + " " * long + Fore.WHITE + "─")
    print(Fore.WHITE + "─" * 54)

def fecha_hoy():
    """
    Imprime fecha y hora
    """
    return datetime.now().strftime("%d/%m/%Y %H:%M")
