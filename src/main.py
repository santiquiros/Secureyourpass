import colorama

from features.estado_red import comprobar_red
from features.simular_ataque import simular_ataque
from features.generar_contrasena import menu_generar_contrasena
from features.analizar_contrasena import analizar_contrasena
from features.gestionar_contrasenas import menu_gestionar
from utils.pantalla import borrar_pantalla, imprimir_banner, mostrar_creditos, elegir_opcion
from colorama import Fore
import webbrowser
from utils.db_manager import inicializar_db, registrar_log
from features.Historial import mostrar_historial

def main():
    def menu_principal():
        """
        Muestra el menú principal con sus categorías
        :return:
        """
        ROJO = Fore.LIGHTRED_EX
        print("\n " + ROJO + "[1] " + Fore.WHITE + "Gestionar contraseñas")
        print(" " + ROJO + "[2] " + Fore.WHITE + "Analizar contraseña")
        print(" " + ROJO + "[3] " + Fore.WHITE + "Simular ataque de contraseña")
        print(" " + ROJO + "[4] " + Fore.WHITE + "Generar contraseña segura")
        print(" " + ROJO + "[5] " + Fore.WHITE + "Comprobar estado de red")
        print(" " + ROJO + "[6] " + Fore.WHITE + "Historial")
        print(" " + ROJO + "[7] " + Fore.WHITE + "Créditos")
        print(" " + ROJO + "[0] " + Fore.WHITE + "Salir\n")

    while True:
        borrar_pantalla()
        imprimir_banner()
        mostrar_creditos()
        menu_principal()
        inicializar_db()
        registrar_log("Inicio")
        try:
            opcion = elegir_opcion(0,7)
            match opcion:
                case 0:
                    print("\tSaliendo del programa")
                    break
                case 1:
                    menu_gestionar()
                case 2:
                    try:
                        contrasena = input("Introduce la contraseña a analizar: ")
                        analizar_contrasena(contrasena.strip())
                    except ValueError as ve:
                        print(f"\tError: {ve}")
                case 3:
                    try:
                        contrasena = input("Introduce la contraseña a analizar: ")
                        simular_ataque(contrasena)
                    except ValueError as ve:
                        print(f"\tError: {ve}")
                case 4:
                    menu_generar_contrasena()
                case 5:
                    comprobar_red()
                case 6:
                    mostrar_historial()
                case 7:
                    webbrowser.open("https://github.com/iesgrancapitan-opt-2asir/proyecto-final-saulruizplaza-1")

            pass
        finally:
            registrar_log("Fin")

if __name__ == "__main__":
    main()
