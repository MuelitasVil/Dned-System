# Contratos de la integración GAM

Organización expone `/gam/*` y llama a GAM por HTTP usando
`WORKSPACE_MANAGER_URL`. Los DTOs locales de `app/domain/dtos/gam` permiten
validar entradas, deserializar las respuestas de GAM y publicar sus esquemas en
OpenAPI. No hay imports de código desde el repositorio de GAM: ambos servicios
pueden construirse y desplegarse por separado.

| Operación de Organización | Entrada | Salida |
| --- | --- | --- |
| GET `/gam/users/{email}` | `quick` | `GamUserDto` |
| PATCH `/gam/users/{email}` | `GamUserUpdateDto`, `preview` | `GamUserDto` |
| PATCH `/gam/users/{email}/ou` | `GamUserOuUpdateDto`, `preview` | `GamUserDto` |
| PATCH `/gam/users/{email}/groups` | `GamUserGroupsUpdateDto` | `GamUserDto` |
| POST `/gam/users/{email}/licenses` | `GamUserLicensesUpdateDto` | `GamUserDto` |
| POST `/gam/users/{email}/quota` | — | `GamUserQuotaDto` |
| POST `/gam/users/{email}/suspend` y `/activate` | `GamUserSuspendDto` | `GamUserDto` |
| Crear/eliminar grupo y agregar miembro/propietario | Parámetros existentes | `GamGroupOperationResponse` |
| POST `/gam/groups/update-all-units-by-headquarters` | `UpdateUnitsByHeadquarters` | `GamUpdateUnitsResponse` |
| POST `/gam/jobs/` | `JobCreateRequest` | `JobResponse` |
| GET `/gam/jobs/{job_id}` | — | `JobStatusResponse` |
| POST `/gam/exports/headquarters/{cod_headquarters}/{cod_period}` | — | `GamExportResponse` |

`GamUserDto` contiene settings, grupos y licencias. `settings.languages`
acepta un texto, una lista de objetos con valores string o null; la lista
conserva `languageCode`, `customLanguage` y `preference` cuando estén presentes.
El DTO de actualización conserva el contrato de entrada existente de GAM.

Los cuerpos enviados a GAM omiten campos no proporcionados y valores null,
y conservan campos dinámicos en los DTOs que los admiten. La autorización
Bearer recibida se reenvía a GAM.

El cliente devuelve instancias Pydantic para respuestas exitosas. Las rutas
actuales publican HTTP 200. Una entrada inválida produce 422 en Organización;
un JSON exitoso de GAM incompatible con el DTO produce 502; un timeout produce
504; un error de transporte produce 502. Los errores HTTP de GAM conservan su
estado y `detail`, además de `WWW-Authenticate` y `Retry-After` si existen.

Grupos y exportaciones no tienen DTOs de salida dedicados en GAM: los contratos
locales se basan en sus controladores y servicios. Se conserva el nombre JSON
`cant of updaated units` mediante un alias de `updated_units`. La exportación
conserva su arreglo de tres posiciones: correos de sede, correos por escuela y
correos por unidad.

Al modificar contratos en GAM, actualizar sus copias en Organización. El router
preexistente `/workspace-jobs` conserva su implementación independiente; estos
contratos corresponden a las rutas `/gam/*`.

Las pruebas `app/test/test_gam_contracts.py` usan transporte HTTP simulado y
no necesitan base de datos, credenciales reales ni una instalación de GAM.
