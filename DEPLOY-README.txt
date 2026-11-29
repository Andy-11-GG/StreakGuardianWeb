STREAK GUARDIAN - VERSION PARA PRUEBA WEB EN RENDER

Archivos:
- app.py
- requirements.txt
- Procfile
- render.yaml
- templates/
- static/

Publicación:
1. Sube el contenido de esta carpeta a un repositorio GitHub.
2. En Render crea New > Web Service y conecta ese repositorio.
3. Build Command: pip install -r requirements.txt
4. Start Command: gunicorn app:app
5. Selecciona Free para una prueba.

IMPORTANTE:
Esta versión sirve para comprobar la página desde el celular. Aún guarda los registros
como archivo local activity.json. En Render Free, el sistema de archivos es temporal:
los registros pueden perderse cuando el servicio se reinicia, duerme o se vuelve a publicar.
No uses esta versión para guardar registros importantes hasta conectar una base de datos
persistente. La app NO envía mensajes de TikTok ni verifica la racha directamente.
