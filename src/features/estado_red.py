from utils.pantalla import borrar_pantalla, imprimir_banner, mostrar_creditos, elegir_opcion, mostrar_categoria, fecha_hoy
from colorama import Fore
import subprocess
import ipaddress
import sys
import socket
import time
from colorama import Fore
from scapy.all import IP, ICMP, sr1


def comprobar_red():
    """
    Permite al usuario comprobar el estado de la red.
    """
    try:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Ping Avanzado")

        ip_input = input("Introduzca dirección IP para realizar ping: ")
        ip = ipaddress.ip_address(ip_input)

        # Configuración
        num_paquetes = 10
        tamano_datos = 32
        timeout = 1
        ttl_inicial = 64

        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Ping Avanzado")

        # Resolución DNS
        try:
            hostname = socket.gethostbyaddr(str(ip))[0]
        except:
            hostname = "No disponible"

        # Mostrar información inicial
        print(Fore.RED + "[+]", Fore.WHITE + f"Destino        : {ip}")
        print(Fore.RED + "[+]", Fore.WHITE + f"Resolución DNS : {hostname}")
        print(Fore.RED + "[+]", Fore.WHITE + f"Paquetes       : {num_paquetes}")
        print(Fore.RED + "[+]", Fore.WHITE + f"Tamaño         : {tamano_datos} bytes")
        print(Fore.RED + "[+]", Fore.WHITE + f"Timeout        : {timeout}s")
        print(Fore.RED + "[+]", Fore.WHITE + f"TTL inicial    : {ttl_inicial}")
        print("─" * 40)
        print(Fore.LIGHTYELLOW_EX + f"       Respuesta desde {ip}" + Fore.WHITE)
        print("─" * 40)

        # Realizar ping
        tiempos = []
        paquetes_recibidos = 0

        for i in range(1, num_paquetes + 1):
            # Crear paquete ICMP
            paquete = IP(dst=str(ip), ttl=ttl_inicial) / ICMP() / (b'X' * tamano_datos)

            # Enviar y recibir
            inicio = time.time()
            respuesta = sr1(paquete, timeout=timeout, verbose=0)
            fin = time.time()

            if respuesta:
                tiempo_ms = (fin - inicio) * 1000
                tiempos.append(tiempo_ms)
                paquetes_recibidos += 1
                ttl_respuesta = respuesta.ttl if hasattr(respuesta, 'ttl') else ttl_inicial

                print(Fore.RED + f"[{i}]", Fore.WHITE + f"{tamano_datos} bytes | TTL = {ttl_respuesta} | tiempo = {tiempo_ms:.2f} ms")
            else:
                print(Fore.RED + f"[{i}]", Fore.WHITE + f"Timeout - No hay respuesta")

        # Estadísticas
        print("─" * 40)
        print(Fore.LIGHTYELLOW_EX +  " " * 8, "Estadísticas de ping" + Fore.WHITE)
        print("─" * 40)

        paquetes_perdidos = num_paquetes - paquetes_recibidos
        porcentaje_perdida = (paquetes_perdidos / num_paquetes) * 100

        print(f"    Paquetes enviados  : {num_paquetes}")
        print(f"    Paquetes recibidos : {paquetes_recibidos}")
        print(f"    Paquetes perdidos  : {paquetes_perdidos} ({porcentaje_perdida:.0f}%)")

        if tiempos:
            tiempo_min = min(tiempos)
            tiempo_max = max(tiempos)
            tiempo_medio = sum(tiempos) / len(tiempos)

            print(f"    Tiempo mínimo      : {tiempo_min:.2f} ms")
            print(f"    Tiempo máximo      : {tiempo_max:.2f} ms")
            print(f"    Tiempo medio       : {tiempo_medio:.2f} ms")



        # Análisis
        print("─" * 40)
        print(Fore.LIGHTYELLOW_EX + " " * 16, "Análisis" + Fore.WHITE)
        print("─" * 40)

        if paquetes_recibidos > 0:
            print(Fore.LIGHTGREEN_EX+ "✓", Fore.WHITE + "Host activo")

            if tiempos:
                if tiempo_medio < 10:
                    print(Fore.LIGHTGREEN_EX+ "✓", Fore.WHITE + "Latencia muy baja")
                elif tiempo_medio < 50:
                    print(Fore.LIGHTGREEN_EX + "✓", Fore.WHITE +"Latencia baja")
                elif tiempo_medio < 100:
                    print(Fore.LIGHTYELLOW_EX + "[!]", Fore.WHITE + "Latencia media")
                else:
                    print(Fore.LIGHTRED_EX + "X", Fore.WHITE + "Latencia alta")

                if porcentaje_perdida == 0:
                    print(Fore.LIGHTRED_EX + "✓", Fore.WHITE + "Sin pérdida de paquetes")
                elif porcentaje_perdida < 50:
                    print(Fore.LIGHTYELLOW_EX + "[!]", Fore.WHITE +  "Pérdida mínima de paquetes")
                else:
                    print(Fore.LIGHTRED_EX + "X", Fore.WHITE + "Pérdida significativa de paquetes")
        else:
            print(Fore.LIGHTRED_EX + "X", Fore.WHITE + "Host inaccesible")
            print(Fore.LIGHTRED_EX + "X", Fore.WHITE + "Sin respuesta")

        print("═" * 40)
        input("\nPresione Enter para continuar...")

    except KeyboardInterrupt:
        print(f"\n\tSaliendo del programa")
        sys.exit()
    except Exception as e:
        print(Fore.LIGHTRED_EX + "X", Fore.WHITE + f"\n Error Inesperado: {e}")
        input("\nPresione Enter para continuar...")

