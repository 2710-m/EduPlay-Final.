# EduPlay Final

Plataforma educativa web para estudiantes de preparatoria, creada con Flask, SQLite, HTML, CSS y JavaScript.

## Incluye
- Registro, inicio y cierre de sesión con contraseñas cifradas.
- Perfil editable y foto de usuario (PNG, JPG, JPEG o WEBP; máximo 3 MB).
- Panel con XP, rangos, promedio, estadísticas y actividad reciente.
- Dos cuestionarios de 20 preguntas: Matemáticas y Lenguaje y Español.
- Preguntas mezcladas en cada intento, cuatro opciones y calificación automática.
- Retroalimentación por pregunta e historial de resultados.
- Biblioteca de lecturas con narración usando la voz del navegador.
- Controles de reproducción/pausa y velocidad, más ejercicio de comprensión.
- Rangos, logros y recompensas con control para evitar reclamar el mismo logro dos veces.

## Requisitos
Python 3.10 o superior.

## Ejecutar en Windows
1. Descomprime el proyecto.
2. Abre una terminal dentro de la carpeta `EDUPLAY_FINAL`.
3. Crea un entorno virtual:
   `python -m venv venv`
4. Actívalo:
   `venv\\Scripts\\activate`
5. Instala dependencias:
   `pip install -r requirements.txt`
6. Ejecuta:
   `python app.py`
7. Abre `http://127.0.0.1:5000` en tu navegador.

La base de datos se crea automáticamente en `database/eduplay.db`.

## Publicar en Render
- Sube el contenido de esta carpeta a un repositorio de GitHub.
- En Render crea un servicio **Web Service** conectado al repositorio.
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`
- Añade una variable de entorno `SECRET_KEY` con una cadena larga y aleatoria.
- Para conservar la base de datos y fotos entre despliegues, configura un disco persistente en Render y adapta `DB_PATH` y `UPLOAD_DIR` a su ruta de montaje. Sin disco persistente, los archivos locales pueden perderse al redeploy o reiniciar.

## Notas importantes
- El audio usa Speech Synthesis del navegador; las voces disponibles dependen del dispositivo y navegador.
- El avance se guarda en SQLite. Antes de producción, configura almacenamiento persistente y copias de seguridad.
- Este proyecto es una primera versión funcional para que puedas personalizar contenido, colores, imágenes y nuevas funciones.
- Cambia siempre `SECRET_KEY` antes de publicar.
