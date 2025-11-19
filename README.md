# Vue 3 + TypeScript + Vite

This template should help get you started developing with Vue 3 and TypeScript in Vite. The template uses Vue 3 `<script setup>` SFCs, check out the [script setup docs](https://v3.vuejs.org/api/sfc-script-setup.html#sfc-script-setup) to learn more.

Learn more about the recommended Project Setup and IDE Support in the [Vue Docs TypeScript Guide](https://vuejs.org/guide/typescript/overview.html#project-setup).

##

**DJANGO API**

## Requisitos

Asegúrate de tener instaladas las siguientes herramientas en tu máquina antes de comenzar:

- **Docker**
- **Node.js y npm**

# Inicialización del proyecto

1. En la carpeta raíz del proyecto, inicia los contenedores con:
   
   ```sh
   docker compose up -d
   ```
   Esto inicializa el backend y la base de datos MySQL.

   > Si el backend da error o no inicializa correctamente, reinicia la imagen desde la interfaz de Docker Desktop.

2. Para crear un superusuario de Django:
   
   - Ejecuta:
     ```sh
     docker ps
     ```
     para ver los contenedores en ejecución.
   - Copia el `NAME` del contenedor correspondiente al backend.
   - Accede al contenedor con:
     ```sh
     docker exec -it <nombre_del_contenedor_backend> sh
     ```
   - Dentro del contenedor, ejecuta:
     ```sh
     python manage.py createsuperuser
     ```
   - Configura el superusuario siguiendo los pasos que solicita el asistente.

3. Para iniciar el frontend, en la carpeta raíz del proyecto ejecuta:
   ```sh
   npm i
   npm run dev
   ```

# Acceso a la aplicación

- Accede al panel de administración de Django en: [http://localhost:8000/admin](http://localhost:8s000/admin)
- Accede a la documentación de la API en: [http://localhost:8000/docs](http://localhost:8000/docs)
