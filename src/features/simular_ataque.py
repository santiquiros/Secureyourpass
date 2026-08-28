import time, json, hashlib, requests
from utils.pantalla import borrar_pantalla, imprimir_banner, mostrar_categoria, pausa, mostrar_cancelacion
from colorama import Fore
from datetime import datetime
import xml.etree.ElementTree as ET
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from utils.db_manager import guardar_historial_ataque, resumen_secreto



# Definición de colores para la consola
ROJO = Fore.LIGHTRED_EX
VERDE = Fore.LIGHTGREEN_EX
BLANCO = Fore.WHITE
AZUL = Fore.BLUE

def consultar_api_pwned(contrasena):
    """
    Consulta la API de Have I Been Pwned de forma segura.
    Retorna (fue_filtrada, cantidad_apariciones).
    """
    # 1. Convertimos la contraseña a hash SHA-1 (en mayúsculas)
    hash_completo = hashlib.sha1(contrasena.encode('utf-8')).hexdigest().upper()
    prefijo = hash_completo[:5]
    sufijo_buscado = hash_completo[5:]

    # 2. Consultamos solo los primeros 5 caracteres para mantener la privacidad
    url_api = f"https://api.pwnedpasswords.com/range/{prefijo}"
    
    try:
        respuesta = requests.get(url_api, timeout=10)
        if respuesta.status_code != 200:
            return False, 0
        
        # 3. La API devuelve una lista de sufijos y sus frecuencias
        lineas_recibidas = (linea.split(':') for linea in respuesta.text.splitlines())
        
        for sufijo, contador in lineas_recibidas:
            if sufijo == sufijo_buscado:
                return True, int(contador)
        
        return False, 0
    except requests.exceptions.RequestException:
        print(ROJO + "[-] Error de conexión con el servidor de seguridad." + BLANCO)
        return False, 0

def simular_ataque(contrasena_usuario):
    """
    Verifica si la contraseña es vulnerable consultando bases de datos reales.
    """
    try:
        borrar_pantalla()
        imprimir_banner()
        mostrar_categoria("Analizando contraseña")

        print(AZUL + "[*]" + BLANCO + " Analizando filtraciones globales...")
        
        tiempo_inicio = time.time()
        
        # Llamada a la función de consulta
        fue_filtrada, total_apariciones = consultar_api_pwned(contrasena_usuario)
        
        tiempo_fin = time.time()
        duracion_total = tiempo_fin - tiempo_inicio

        # Diccionario de resultados con nombres de claves claros en español
        resultado = {
            "contraseña": contrasena_usuario,
            "resumen": resumen_secreto(contrasena_usuario),
            "encontrada": fue_filtrada,
            "intentos": total_apariciones, # En este contexto, 'intentos' son las apariciones
            "tiempo_total": duracion_total
        }

        # Guardar en el historial local
        guardar_historial_ataque(resultado)

        if fue_filtrada:
            print(ROJO + f"\n[!] ¡ALERTA! Esta contraseña ha sido filtrada {total_apariciones} veces.\n" + BLANCO)
            print(f"    Se recomienda cambiarla inmediatamente.")
        else:
            print(VERDE + "\n[+] Contraseña segura: No se encontraron registros de filtraciones.\n" + BLANCO)

        print(AZUL + f"[?]" + BLANCO + f" Tiempo de consulta: {duracion_total:.4f} segundos.")

        # Menú de exportación
        exportar_resultado(resultado)

    except KeyboardInterrupt:
        mostrar_cancelacion("al menú principal")
        pausa()
        return

def exportar_resultado(resultado):
    """
    Gestiona la exportación de los datos tras el análisis.
    """
    try:
        while True:
            print(f"\n¿Deseas exportar el informe de seguridad?" + BLANCO + f" (s/n): " + BLANCO)
            respuesta = input().strip().lower()
            if respuesta == "s":
                break
            elif respuesta == "n":
                return
            else:
                print("Por favor, introduce 's' para sí o 'n' para no.")

        print(f"\nSelecciona los formatos de exportación (ejemplo: 1,2):")
        print(ROJO + "[1]" + BLANCO + " Texto Plano (TXT)")
        print(ROJO + "[2]" + BLANCO + " Formato Datos (JSON)")
        print(ROJO + "[3]" + BLANCO + " Formato Web (XML)")
        print(ROJO + "[4]" + BLANCO + " Documento (PDF)")

        seleccion = input("\nOpciones: ").split(",")
        nombre_base = f"reporte_seguridad_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        for opcion in seleccion:
            opcion = opcion.strip()
            if opcion == "1":
                exportar_txt(resultado, nombre_base)
            elif opcion == "2":
                exportar_json(resultado, nombre_base)
            elif opcion == "3":
                exportar_xml(resultado, nombre_base)
            elif opcion == "4":
                exportar_pdf(resultado, nombre_base)

        pausa("Pulsa Enter para volver al menú principal...")

    except KeyboardInterrupt:
        mostrar_cancelacion("al menú principal")
        pausa()
        return

# --- Funciones de exportación con nombres de archivos y variables en español ---

def exportar_txt(datos, nombre_fichero):
    """
    Exporta el resultado del análisis en formato TXT.
    """
    ruta = f"{nombre_fichero}.txt"
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write("REPORTE DE SEGURIDAD - SECUREYOURPASS\n")
        archivo.write("="*38 + "\n")
        archivo.write(f"Contraseña analizada : {datos['resumen']}\n")
        archivo.write(f"Estado de filtración : {'Vulnerable' if datos['encontrada'] else 'Segura'}\n")
        archivo.write(f"Veces encontrada     : {datos['intentos']}\n")
        archivo.write(f"Tiempo de análisis   : {datos['tiempo_total']:.4f} seg\n")
    print(VERDE + "[+]" + BLANCO + f" Informe guardado: {ruta}")

def exportar_json(datos, nombre_fichero):
    """
    Exporta el resultado del análisis en formato JSON.
    """
    ruta = f"{nombre_fichero}.json"
    datos_exportables = {k: v for k, v in datos.items() if k != "contraseña"}
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos_exportables, archivo, indent=4, ensure_ascii=False)
    print(VERDE + "[+]" + BLANCO + f" Datos guardados: {ruta}")

def exportar_xml(datos, nombre_fichero):
    """
    Exporta el resultado del análisis en formato XML.
    """
    try:
        ruta = f"{nombre_fichero}.xml"
        # Creamos la estructura del XML
        raiz = ET.Element("ReporteSeguridad")
        
        ET.SubElement(raiz, "ContrasenaAnalizada").text = datos["resumen"]
        ET.SubElement(raiz, "FueFiltrada").text = "Sí" if datos["encontrada"] else "No"
        ET.SubElement(raiz, "TotalApariciones").text = str(datos["intentos"])
        ET.SubElement(raiz, "TiempoConsultaSegundos").text = f"{datos['tiempo_total']:.4f}"
        
        # Generamos el archivo con sangría para que sea legible
        arbol = ET.ElementTree(raiz)
        ET.indent(arbol, space="    ")
        arbol.write(ruta, encoding="utf-8", xml_declaration=True)
        
        print(VERDE + "[+]" + BLANCO + f" Archivo XML generado: {ruta}")
    except Exception as e:
        print(ROJO + "[-]" + BLANCO + f" Error al exportar XML: {e}")


def exportar_pdf(datos, nombre_fichero):
    """
    Genera un documento PDF con los resultados del análisis.
    """
    try:
        ruta = f"{nombre_fichero}.pdf"
        lienzo = canvas.Canvas(ruta, pagesize=letter)
        ancho, alto = letter

        # --- Encabezado ---
        lienzo.setFont("Helvetica-Bold", 18)
        lienzo.setFillColorRGB(0.1, 0.1, 0.5) # Color azul oscuro
        lienzo.drawString(50, alto - 50, "REPORTE DE SEGURIDAD: SecureYourPass")
        
        lienzo.setStrokeColorRGB(0.7, 0.7, 0.7)
        lienzo.line(50, alto - 60, ancho - 50, alto - 60)

        # --- Contenido ---
        lienzo.setFont("Helvetica", 12)
        lienzo.setFillColorRGB(0, 0, 0) # Negro
        
        eje_y = alto - 100
        espaciado = 25

        lineas_reporte = [
            f"Fecha del análisis: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Contraseña evaluada: {datos['resumen']}",
            f"¿Aparece en filtraciones?: {'SÍ - VULNERABLE' if datos['encontrada'] else 'NO - SEGURA'}",
            f"Cantidad de veces detectada: {datos['intentos']}",
            f"Tiempo de respuesta del servidor: {datos['tiempo_total']:.4f} segundos"
        ]

        for linea in lineas_reporte:
            lienzo.drawString(70, eje_y, linea)
            eje_y -= espaciado

        # --- Pie de página o aviso ---
        if datos['encontrada']:
            lienzo.setFillColorRGB(0.8, 0, 0) # Rojo para alerta
            lienzo.setFont("Helvetica-Bold", 12)
            lienzo.drawString(70, eje_y - 20, "RECOMENDACIÓN: Cambia esta contraseña de inmediato.")
        else:
            lienzo.setFillColorRGB(0, 0.5, 0) # Verde para éxito
            lienzo.drawString(70, eje_y - 20, "ESTADO: Tu contraseña no parece estar en bases de datos públicas.")

        lienzo.save()
        print(VERDE + "[+]" + BLANCO + f" Documento PDF creado: {ruta}")
    except Exception as e:
        print(ROJO + "[-]" + BLANCO + f" Error al exportar PDF: {e}")
