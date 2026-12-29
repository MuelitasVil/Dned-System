# Organizacional Front

> **Estado del código:** consulta [docs/README.md](docs/README.md) para el alcance
> implementado, [arquitectura](docs/architecture.md) y
> [configuración/despliegue](docs/configuration.md). Las propuestas de este README
> incluyen funciones futuras; el login y la vista de usuarios aún no consumen la API.

Frontend administrativo para el sistema Organizacional.

Este proyecto está pensado como una aplicación interna para consultar usuarios institucionales, aplicar filtros, visualizar información en tablas dinámicas y ejecutar procesos masivos mediante jobs asíncronos gestionados desde el backend Organizacional.

---

## Arquitectura general

El frontend debe comunicarse únicamente con el servicio **Organizacional**.

```txt
Frontend -> Organizacional -> WorkspaceManager
```

El frontend no debe consumir directamente el servicio **WorkspaceManager**.

La comunicación con WorkspaceManager debe ser gestionada por Organizacional, especialmente para procesos pesados como:

- Sincronización de usuarios.
- Creación o actualización de grupos.
- Asignación de licencias.
- Procesos masivos sobre Google Workspace o Microsoft 365.
- Consulta de estados de jobs.

---

## Tecnologías utilizadas

Actualmente el proyecto usa:

- **React**: librería principal para construir la interfaz.
- **TypeScript**: tipado estático para mejorar mantenibilidad y reducir errores.
- **Vite**: herramienta de desarrollo y construcción del proyecto.
- **ESLint**: análisis estático para mantener calidad y consistencia en el código.
- **npm**: gestor de paquetes usado para instalar dependencias y ejecutar scripts.

Tecnologías recomendadas para integrar durante el desarrollo del proyecto:

- **React Router**: manejo de rutas internas.
- **TanStack Query**: manejo de consultas, caché, estados de carga, errores y polling.
- **Axios**: cliente HTTP para comunicarse con Organizacional.
- **React Hook Form**: manejo eficiente de formularios.
- **Zod**: validación de esquemas y formularios.
- **AG Grid** o **MUI X Data Grid**: tablas dinámicas con filtros, paginación y ordenamiento.
- **Material UI** o **Tailwind + shadcn/ui**: sistema visual y componentes de interfaz.

---

## Requisitos previos

Antes de ejecutar el proyecto, asegúrate de tener instalado:

- Node.js LTS.
- npm.

Puedes verificar la instalación con:

```bash
node -v
npm -v
```

---

## Instalación del proyecto

Clona el repositorio o entra a la carpeta del proyecto:

```bash
cd organizacional-front
```

Instala las dependencias:

```bash
npm install
```

---

## Ejecutar en modo desarrollo

Para iniciar el servidor de desarrollo:

```bash
npm run dev
```

Normalmente Vite levantará la aplicación en:

```txt
http://localhost:5173/
```

En Windows, si PowerShell bloquea la ejecución de scripts, puedes usar:

```bash
npm.cmd run dev
```

---

## Construir para producción

Para generar la versión optimizada del frontend:

```bash
npm run build
```

Esto crea una carpeta:

```txt
dist/
```

La carpeta `dist` contiene los archivos listos para desplegar en producción.

---

## Probar localmente la versión de producción

Después de ejecutar el build, puedes probar localmente la versión productiva con:

```bash
npm run preview
```

Esto sirve para revisar cómo se comportará la aplicación ya compilada.

---

## Scripts principales

En el archivo `package.json` se encuentran los scripts principales del proyecto.

```bash
npm run dev
```

Ejecuta el proyecto en modo desarrollo.

```bash
npm run build
```

Construye el proyecto para producción.

```bash
npm run preview
```

Sirve localmente el build de producción.

```bash
npm run lint
```

Ejecuta ESLint para revisar la calidad del código.

---

## Estructura recomendada del proyecto

La estructura base propuesta para el proyecto es:

```txt
src/
├── app/
├── config/
├── clients/
├── shared/
├── modules/
└── main.tsx
```

---

## Descripción de carpetas

### `app/`

Contiene la configuración principal de la aplicación.

Aquí deberían ir:

- Rutas.
- Providers.
- Layouts.
- Componente raíz `App.tsx`.

Ejemplo:

```txt
app/
├── router/
├── providers/
├── layouts/
└── App.tsx
```

---

### `config/`

Contiene configuración global del proyecto.

Ejemplos:

- Variables de entorno.
- Constantes globales.
- Configuración de permisos.
- Configuración de rutas.

---

### `clients/`

Contiene la configuración base para comunicarse con el backend.

En este proyecto solo debe existir comunicación directa con Organizacional.

Ejemplo:

```txt
clients/
├── httpClient.ts
└── organizationalClient.ts
```

No debería existir un cliente directo hacia WorkspaceManager en el frontend.

---

### `shared/`

Contiene elementos reutilizables en varios módulos.

Ejemplos:

- Componentes genéricos.
- Hooks reutilizables.
- Utilidades.
- Tipos globales.
- Estilos globales.

Ejemplo:

```txt
shared/
├── components/
├── hooks/
├── utils/
├── types/
└── styles/
```

---

### `modules/`

Contiene los dominios funcionales del sistema.

Ejemplos:

```txt
modules/
├── auth/
├── users/
├── organizations/
├── reports/
└── jobs/
```

Cada módulo puede tener sus propias páginas, componentes, hooks, tipos, servicios y llamadas al backend.

Ejemplo:

```txt
modules/users/
├── pages/
├── components/
├── api/
├── hooks/
├── services/
├── schemas/
├── types/
└── mappers/
```

---

## Variables de entorno

Para configurar la URL del backend Organizacional, se recomienda crear un archivo `.env` en la raíz del proyecto.

Ejemplo:

```env
VITE_ORGANIZATIONAL_API_URL=http://localhost:8080
```

En Vite, las variables de entorno expuestas al frontend deben iniciar con:

```txt
VITE_
```

Ejemplo de uso:

```ts
const apiUrl = import.meta.env.VITE_ORGANIZATIONAL_API_URL;
```

---

## Consideraciones sobre datos masivos

El frontend puede llegar a consultar hasta aproximadamente 60.000 usuarios.

Por eso, no se debe cargar toda la información en el navegador en una sola petición.

La aplicación debe trabajar con:

- Paginación server-side.
- Filtros server-side.
- Ordenamiento server-side.
- Selección masiva por criterio.
- Jobs asíncronos para procesos pesados.

Ejemplo de consulta recomendada:

```json
{
  "filters": {
    "userType": "STUDENT",
    "organizationId": "FAC_001",
    "periodId": "2026-1",
    "status": "ACTIVE"
  },
  "pagination": {
    "page": 0,
    "pageSize": 100
  },
  "sorting": {
    "field": "lastName",
    "direction": "asc"
  }
}
```

---

## Consideraciones sobre acciones masivas

Para procesos masivos, el frontend no debe enviar miles de usuarios en una sola solicitud.

En lugar de enviar todos los IDs, debe enviar el criterio de selección.

Ejemplo:

```json
{
  "processType": "SYNC_GOOGLE_GROUPS",
  "selectionMode": "FILTER_CRITERIA",
  "filters": {
    "userType": "STUDENT",
    "organizationId": "FAC_001",
    "periodId": "2026-1",
    "status": "ACTIVE"
  }
}
```

Luego Organizacional crea el job y WorkspaceManager ejecuta el proceso por lotes.

---

## Flujo recomendado para jobs

```txt
1. El usuario aplica filtros.
2. El frontend consulta Organizacional.
3. Organizacional retorna una página de resultados.
4. El usuario ejecuta una acción masiva.
5. El frontend envía el criterio de selección a Organizacional.
6. Organizacional crea un job.
7. WorkspaceManager procesa el job por lotes.
8. El frontend consulta el estado del job a través de Organizacional.
9. La interfaz muestra el avance, resultado final, errores u omitidos.
```

---

## Notas para desarrollo

- Mantener el frontend separado de WorkspaceManager.
- Evitar cargar grandes volúmenes de datos en memoria.
- Usar componentes reutilizables en `shared`.
- Usar módulos para lógica específica de negocio.
- Mantener `App.tsx` limpio.
- Mantener `main.tsx` solo como punto de entrada técnico.
- Centralizar la comunicación HTTP en `clients`.
- Evitar mezclar componentes genéricos con componentes específicos de usuarios, reportes o jobs.

---

## Estado inicial del proyecto

Este proyecto fue creado con Vite usando la plantilla:

```txt
React + TypeScript
```

Comando base usado para generar el proyecto:

```bash
npm create vite@latest organizacional-front -- --template react-ts
```

En Windows, si PowerShell presenta restricciones, se puede usar:

```bash
npm.cmd create vite@latest organizacional-front -- --template react-ts
```
