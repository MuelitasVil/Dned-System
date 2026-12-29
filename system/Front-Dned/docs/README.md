# Front-Dned: estado y funcionalidades

Este directorio documenta la implementación presente en el repositorio. El README
principal también contiene propuestas de evolución que aún no están implementadas.

- [Arquitectura y componentes](architecture.md)
- [Configuración, API y despliegue](configuration.md)

## Alcance actual

Front-Dned es una SPA administrativa construida con React, TypeScript y Vite.
Su integración prevista es navegador → Organización → GAM. Actualmente no hay
peticiones de negocio implementadas desde las pantallas hacia esos servicios.

| Función | Comportamiento actual |
| --- | --- |
| Inicio de sesión | Formulario con validación local; no verifica credenciales en el backend. |
| Correo | Obligatorio; comprueba un formato básico y elimina espacios exteriores al enviar. |
| Contraseña | Obligatoria y de al menos seis caracteres; permite mostrarla u ocultarla. |
| Estado de envío | Desactiva controles y muestra indicador mientras se resuelve `onSubmit`. |
| Error de envío | Si `onSubmit` rechaza, muestra un mensaje genérico sin detalles internos. |
| Recordarme | Guarda un booleano en el estado del formulario; no persiste una sesión. |
| Recuperar contraseña | Muestra un aviso de funcionalidad pendiente. |
| Solicitar acceso | Muestra un aviso de funcionalidad pendiente. |
| Usuarios | Página con título y texto; sin tabla, búsqueda, filtros o consulta HTTP. |
| Navegación | React Router conecta login y usuarios mediante layouts. |
| Sesión | No hay almacenamiento de token, contexto de sesión, cierre de sesión o renovación. |
| Operaciones GAM y jobs | No tienen pantallas ni llamadas de API en el frontend. |

## Rutas

| URL | Componente | Layout | Acceso efectivo |
| --- | --- | --- | --- |
| `/` | `LoginPage` | `PublicLayout` | Público. |
| `/login` | `LoginPage` | `PublicLayout` | Público. |
| `/users` | `UsersPage` | `PrivateLayout` | Accesible sin comprobar sesión. |

`PrivateLayout` es el nombre de una estructura visual: incluye encabezado,
enlace a Usuarios y `Outlet`. No contiene redirecciones ni validación de acceso.
No hay una ruta explícita para páginas no encontradas o un error de navegación
personalizado. El login no redirige a `/users` tras enviar el formulario.

## Datos capturados y mostrados

`LoginCredentials` define `email: string`, `password: string` y `remember: boolean`.
Estos datos viven en memoria en `LoginForm`. `LoginPage.handleLogin` recibe el
formulario y muestra un aviso; no envía credenciales ni crea una sesión.
`UsersPage` no recibe ni representa registros institucionales.

## Accesibilidad y presentación

El formulario tiene etiquetas vinculadas a los inputs, autocompletado, indicadores
`aria-invalid`, referencias a los errores, botón de visibilidad con `aria-pressed`,
mensajes de estado y estilos de foco. Los módulos CSS incluyen ajustes para
pantallas pequeñas y reducción de movimiento. Esto describe el código; no es una
auditoría de accesibilidad en navegador.

El documento HTML declara `lang="en"`, aunque la interfaz está en español.
Corresponde ajustarlo al idioma de la aplicación al continuar su desarrollo.

## Pendientes observados

1. Implementar el contrato de autenticación de Organización y la gestión de sesión.
2. Definir el comportamiento de las rutas que requieren sesión y de la expiración.
3. Añadir funciones HTTP, DTOs y consultas para cargar usuarios.
4. Resolver la variable de API del build Docker descrita en configuración.
5. Incorporar vistas y contratos para GAM y seguimiento de jobs cuando se requieran.
6. Completar rutas de error y los flujos de recuperación de contraseña y acceso.

No se encontraron scripts de pruebas en `package.json`. Lint y compilación no
demuestran que la autenticación o la integración con el backend funcionen.
