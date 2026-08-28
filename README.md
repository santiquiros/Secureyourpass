<div align="center">

![SecureYourPass Banner](img/WhatsApp%20Image%202026-08-27%20at%2018.50.22.jpeg)

# 🛡️ SecureYourPass

**Gestión y auditoría de contraseñas desde la terminal — fácil, rápido y seguro.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=flat-square)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-0ea5e9?style=flat-square)]()

</div>

---

## 📌 ¿Qué es SecureYourPass?

La primera línea de defensa en ciberseguridad es una contraseña robusta. Sin embargo, la mayoría de gestores de contraseñas en CLI resultan complejos para quienes no están familiarizados con su sintaxis.

**SecureYourPass** es una herramienta interactiva escrita en Python que permite a cualquier usuario —desde administradores de sistemas hasta usuarios domésticos— **analizar, auditar y gestionar sus contraseñas de forma segura**, todo desde la terminal y sin necesidad de memorizar ningún comando.

---

## 🎬 Demostración en acción

<p align="center">
  <video src="img/Secureyourpass.mp4" width="100%" autoplay loop muted playsinline></video>
</p>

---

## ✨ Funcionalidades principales

### 🔍 Análisis estructural de contraseñas
Detecta debilidades en cualquier contraseña proporcionada: longitud insuficiente, ausencia de caracteres especiales, patrones predecibles, repeticiones y más.

### 💡 Recomendaciones de mejora personalizadas
Genera sugerencias concretas y accionables para reforzar cada contraseña analizada. La concienciación es la mejor prevención ante ataques cibernéticos.

### 💥 Simulación de ataque (Have I Been Pwned / Fuerza bruta)
Prueba la resistencia de tu contraseña consultando bases de datos reales de filtraciones y simulando técnicas de fuerza bruta.

### 🔐 Bóveda de credenciales local
Almacenamiento seguro de credenciales protegido por una contraseña maestra y cifrado **AES-256**.

### 📄 Exportación en múltiples formatos
Exporta los resultados de auditoría y análisis en distintos formatos: `JSON`, `TXT`, `XML` y `PDF`.

---

## 🚀 Instalación

### Requisitos previos
- Python **3.8** o superior
- `pip` actualizado

### Pasos

**1. Clona el repositorio:**
```bash
git clone https://github.com/santiquiros/Secureyourpass
cd Secureyourpass
```

**2. Instala las dependencias:**
```bash
pip install -r requirements.txt
```

**3. Registra el comando ejecutable `secureyourpass`:**
```bash
pip install -e .
```

> **Nota:** El paso 3 registra el comando `secureyourpass` en tu sistema para que puedas lanzar la herramienta desde cualquier terminal sin necesidad de estar situado dentro de la carpeta del proyecto.

---

## ▶️ Uso

Lanza la interfaz interactiva desde cualquier terminal con el comando:

```bash
secureyourpass
```

El programa te guiará paso a paso mediante un menú interactivo:

```
╔══════════════════════════════════════╗
║       SECUREYOURPASS  v1.0           ║
╠══════════════════════════════════════╣
║  [1] Gestionar contraseñas           ║
║  [2] Analizar contraseña             ║
║  [3] Simular ataque de contraseña    ║
║  [4] Generar contraseña segura       ║
║  [5] Comprobar estado de red         ║
║  [6] Historial                       ║
║  [7] Créditos                        ║
║  [0] Salir                           ║
╚══════════════════════════════════════╝
```

---

## 🛡️ Seguridad y privacidad

- **Todo el procesamiento es local.** Ninguna contraseña o credencial almacenada se envía a servidores externos.
- Las contraseñas en la bóveda se cifran usando **AES-256**.
- La contraseña maestra nunca se almacena en texto plano.

---

## 📄 Licencia

Este proyecto está bajo la licencia **MIT**. Consulta el archivo [LICENSE](LICENSE) para más información.

<div align="center">

Hecho con ❤️ para la comunidad de ciberseguridad

</div>
