import sys, os, datetime
from colorama import Fore, Style
from datetime import datetime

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
        print("\tSaliendo del programa")
        sys.exit()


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
        print("\tSaliendo del programa")
        sys.exit()


def elegir_opcion(min: int, max: int):
    """
    Comprueba que la opción sea entero y válida que corresponda entre las opciones proporcionadas
    Ademas, si hace Control + C, saldrá del programa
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
            print("\tSaliendo del programa")
            sys.exit()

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
