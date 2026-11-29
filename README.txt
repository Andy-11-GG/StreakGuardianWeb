STREAK GUARDIAN WEB - INICIO LOCAL

1. Conserva esta carpeta separada de tus archivos originales.
2. Abre PowerShell dentro de esta carpeta.
3. Instala las dependencias:
   py -m pip install -r requirements.txt
4. Inicia la página:
   py app.py
5. Abre en tu navegador:
   http://127.0.0.1:5000

La aplicación crea activity.json al guardar el primer registro.
Este prototipo guarda datos en el archivo local y NO envía mensajes de TikTok.
Para que esté disponible por Internet incluso con tu PC apagada, después
habrá que desplegarlo en un servicio de alojamiento y configurar almacenamiento
persistente. No introduzcas contraseñas de TikTok en esta aplicación.
