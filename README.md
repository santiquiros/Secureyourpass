<div align="center">

![SecureYourPass Banner](img/banner.png)

# 🛡️ SecureYourPass

**Un gestor de contraseñas pensado para quienes prefieren la terminal, pero también quieren una experiencia sencilla y clara.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/Licencia-MIT-22c55e?style=flat-square)](LICENSE)
![Platform](https://img.shields.io/badge/Plataformas-Windows%20%7C%20Linux-0ea5e9?style=flat-square)
![Interface](https://img.shields.io/badge/Interfaz-CLI-e11d48?style=flat-square)

</div>

---

## 📌 Sobre el proyecto

**SecureYourPass** nació con una idea sencilla: utilizar un gestor de contraseñas desde la terminal no debería significar aprender una colección de comandos complicados.

Por eso hemos creado una aplicación guiada mediante menús, pensada para guardar credenciales, generar contraseñas seguras y revisar posibles problemas de seguridad sin salir de la terminal.

El proyecto está desarrollado en Python y combina una interfaz accesible con funciones de cifrado, auditoría, historial y copias de seguridad.

## 🎬 Demostración

Esta demostración enseña el funcionamiento general de SecureYourPass en aproximadamente un minuto:

<p align="center">
  <img src="img/Secureyourpass.gif" width="900" alt="Demostración de SecureYourPass">
</p>

## ✨ ¿Qué puedes hacer?

- 🔐 **Guardar credenciales en una bóveda local**, protegida mediante una contraseña maestra.
- 📁 **Organizar las credenciales por carpetas** y buscarlas por página web, usuario o categoría.
- 📋 **Copiar contraseñas al portapapeles** y eliminarlas automáticamente después de 15 segundos.
- 🎲 **Generar contraseñas seguras** ajustando su longitud y los tipos de caracteres utilizados.
- 🕘 **Consultar el historial de contraseñas generadas** y utilizarlas directamente para crear nuevas credenciales.
- 🔍 **Analizar la fortaleza de una contraseña** y recibir recomendaciones fáciles de entender.
- 🌐 **Comprobar si una contraseña aparece en filtraciones conocidas** mediante Have I Been Pwned.
- 📊 **Auditar la bóveda** para localizar contraseñas débiles, repetidas o antiguas.
- 📄 **Exportar informes** en formatos `TXT`, `JSON`, `XML` y `PDF`.
- 💾 **Crear y restaurar backups cifrados** con extensión `.spbak`.

## 🛡️ Seguridad y privacidad

La bóveda se guarda en el propio equipo utilizando SQLite. Las credenciales y las contraseñas recuperables se protegen mediante **cifrado autenticado Fernet**, con una clave derivada de la contraseña maestra mediante **PBKDF2-HMAC-SHA256**.

La contraseña maestra no se almacena en texto plano y los backups también permanecen cifrados. Al consultar filtraciones, SecureYourPass utiliza el sistema de **k-anonimato** de Have I Been Pwned: la contraseña completa y su hash completo nunca se envían al servicio.

> Guarda bien tu contraseña maestra. SecureYourPass no incluye mecanismos para recuperarla.

## 🚀 Instalación

Necesitas **Python 3.8 o superior** y `pip`.

```bash
git clone https://github.com/santiquiros/SecureYourPass.git
cd SecureYourPass
python -m pip install -r requirements.txt
python -m pip install -e .
```

La última orden registra SecureYourPass como un comando del sistema. Después podrás abrirlo desde cualquier terminal escribiendo:

```bash
secureyourpass
```

En la primera ejecución, la aplicación te pedirá que crees la contraseña maestra de la bóveda. A partir de ahí, los menús te guiarán paso a paso.

## 🧰 Tecnologías utilizadas

`Python` · `SQLite` · `Cryptography` · `Fernet` · `Colorama` · `Pyperclip` · `Requests` · `ReportLab`

## 💻 Compatibilidad

SecureYourPass está preparado para ejecutarse desde terminal en:

- **Windows**
- **Linux**

## 👥 Autores

SecureYourPass ha sido desarrollado conjuntamente por:

- [Santiago Quirós Arenas](https://github.com/santiquiros)
- [Saúl Ruiz Plaza](https://github.com/saulruizplaza)

## 📄 Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Puedes consultar todos los detalles en el archivo [LICENSE](LICENSE).

---

<div align="center">

**Un proyecto creado para aprender, practicar y hacer que la seguridad en la terminal resulte más cercana.**

</div>