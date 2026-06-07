import sys, re
from utils.pantalla import borrar_pantalla, imprimir_banner, mostrar_creditos, elegir_opcion, mostrar_categoria, fecha_hoy
from colorama import Fore



ROJO = Fore.LIGHTRED_EX
VERDE = Fore.LIGHTGREEN_EX
BLANCO = Fore.WHITE
AZUL = Fore.BLUE
AMARILLO = Fore.YELLOW


def sino(resultado,clave):
    """
    Devuelve 'sí' en verde o 'no' en rojo según el valor booleano
    de la clave en el diccionario resultado.
    """
    return VERDE + "Sí" + BLANCO if resultado[clave] else ROJO + "No" + BLANCO


def analizar_contrasena(contrasena):
    """
    Analiza la seguridad de una contraseña y muestra el resultado por pantalla.
    """
    try:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria(f"Análisis contraseña: {contrasena}")
        resultado = {
            "Longitud": False,
            "Mayusculas": False,
            "Minusculas": False,
            "Numeros": False,
            "Simbolos": 0,
            "Nivel Seguridad": 0,
            "Recomendacion": []
        }
        if len(contrasena) >= 12:
            resultado["Longitud"] = True
            resultado["Nivel Seguridad"] += 1
        else:
            resultado["Recomendacion"].append("Utiliza una contraseña del al menos 12 caracteres")

        if re.search(r'[A-ZÁÉÍÓÚÑÜ]', contrasena):
            resultado["Mayusculas"] = True
            resultado["Nivel Seguridad"] += 1
        else:
            resultado["Recomendacion"].append("Añade al menos una letra mayúscula")

        if re.search(r'[a-záéíóúüñ]', contrasena):
            resultado["Minusculas"] = True
            resultado["Nivel Seguridad"] += 1
        else:
            resultado["Recomendacion"].append("Añade al menos una letra minúscula")

        if re.search(r'\d', contrasena):
            resultado["Simbolos"] = True
            resultado["Nivel Seguridad"] += 1
        else:
            resultado["Recomendacion"].append("Incluye al menos un número")


        if re.search(r'\W', contrasena) and len(re.findall(r'\W', contrasena)) == 1:
            resultado["Simbolos"] = True
            resultado["Nivel Seguridad"] += 0.5
            resultado["Recomendacion"].append("Añade otro símbolo especial (@, #, !, %, ...)")

        elif re.search(r'\W', contrasena) and len(re.findall(r'\W', contrasena)) > 1:
            resultado["Símbolos"] = True
            resultado["Nivel Seguridad"] += 1
        else:
            resultado["Recomendacion"].append("Añade un símbolo especial (@, #, !, %, ...)")

        if resultado["Nivel Seguridad"] >= 4:
            nivel_texto = VERDE + "ALTA" + BLANCO
        elif resultado["Nivel Seguridad"] >= 2.5:
            nivel_texto = AMARILLO + "MEDIA" + BLANCO
        else:
            nivel_texto = ROJO + "BAJA" + BLANCO


        print("\n " + BLANCO + "Longitud   : " + (VERDE + "Correcta" if resultado["Longitud"] else ROJO + "Incorrecta") + BLANCO)
        print(" " + BLANCO + "Mayúsculas : " + sino(resultado,"Mayusculas"))
        print(" " + BLANCO + "Minúsculas : " + sino(resultado,"Minusculas"))
        print(" " + BLANCO + "Números    : " + sino(resultado,"Numeros"))
        print(" " + BLANCO + "Símbolos   : " + sino(resultado,"Simbolos"))
        print("\n " + BLANCO + "Nivel de seguridad: " + nivel_texto)

        if resultado["Recomendacion"]:
            print("\n " + BLANCO + "Recomendaciones:")
            for r in resultado["Recomendacion"]:
                print(" " + ROJO + "- " + BLANCO + r)

        input("\n  Pulsa Enter para continuar...")

    except KeyboardInterrupt:
        print(f"\tSaliendo del programa")
        sys.exit()

