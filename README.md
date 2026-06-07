<div align="center">

```
███████╗███████╗ ██████╗██╗   ██╗██████╗ ███████╗██╗   ██╗ ██████╗ ██╗   ██╗██████╗  █████╗ ███████╗███████╗
██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██╔════╝╚██╗ ██╔╝██╔═══██╗██║   ██║██╔══██╗██╔══██╗██╔════╝██╔════╝
███████╗█████╗  ██║     ██║   ██║██████╔╝█████╗   ╚████╔╝ ██║   ██║██║   ██║██████╔╝███████║███████╗███████╗
╚════██║██╔══╝  ██║     ██║   ██║██╔══██╗██╔══╝    ╚██╔╝  ██║   ██║██║   ██║██╔══██╗██╔══██║╚════██║╚════██║
███████║███████╗╚██████╗╚██████╔╝██║  ██║███████╗   ██║   ╚██████╔╝╚██████╔╝██║  ██║██║  ██║███████║███████║
╚══════╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝   ╚═╝    ╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝
```

**Gestión y auditoría de contraseñas desde la terminal — facil y rápdio.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=flat-square)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-0ea5e9?style=flat-square)]()

</div>

---

## ¿Qué es SecureYourPass?

La primera línea de defensa en ciberseguridad es una contraseña robusta. Sin embargo, la mayoría de gestores de contraseñas en CLI resultan complejos para quienes no están familiarizados con su sintaxis.

**SecureYourPass** es una herramienta interactiva escrita en Python que permite a cualquier usuario,desde administradores de sistemas hasta usuarios domésticos,**analizar, auditar y gestionar sus contraseñas de forma segura**, todo desde la terminal y sin necesidad de memorizar ningún comando.


## ✨ Funcionalidades principales

###  Análisis estructural de contraseñas
Detecta debilidades en cualquier contraseña proporcionada: longitud insuficiente, ausencia de caracteres especiales, patrones predecibles, repeticiones y más.

### Recomendaciones de mejora personalizadas
Genera sugerencias concretas y accionables para reforzar cada contraseña analizada. La concienciación es la mejor prevención ante ataques cibernéticos.
 
### Simulación de ataque por fuerza bruta
Prueba la resistencia de tu contraseña contra un diccionario de **más de 20 millones de entradas** (combinación de RockYou + XATO), replicando las técnicas reales que usan los atacantes.

###  Exportación en múltiples formatos
Exporta los resultados del análisis en distintos formatos para facilitar su revisión y archivo:
- `JSON`
- `CSV`
- `TXT`
- `XML`


## 🚀 Instalación

### Requisitos previos

- Python **3**
- `pip` actualizado

### Pasos

**1. Clona el repositorio:**

```bash
git clone https://github.com/iesgrancapitan-opt-2asir/proyecto-final-saulruizplaza-1.git
cd SecureYourPass
```

**2. Instala las dependencias:**

```bash
pip install -r requirements.txt
```


---

## ▶️ Uso

Lanza la interfaz interactiva con:

```bash
python main.py
```

El programa te guiará paso a paso mediante un menú interactivo. No necesitas conocer ningún comando adicional.

```
╔══════════════════════════════════════╗
║       SECUREYOURPASS  v1.0           ║
╠══════════════════════════════════════╣
║  [1] Gestionar contraseñas           ║
║  [2] Analizar contraseña             ║
║  [3] Simular ataque de contraseñ     ║
║  [4] Generar contraseña segura       ║
║  [5] Comprobar estado de red         ║
║  [6] Historial                       ║
║  [7] Créditos                        ║
║  [0] Salir                           ║
╚══════════════════════════════════════╝
```

---


## 🛡️ Seguridad y privacidad

- **Todo el procesamiento es local.** Ninguna contraseña se envía a servidores externos.
- Las contraseñas almacenadas se cifran usando **AES-256**.
- El diccionario de ataque se usa únicamente en modo de simulación, nunca se almacena junto a las contraseñas del usuario.


## Enlaces de interes

[Documentación del proyecto ejecutado](documantacion-tecnica.md)

[Anteproyecto](Anteproyecto%20SecureYourPass.pdf)

## 📄 Licencia

Este proyecto está bajo la licencia **MIT**. Consulta el archivo [LICENSE](LICENSE) para más información.





Hecho con ❤️ para la comunidad de ciberseguridad



</div>