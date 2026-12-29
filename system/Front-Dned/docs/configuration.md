# Configuración, API y despliegue

## Desarrollo local

Desde `system/Front-Dned`:

```bash
npm ci
npm run dev
```

`npm ci` utiliza `package-lock.json`. El Dockerfile usa Node 24 como referencia
de entorno. No hay un campo `engines` que declare una versión mínima en el paquete.

| Comando | Acción |
| --- | --- |
| `npm run dev` | Inicia Vite en desarrollo. Consultar en la consola la URL asignada. |
| `npm run lint` | Ejecuta ESLint. |
| `npm run build` | Comprueba tipos con TypeScript y genera `dist` con Vite. |
| `npm run preview` | Sirve localmente el resultado compilado para inspección. |

`vite.config.ts` configura el plugin React. No define proxy de API, puerto fijo
ni alias de importación. Al usar orígenes distintos, Organización debe permitir
el origen del navegador mediante la configuración CORS correspondiente.

## Variable de API

El código lee exclusivamente:

```dotenv
VITE_ORGANIZATIONAL_API_URL=http://localhost:8000
```

Este valor es un ejemplo para desarrollo. Debe ser una dirección de Organización
accesible desde el navegador del operador. Un nombre de servicio Docker como
`backend-organization` normalmente solo se resuelve dentro de la red de contenedores.

La configuración pasa por `src/config/env.ts` hasta Axios, con timeout de 30000 ms.
`organizationalClient` es un alias de `httpClient`; no añade rutas ni validación.
No existen interceptores para Bearer, renovación, errores de autorización o reintentos.

Las variables `VITE_*` se incorporan al JavaScript durante la compilación y son
públicas para el navegador. Modificar variables del contenedor Nginx después del
build no modifica el bundle. Actualmente no existe configuración dinámica al iniciar.

## Diferencia observada en Docker

| Capa | Variable |
| --- | --- |
| Código TypeScript | `VITE_ORGANIZATIONAL_API_URL` |
| Argumento y `ENV` del Dockerfile | `VITE_API_URL` |
| Argumento de build de Compose raíz | `VITE_API_URL=http://localhost:8000` |

Estos nombres no coinciden. El Dockerfile copia archivos de configuración, `src`
y `public`, pero no el `.env` del frontend. Por ello, su configuración actual no
proporciona la variable esperada por el código. Es necesario alinear los nombres
antes de usar ese build para consumir la API. Este documento registra el problema;
la documentación no modifica el Dockerfile ni Compose.

Existe un `.env` del frontend versionado con una URL de ejemplo. No debe asumirse
que esa dirección es el backend desplegado; revisar la configuración de cada entorno.

## Imagen y servidor web

El contexto correcto de construcción es `system/Front-Dned`. Desde la raíz del
monorepositorio, Compose usa ese contexto y el Dockerfile del módulo.

La etapa Node instala dependencias con `npm ci --include=dev` y compila. La etapa
final Nginx sirve `dist` en el puerto 80. Compose publica el frontend en el puerto
3000 del host. Los comentarios iniciales del Dockerfile mencionan una subcarpeta
`organizacional-front` que no corresponde a la ubicación real del módulo.

Nginx tiene fallback a `index.html` para rutas SPA como `/users`, exige que existan
los archivos bajo `/assets/` y marca `index.html` con `Cache-Control: no-cache`.
No configura un proxy hacia Organización: las solicitudes Axios van a la URL
incorporada en el bundle.

## Diagnóstico de integración pendiente

Si el formulario muestra «Formulario validado», no ha autenticado contra el backend:
ese mensaje es la implementación actual de `LoginPage`. Si `/users` se abre sin
iniciar sesión, coincide con el layout existente. Si no hay solicitudes en la pestaña
Network del navegador al abrir esas pantallas, también coincide con el código actual.

Antes de probar autenticación real faltan: función HTTP de login, contrato de respuesta,
gestión de sesión, política para adjuntar credenciales y flujo para expiración/cierre.
Los métodos y nombres de campos deben obtenerse de Organización al implementar esa
integración; no existe todavía un contrato de login en el frontend.
