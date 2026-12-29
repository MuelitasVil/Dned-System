# Revisión de contratos de los backends

Se revisaron las llamadas `await`, las firmas de funciones importadas, las
anotaciones de retorno y los DTOs de la integración GAM/Organización. También
se analizó la sintaxis de 60 módulos Python de GAM y 160 de Organización.
La revisión de llamadas se hizo mediante AST y lectura del código; no equivale
a ejecutar un verificador completo como mypy o pyright sobre ambos proyectos.

## Correcciones

- El diagnóstico de GAM esperaba con `await` un bool síncrono. La ruta ahora es
  síncrona y FastAPI ejecuta la llamada CLI en su pool de threads.
- Las rutas de usuarios y las operaciones síncronas de grupos también usan
  funciones síncronas para evitar bloquear el event loop con subprocess.
- La ruta de propietarios pasaba tres argumentos a un servicio de dos. Ahora
  respeta su firma; ese servicio asigna el rol OWNER.
- Las funciones de exportación y actualización de unidades declaraban retorno
  None aunque devuelven colecciones/diccionarios. Se corrigieron sus anotaciones.
- La exportación inicializa los diccionarios antes de los bucles y conserva las
  unidades de todas las sedes, incluido el caso sin resultados.
- Los wrappers de cuotas declaran GamUserQuotaDto, que es su retorno real.
- Los argumentos add/remove opcionales declaran Optional[List[str]].
- Los DTOs GAM de ambos proyectos usan ConfigDict en lugar de class Config y
  orm_mode. Se conservan los campos extra donde ya se admitían.
- org_unit es obligatorio en los DTOs de actualización de OU de ambos servicios;
  un cuerpo sin esa propiedad produce 422 antes de construir el comando CLI.
- El DTO de actualización de usuario acepta languages como texto o lista de
  objetos, igual que el DTO de lectura.

## Validación ejecutada

- GAM: 42 pruebas del parser y regresiones de controladores.
- Organización: 22 pruebas del contrato HTTP con transporte simulado.
- git diff --check y análisis de sintaxis Python.

Las regresiones incluyen el bool síncrono del diagnóstico, errores de CLI,
argumentos del servicio de propietarios, exportación sin sedes, listas de
idiomas, DTOs de salida, Bearer, errores upstream y esquemas OpenAPI.

Las pruebas se ejecutaron con Python 3.14 y Pydantic 2.12.5 en un entorno
temporal. Pydantic 2.11.7, fijado en requirements, no se puede instalar en ese
Python con su pydantic-core original. No se cambiaron las dependencias.

No se ejecutó la suite completa que necesita bases de datos y otras dependencias,
ni operaciones reales de GAM. La configuración y los datos del servidor requieren
validación después de desplegar. Este informe no certifica ausencia de errores
de tipos en todos los caminos posibles del sistema.
