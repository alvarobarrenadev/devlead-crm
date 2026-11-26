# DevLead CRM

DevLead CRM es una aplicación web de gestión comercial especializada en agencias de desarrollo web, software y servicios digitales. Su objetivo es centralizar la gestión de clientes, empresas, oportunidades comerciales e interacciones, facilitando el seguimiento de las relaciones comerciales y el análisis del rendimiento de la agencia.

El proyecto se desarrolla como parte del Máster en Desarrollo Full Stack de Conquer Blocks, aplicando buenas prácticas de arquitectura de software, seguridad, diseño de interfaces y desarrollo basado en especificaciones (Spec-Driven Development).

## Características principales

- **Dashboard:** visión general de la actividad comercial, indicadores de rendimiento, oportunidades activas y próximos seguimientos.
- **Gestión de clientes:** creación, consulta, edición, eliminación, búsqueda, filtrado y asignación de clientes a comerciales.
- **Gestión de empresas:** administración de empresas y consulta de sus contactos asociados.
- **Pipeline comercial:** tablero Kanban para visualizar y gestionar las oportunidades comerciales durante las distintas etapas del proceso de venta.
- **Historial de interacciones:** registro de llamadas, correos electrónicos, reuniones, videollamadas y notas internas.
- **Seguimientos comerciales:** programación, reprogramación, finalización y cancelación de próximos contactos.
- **Estadísticas:** análisis del rendimiento comercial mediante indicadores, gráficos y filtros temporales.
- **Exportación de datos:** descarga de clientes en formato CSV.
- **Gestión de usuarios:** administración del equipo comercial, asignación de clientes y control de acceso basado en roles.
- **Diseño responsive:** interfaz adaptable a ordenadores, tablets y dispositivos móviles.

## Tecnologías

### Backend

- Python
- Django
- Django ORM
- Django Auth
- Django Forms
- Django Templates

### Frontend

- HTML5
- CSS nativo
- Vanilla JavaScript
- Chart.js
- Lucide Icons

### Base de datos

- SQLite para el entorno de desarrollo.
- PostgreSQL en producción (Render).

### Calidad y herramientas de desarrollo

- Django TestCase
- Playwright
- Ruff
- Git
- GitHub

El frontend utiliza CSS nativo y JavaScript sin frameworks, preprocesadores ni procesos de compilación, reduciendo las dependencias y simplificando el mantenimiento del proyecto.

## Arquitectura

DevLead CRM sigue una arquitectura monolítica modular basada en Django. Cada módulo tiene una responsabilidad específica, permitiendo mantener una separación clara entre los diferentes dominios funcionales de la aplicación.

| Módulo | Responsabilidad |
|---|---|
| `core` | Componentes y funcionalidades compartidas |
| `accounts` | Autenticación, usuarios y equipo comercial |
| `companies` | Gestión de empresas |
| `clients` | Gestión de clientes y pipeline comercial |
| `interactions` | Historial de interacciones |
| `followups` | Seguimientos comerciales |
| `dashboard` | Indicadores y estadísticas |

La aplicación utiliza renderizado en servidor mediante Django Templates, gestión de datos mediante Django ORM e interactividad mediante JavaScript nativo.

## Modelo de datos

El sistema se estructura alrededor de cinco entidades principales:

| Entidad | Descripción |
|---|---|
| `User` | Usuarios, administradores y comerciales del sistema |
| `Company` | Empresas vinculadas a los clientes |
| `Client` | Contactos y oportunidades comerciales |
| `Interaction` | Historial de comunicaciones y actividades comerciales |
| `FollowUp` | Seguimientos comerciales programados |

Cada cliente está asignado a un comercial, puede pertenecer a una empresa y dispone de su propio historial de interacciones y seguimientos.

## Pipeline comercial

El ciclo de vida de las oportunidades comerciales se organiza en seis estados:

1. Nuevo contacto.
2. Contactado.
3. En negociación.
4. Propuesta enviada.
5. Ganado.
6. Perdido.

Esta estructura permite visualizar el progreso de las oportunidades, identificar posibles ventas y conocer el valor económico estimado de la cartera comercial.

## Roles y permisos

### Administrador

Dispone de acceso global a los clientes, empresas, interacciones, seguimientos y estadísticas de la agencia. También puede gestionar el equipo comercial y asignar clientes a los distintos comerciales.

### Comercial

Dispone de acceso a su propia cartera de clientes, sus interacciones, seguimientos y oportunidades comerciales, así como a las estadísticas correspondientes a su actividad.

El sistema aplica controles de autorización en el servidor para garantizar el aislamiento de los datos entre comerciales.

## Seguridad

La arquitectura incorpora medidas de seguridad orientadas a proteger la información y garantizar la integridad de los datos:

- Autenticación basada en sesiones.
- Control de acceso basado en roles.
- Autorización a nivel de objeto.
- Protección frente a CSRF.
- Prevención de XSS y SQL Injection.
- Validación de datos en el servidor.
- Almacenamiento seguro de contraseñas.
- Protección frente a CSV Injection.
- Gestión de secretos mediante variables de entorno.
- Restricciones de integridad en la base de datos.
- Operaciones transaccionales.

## Diseño e interfaz

La interfaz de DevLead CRM está inspirada en productos SaaS modernos como Attio, Linear y Pipedrive, priorizando la claridad visual, la productividad y la facilidad de uso.

El sistema de diseño cuenta con una identidad visual propia, componentes reutilizables, variables CSS nativas, una paleta cromática consistente e interfaces adaptadas a diferentes tamaños de pantalla.

El sistema de diseño está documentado en `docs/design-system.md`.

## Metodología de desarrollo

El proyecto sigue la metodología **Spec-Driven Development (SDD)**, en la que los requisitos funcionales, las reglas de negocio, la arquitectura y los criterios de aceptación se definen antes de comenzar la implementación.

El desarrollo se organiza en once especificaciones funcionales, cada una compuesta por tres documentos:

- `spec.md`: requisitos funcionales y criterios de aceptación.
- `plan.md`: planificación técnica de la implementación.
- `tasks.md`: tareas de desarrollo verificables.

Esta metodología se complementa con Test-Driven Development (TDD) en las funcionalidades críticas, especialmente en la autorización, las reglas de negocio y la integridad de los datos.

## Documentación

El proyecto dispone de documentación funcional y técnica organizada en los siguientes directorios:

| Directorio | Contenido |
|---|---|
| `docs/` | Arquitectura, producto, modelos de datos, reglas de negocio, seguridad y sistema de diseño |
| `specs/` | Especificaciones funcionales, planes técnicos y tareas de implementación |

## Estado del proyecto

Versión 1.0 completa para entrega local. Las 11 especificaciones están implementadas y verificadas con pruebas automatizadas (unitarias, de integración y end-to-end con Playwright). La aplicación está preparada para desplegarse en Render con PostgreSQL, Gunicorn y WhiteNoise.

## Autor

**Álvaro Barrena Revilla**

Desarrollador web.

- Portfolio: [alvarobarrena.com](https://www.alvarobarrena.com/)
- GitHub: [@alvarobarrenadev](https://github.com/alvarobarrenadev)
## Instalación y ejecución

Requisitos: Python 3.12 o superior (verificado con 3.13.0). No hace falta Node ni ningún paso de compilación del frontend.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt          # o requirements-dev.txt para lint y pruebas
cp .env.example .env                     # y sustituye DJANGO_SECRET_KEY por una clave propia
python manage.py migrate
DEVLEAD_DEMO_PASSWORD='Demo-Local-2026!' python manage.py seed_demo   # opcional, solo en local
python manage.py runserver
```

La clave se puede generar con `python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"`.

`seed_demo` carga 4 usuarios, 7 empresas, 16 clientes, 28 interacciones y 15 seguimientos con fechas relativas al día actual. Solo se ejecuta con `DEBUG` activo y no duplica datos si se lanza de nuevo. Usuarios: `laura` (administradora), `carlos` y `marta` (comerciales) y `david` (comercial inactivo); la contraseña es la indicada en `DEVLEAD_DEMO_PASSWORD`.

Pruebas y calidad (con `requirements-dev.txt`):

```bash
python manage.py test apps                      # pruebas unitarias y de integración
playwright install chromium                     # solo la primera vez
python manage.py test tests.e2e --tag e2e       # pruebas end-to-end con Playwright
ruff check . && ruff format --check .
```

La aplicación se ha validado en local con SQLite y PostgreSQL.

## Despliegue

El repositorio incluye la configuración para [Render](https://render.com) (`render.yaml` y `build.sh`): aplicación web con Gunicorn, PostgreSQL gestionado, estáticos con WhiteNoise, HTTPS y límite de intentos de login. La guía paso a paso está en [`docs/deploy-render.md`](docs/deploy-render.md).
