# 🔐 SecureYourPass — CyberCLI

![Banner](img/banner.png)

Herramienta de seguridad de contraseñas en línea de comandos desarrollada en Python. Permite gestionar, analizar, generar y atacar contraseñas, además de comprobar el estado de la red, todo desde una interfaz CLI con estética de terminal hacker.

---

## Índice

1. [Estructura del Proyecto](#estructura)
2. [Dependencias](#dependencias)
3. [src/main.py - Código Completo](#mainpy)
4. [src/utils/db_manager.py - Código Completo](#dbmanager)
5. [src/utils/pantalla.py - Código Completo](#pantalla)
6. [src/features/gestionar_contrasenas.py - Código Completo](#gestionar)
7. [src/features/analizar_contrasena.py - Código Completo](#analizar)
8. [src/features/generar_contrasena.py - Código Completo](#generar)
9. [src/features/simular_ataque.py - Código Completo](#simular)
10. [src/features/estado_red.py - Código Completo](#red)
11. [src/features/historial.py - Código Completo](#historial)
12. [Base de Datos](#db)
13. [Flujo de Ejecución](#flujo)

---

<a name="estructura"></a>
## 1. Estructura del Proyecto

```
proyecto-final/
│
├── src/
│   ├── main.py
│   ├── features/
│   │   ├── estado_red.py
│   │   ├── simular_ataque.py
│   │   ├── generar_contrasena.py
│   │   ├── analizar_contrasena.py
│   │   ├── gestionar_contrasenas.py
│   │   └── Historial.py
│   └── utils/
│       ├── pantalla.py
│       └── db_manager.py
│
├── img/
└── README.md
```

---

<a name="dependencias"></a>
## 2. Dependencias

Las dependencias necesarias para ejecutar el proyecto son:

| Librería | Uso |
|---|---|
| `colorama` | Colores en terminal |
| `sqlite3` | Base de datos local (incluida en Python) |
| `webbrowser` | Abrir enlace de créditos |
| `platform` | Info del sistema para logs |
| `uuid` | Identificador de sesión |
| `hashlib` | Hash SHA-256 para backups |
| `gzip` / `shutil` | Compresión de backups |

Instalar dependencias externas:

```bash
pip install colorama
```

---

<a name="mainpy"></a>
## 3. src/main.py

Punto de entrada del programa. Muestra el menú principal y redirige al módulo correspondiente según la opción elegida.

![Menú principal](img/1main.png)

El menú ofrece las siguientes opciones:

- `[1]` Gestionar contraseñas
- `[2]` Analizar contraseña
- `[3]` Simular ataque de contraseña
- `[4]` Generar contraseña segura
- `[5]` Comprobar estado de red
- `[6]` Historial
- `[7]` Créditos
- `[0]` Salir

---

<a name="dbmanager"></a>
## 4. src/utils/db_manager.py

Gestiona toda la persistencia del programa mediante SQLite. Todas las funciones están encapsuladas dentro de `main()` y se devuelven como una tupla.

### Tablas que crea

| Tabla | Descripción |
|---|---|
| `credenciales` | Sitio, usuario y contraseña guardados |
| `historial_ataques` | Resultado de cada simulación de ataque |
| `configuracion` | Parámetros de generación de contraseñas |
| `historial_generadas` | Últimas 5 contraseñas generadas |
| `logs_acceso` | Log de inicio/cierre por sesión |
| `estadisticas_globales` | Acumulado total de ataques, intentos y tiempo |

### Funciones que expone

```python
inicializar_db()          # Crea tablas si no existen
guardar_credencial()      # Inserta nueva credencial
listar_credenciales()     # Devuelve todas las credenciales
obtener_config_db()       # Lee configuración actual
actualizar_config_db()    # Guarda nueva configuración
guardar_pass_generada()   # Guarda contraseña generada
obtener_ultimas_5_generadas()
guardar_historial_ataque()
obtener_historial_ataques()
obtener_estadisticas()
registrar_log()           # Registra evento de sesión
obtener_logs()
realizar_backup()         # Backup comprimido .db.gz con SHA-256
restaurar_backup()
listar_backups()
```

---

<a name="pantalla"></a>
## 5. src/utils/pantalla.py

Módulo de utilidades visuales para la terminal. Todas las funciones se devuelven desde `main()`.

### Funciones

| Función | Descripción |
|---|---|
| `borrar_pantalla()` | Limpia la terminal (`cls`) |
| `imprimir_banner()` | Muestra el banner ASCII de CyberCLI en rojo |
| `mostrar_creditos()` | Muestra los autores del proyecto |
| `elegir_opcion(min, max)` | Valida entrada numérica del usuario |
| `mostrar_categoria(str)` | Imprime cabecera decorativa para cada sección |
| `fecha_hoy()` | Devuelve fecha y hora actuales formateadas |

![Créditos](img/7_creditos.png)

---

<a name="gestionar"></a>
## 6. src/features/gestionar_contrasenas.py

Permite al usuario gestionar sus credenciales almacenadas localmente en la base de datos.

![Menú gestionar contraseñas](img/2gestionar_credenciales.png)

### Funcionalidades

**Nueva entrada**

Añade un nuevo sitio, usuario y contraseña a la base de datos.

![Nueva entrada](img/2_1nueva_entrada.png)

**Ver detalles de una credencial**

Muestra la información completa de una credencial guardada.

![Detalles de credencial](img/2_2detalles_credenciales.png)

![Detalles credencial (Pro)](img/2_2detalles_credenciales_pro.png)

**Modificar credencial**

Permite editar un registro existente.

![Modificar credencial](img/2_3_modificar_cred.png)

**Eliminar credencial**

Solicita confirmación antes de borrar.

![Eliminar credencial](img/2_4_eliminar_creds.png)

![Credencial eliminada](img/2_4_2_eliminadp_creds.png)

---

<a name="analizar"></a>
## 7. src/features/analizar_contrasena.py

Analiza la fortaleza de una contraseña introducida por el usuario aplicando criterios de seguridad.

![Menú análisis](img/3_analisis.png)

### Criterios evaluados

- Longitud mínima
- Uso de mayúsculas y minúsculas
- Presencia de números
- Presencia de símbolos especiales

![Análisis realizado](img/3_1_analisis_realizado.png)

![Contraseña fuerte](img/3_2_analisis_fuerte.png)

---

<a name="generar"></a>
## 8. src/features/generar_contrasena.py

Genera contraseñas aleatorias configurables y muestra el historial de las últimas generadas.

![Menú generar contraseña](img/5_generar_contrasena.png)

### Opciones de configuración

| Opción | Descripción |
|---|---|
| Longitud | Número de caracteres |
| Mayúsculas | Incluir o no |
| Minúsculas | Incluir o no |
| Números | Incluir o no |
| Símbolos | Incluir o no, con símbolo fijo opcional |

![Aplicar normas](img/5_1_aplicar_normas.png)

![Mostrar configuración actual](img/5_2_mostrar_config_actual.png)

![Restaurar configuración](img/5_3_restaurar_config.png)

![Historial de contraseñas generadas](img/5_4_historial_creds.png)

---

<a name="simular"></a>
## 9. src/features/simular_ataque.py

Simula un ataque de fuerza bruta o diccionario sobre una contraseña introducida, midiendo tiempo e intentos.

![Input simular ataque](img/4_input_simular_ataque.png)

### Información del ataque

- Contraseña analizada
- Resultado: encontrada / no encontrada
- Número de intentos realizados
- Tiempo total transcurrido

El resultado se guarda automáticamente en `historial_ataques` y se actualizan las `estadisticas_globales`.

---

<a name="red"></a>
## 10. src/features/estado_red.py

Comprueba la conectividad de red realizando un ping avanzado a distintos servidores.

![Ping avanzado](img/5_5_ping_avanzado.png)

Muestra el estado de cada host comprobado, la latencia y si hay conexión activa.

---

<a name="historial"></a>
## 11. src/features/Historial.py

Centraliza el acceso a todos los registros históricos almacenados en la base de datos.

![Menú historial](img/6_1_menu_historial.png)

### Secciones del historial

**Historial de ataques**

Muestra los últimos ataques simulados con su resultado y tiempo.

![Historial de ataques](img/6_2_historial_ataques.png)

**Estadísticas globales**

Acumulado de todos los ataques realizados durante el uso del programa.

![Estadísticas globales](img/6_3_estadisticas_globales.png)

**Últimas contraseñas generadas**

Las 5 últimas contraseñas generadas con su fecha.

![Últimas contraseñas](img/6_4_ultimas_contras.png)

**Crear backup**

Genera un archivo `.db.gz` comprimido con hash SHA-256 en la carpeta `/backups`.

![Crear backup](img/6_5_crear_bases.png)

**Restaurar backup**

Permite seleccionar y restaurar un backup previo.

![Restaurar backup](img/6_6_restaurar_bases.png)

![Backup restaurado](img/6_7_base_restaurado.png)

---

<a name="db"></a>
## 12. Base de Datos

El archivo `securepass.db` se crea automáticamente en el directorio de ejecución al iniciar el programa por primera vez. Utiliza **SQLite3** sin necesidad de ningún servidor externo.

### Diagrama de tablas

```
credenciales          historial_ataques       configuracion
─────────────         ──────────────────      ─────────────
id                    id                      id
sitio                 password_analizada      longitud
usuario               resultado               mayusculas
password              intentos                minusculas
fecha_registro        tiempo_total            numeros
                      fecha                   simbolos
                                              simbolo_fijo

historial_generadas   logs_acceso             estadisticas_globales
───────────────────   ───────────             ─────────────────────
id                    id                      id
contrasena            sesion_id               total_ataques
fecha                 evento                  ataques_exitosos
                      plataforma              tiempo_acumulado
                      fecha                   total_intentos
```

---

<a name="flujo"></a>
## 13. Flujo de Ejecución

```
main.py
  │
  ├─ inicializar_db()         ← Crea tablas si no existen
  ├─ imprimir_banner()        ← Muestra CyberCLI ASCII
  ├─ mostrar_creditos()       ← Autores
  ├─ menu_principal()         ← Opciones [0-7]
  │
  ├─[1]─ menu_gestionar()         → gestionar_contrasenas.py
  ├─[2]─ analizar_contrasena()    → analizar_contrasena.py
  ├─[3]─ simular_ataque()         → simular_ataque.py
  ├─[4]─ menu_generar_contrasena()→ generar_contrasena.py
  ├─[5]─ comprobar_red()          → estado_red.py
  ├─[6]─ mostrar_historial()      → Historial.py
  ├─[7]─ webbrowser.open()        → GitHub del proyecto
  └─[0]─ Salir
         │
         └─ registrar_log("Fin")  ← Siempre en bloque finally
```

---

> Proyecto desarrollado por **Saúl Ruiz Plaza** & **Santiago Quirós Arenas** · 2º ASIR