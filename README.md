# WiFi Device Manager

Sistema de administración de dispositivos autorizados
mediante una red Wi-Fi.

## Instalación

1. Instalar Python 3.
2. Instalar dependencias:

   pip install -r requirements.txt

3. Configurar las variables de entorno:

   ENROLLMENT_KEY
   ADMIN_KEY

4. Iniciar el servidor:

   python app.py

5. Instalar y ejecutar agent.py en cada dispositivo
   que haya autorizado su registro.

## Seguridad

- Registro autorizado.
- Identificación individual.
- Tokens de acceso.
- Estado de conexión.
