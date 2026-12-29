# Arquitectura y componentes

## Inicio de la aplicación

`index.html` carga `src/main.tsx`, que monta `App` en `#root`, dentro de
`StrictMode`, e importa `src/shared/styles/global.css`.

```text
main.tsx
  App
    AppProviders (QueryClientProvider)
      AppRouter (RouterProvider)
        PublicLayout → LoginPage → LoginForm
        PrivateLayout → UsersPage
```

## Organización del código

| Ruta | Responsabilidad actual |
| --- | --- |
| `src/app/App.tsx` | Compone proveedores y router. |
| `src/app/providers/AppProviders.tsx` | Crea un `QueryClient` compartido, fuera del componente, y provee su contexto. |
| `src/app/router/AppRouter.tsx` | Declara `/`, `/login` y `/users` con `createBrowserRouter`. |
| `src/app/layouts` | Estructuras pública y administrativa mediante `Outlet`. |
| `src/modules/auth/components/LoginForm.tsx` | Campos, validación manual, errores y estado de envío. |
| `src/modules/auth/pages/LoginPage.tsx` | Compone el formulario y los avisos de integración pendiente. |
| `src/modules/auth/types/auth.types.ts` | Tipo `LoginCredentials`; no representa una sesión ni un JWT. |
| `src/modules/users/UsersPage.tsx` | Vista inicial sin carga de datos. |
| `src/clients/httpClient.ts` | Instancia Axios con URL base configurable y timeout de 30 segundos. |
| `src/clients/organizationalClient.ts` | Exporta la misma instancia como `organizationalClient`. |
| `src/config/env.ts` | Lee `VITE_ORGANIZATIONAL_API_URL`. |
| `src/shared/styles/global.css` | Tipografía, tamaño mínimo, box sizing y foco global. |
| `*.module.css` de autenticación | Estilos encapsulados de página y formulario. |

`src/app/App.css` y `src/app/index.css` no se importan en el recorrido actual.
Los recursos heredados de React/Vite no implican que exista una pantalla que los use.

## Flujo del formulario

1. Los campos controlados actualizan `credentials` mediante `useState`.
2. Al enviar, `validate` produce errores por campo. El formulario utiliza
   `noValidate` y se apoya en esa validación manual.
3. Si hay errores, no llama a `onSubmit`.
4. Si los campos son válidos, activa `isSubmitting` y espera a `onSubmit`.
5. Un rechazo muestra el error genérico; `finally` restablece el estado de envío.
6. La implementación de `LoginPage` solo establece un aviso de integración pendiente.

El componente recibe `onAuxiliaryAction` para recuperar contraseña y solicitar
acceso. La página convierte esas acciones en mensajes informativos.

## Dependencias y uso real

| Dependencia | Uso actual |
| --- | --- |
| React y React DOM | Renderizado y estado de componentes. |
| React Router | Rutas y layouts. |
| TanStack Query | Proveedor configurado; no hay hooks `useQuery`/mutaciones de negocio. |
| Axios | Cliente inicializado; ninguna pantalla lo consume todavía. |
| React Hook Form | Declarado en dependencias; no se usa en los componentes actuales. |
| Zod | Declarado en dependencias; no hay esquemas activos de validación. |

## Tipado y calidad

El proyecto usa tipos de props y `LoginCredentials`. No hay tipos de respuesta de
Organización ni validación de la respuesta HTTP en ejecución. `env.ts` no verifica
que la variable de API esté definida o que sea una URL válida.

`tsconfig.app.json` habilita comprobaciones de variables/parámetros sin uso y
fallthrough en switch. No declara `strict: true`; no debe describirse como una
configuración estricta completa. `skipLibCheck` omite revisar tipos internos de
declaraciones de dependencias.

ESLint combina reglas recomendadas de JavaScript, TypeScript, React Hooks y
React Refresh, y excluye `dist`. La compilación ejecuta `tsc -b` antes de Vite.
