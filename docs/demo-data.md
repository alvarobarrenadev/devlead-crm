# Datos de demostración

Guía rápida para cargar datos de ejemplo en la base de datos local y probar la aplicación.

## Cargar los datos

Abre una terminal en la carpeta del proyecto (en VS Code: **Terminal → Nuevo terminal**) y ejecuta:

```bash
DEVLEAD_DEMO_PASSWORD='Demo-Local-2026!' .venv/bin/python manage.py seed_demo
```

Si todo va bien, verás:

```
Datos demo listos. Creados: 4 usuarios, 7 empresas, 16 clientes, 28 interacciones, 15 seguimientos.
```

Si aparece un error de tabla inexistente («no such table»), aplica antes las migraciones y repite el comando:

```bash
.venv/bin/python manage.py migrate
```

## Entrar en la aplicación

```bash
.venv/bin/python manage.py runserver
```

Abre http://127.0.0.1:8000/ y entra con la contraseña `Demo-Local-2026!` (la que hayas puesto en `DEVLEAD_DEMO_PASSWORD`):

| Usuario | Rol | Qué ve |
|---|---|---|
| `laura` | Administradora | Todo, incluido el equipo comercial y el rendimiento por comercial |
| `carlos` | Comercial | Solo sus clientes |
| `marta` | Comercial | Solo sus clientes |
| `david` | Comercial inactivo | No puede iniciar sesión (a propósito) |

Para parar el servidor, pulsa `Ctrl + C` en la terminal.

## A tener en cuenta

- Se puede lanzar las veces que quieras: no duplica datos ni sobrescribe lo que hayas cambiado.
- Las fechas se calculan respecto al día en que se ejecuta, así que siempre hay seguimientos vencidos, para hoy y próximos.
- Solo funciona en local, con `DJANGO_DEBUG=True` en el archivo `.env`.
- La contraseña es solo para esta demo local; puedes usar otra si cumple las reglas de seguridad (mínimo 8 caracteres, no solo números, no demasiado común).
- Los emails y webs usan dominios `.example`, que no existen: no se envía nada a nadie.
