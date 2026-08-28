import sys
import os

# Configurar soporte de codificación UTF-8 en consola de Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Asegurar que el directorio de código esté en sys.path para ejecución global
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import colorama
from features.estado_red import comprobar_red
from features.simular_ataque import simular_ataque
from features.generar_contrasena import menu_generar_contrasena
from features.analizar_contrasena import analizar_contrasena
from features.gestionar_contrasenas import menu_gestionar
from utils.pantalla import borrar_pantalla, imprimir_banner, mostrar_creditos, elegir_opcion
from colorama import Fore
import webbrowser
from utils.db_manager import inicializar_db, registrar_log, configurar_o_desbloquear_boveda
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

    inicializar_db()
    if not configurar_o_desbloquear_boveda():
        print(Fore.LIGHTRED_EX + "\n  [!] No se pudo desbloquear la bóveda. Cerrando el programa." + Fore.WHITE)
        return

    while True:
        borrar_pantalla()
        imprimir_banner()
        mostrar_creditos()
        menu_principal()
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
                    contrasena = input("Introduce la contraseña a analizar: ")
                    analizar_contrasena(contrasena.strip())
                case 3:
                    contrasena = input("Introduce la contraseña a analizar: ")
                    simular_ataque(contrasena)
                case 4:
                    menu_generar_contrasena()
                case 5:
                    comprobar_red()
                case 6:
                    mostrar_historial()
                case 7:
                    webbrowser.open("https://github.com/iesgrancapitan-opt-2asir/proyecto-final-saulruizplaza-1")
        except RuntimeError as re:
            print(Fore.LIGHTRED_EX + f"\n\tError de bóveda: {re}" + Fore.WHITE)
            input("\n  Pulsa Enter para volver al menú principal...")
        except ValueError as ve:
            print(Fore.LIGHTRED_EX + f"\n\tError: {ve}" + Fore.WHITE)
            input("\n  Pulsa Enter para volver al menú principal...")
        except KeyboardInterrupt:
            print("\n\tSaliendo del programa...")
            break
        except Exception as e:
            print(Fore.LIGHTRED_EX + f"\n\tError inesperado: {e}" + Fore.WHITE)
            input("\n  Pulsa Enter para volver al menú principal...")
        finally:
            registrar_log("Fin")

if __name__ == "__main__":
    main()
