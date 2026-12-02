# Desplegar en Render

Guía paso a paso para publicar DevLead CRM en internet con [Render](https://render.com). Las decisiones técnicas están en [deployment.md](deployment.md).

El repositorio ya trae todo lo necesario:

- `render.yaml`: describe qué crear en Render (la aplicación web y la base de datos PostgreSQL).
- `build.sh`: lo que Render ejecuta en cada despliegue (instalar dependencias, preparar los estáticos, aplicar migraciones y crear el primer administrador).

## Antes de empezar

1. Sube los últimos cambios a GitHub:

   ```bash
   git push
   ```

2. Ten pensada la cuenta de administrador que vas a usar en producción: usuario, email, nombre, apellidos y una contraseña **nueva** (no uses `Demo-Local-2026!` ni ninguna que hayas usado en local). Debe tener al menos 8 caracteres, no ser solo números ni una contraseña habitual, ni parecerse al usuario o al email.

## 1. Crear la cuenta en Render

Entra en https://render.com y regístrate con **GitHub**. Así Render puede leer tus repositorios.

## 2. Crear el Blueprint

1. En el panel de Render: **New → Blueprint**.
2. Elige el repositorio `devlead-crm` (si no aparece, pulsa **Configure GitHub** y dale acceso).
3. Render lee `render.yaml` y te muestra lo que va a crear:
   - `devlead-crm-db`: base de datos PostgreSQL (plan gratuito, Frankfurt).
   - `devlead-crm`: la aplicación web (plan gratuito, Frankfurt).
4. Te pedirá los valores de las variables marcadas como privadas. Rellénalas con los datos de tu administrador:

   | Variable | Ejemplo |
   |---|---|
   | `DJANGO_ADMIN_USERNAME` | `alvaro` |
   | `DJANGO_ADMIN_EMAIL` | tu email |
   | `DJANGO_ADMIN_FIRST_NAME` | `Álvaro` |
   | `DJANGO_ADMIN_LAST_NAME` | `Barrena` |
   | `DJANGO_ADMIN_PASSWORD` | tu contraseña nueva |

   El resto (`DJANGO_SECRET_KEY`, `DATABASE_URL`, etc.) lo rellena Render solo.
5. Pulsa **Deploy Blueprint** (o **Apply**).

## 3. Esperar al primer despliegue

Abre el servicio `devlead-crm` y mira la pestaña **Logs**. Tarda unos minutos. Debes ver, en este orden:

```
... static files copied ...
Applying accounts.0001_initial... OK
...
Administrador creado. Entra con el usuario: alvaro
...
Your service is live 🎉
```

Si el build falla, el log dice en qué paso. Los más habituales:

- **«La contraseña no es válida»**: la contraseña del administrador es demasiado débil. Cámbiala en **Environment** y pulsa **Manual Deploy → Deploy latest commit**.
- **«Faltan variables de entorno»**: falta alguna `DJANGO_ADMIN_*`. Añádela en **Environment** y vuelve a desplegar.

## 4. Entrar

La dirección aparece arriba en la página del servicio, algo como `https://devlead-crm.onrender.com` (si el nombre está cogido, Render añade unas letras). Entra con el **usuario** (no el email) que indica el log y tu contraseña de administrador.

Desde **Equipo comercial** puedes crear las cuentas de los comerciales.

## 5. Después del primer despliegue

1. **Borra la contraseña de la plataforma.** En el servicio → **Environment**, elimina `DJANGO_ADMIN_PASSWORD` y guarda. Mientras esté puesta, cada despliegue vuelve a poner esa contraseña a tu administrador (aunque la hayas cambiado desde tu perfil).
2. **Activa HSTS** (obliga al navegador a usar siempre https). Cuando hayas comprobado que la web carga bien con https, cambia `DJANGO_HSTS_SECONDS` a `3600` (una hora). Si tras unos días todo va bien, súbelo a `31536000` (un año). Cada cambio de variable redespliega solo.

## No puedo entrar

1. Comprueba que escribes el **usuario**, no el email. En **Logs** del último despliegue aparece `Entra con el usuario: ...`.
2. Si no recuerdas la contraseña: en **Environment**, pon (o cambia) `DJANGO_ADMIN_PASSWORD` con una nueva y `DJANGO_ADMIN_USERNAME` con tu usuario, guarda y espera a que termine el despliegue. En el log verás `Contraseña actualizada. Entra con el usuario: ...`. Esto también quita el bloqueo por intentos fallidos.
3. Cuando entres, vuelve a borrar `DJANGO_ADMIN_PASSWORD`.

Los espacios o saltos de línea al principio o al final de los valores se ignoran, así que pegar con un Enter de más no rompe nada.

## Actualizar la aplicación

Cada `git push` a `main` despliega automáticamente: Render ejecuta `build.sh`, que aplica las migraciones nuevas. No hay que hacer nada más.

## Cosas a tener en cuenta

- **Plan gratuito:**
  - La web se duerme tras unos minutos sin visitas. La primera visita después tarda unos segundos en despertar; es normal.
  - La base de datos gratuita tiene fecha de caducidad y no hace copias de seguridad automáticas. Revisa las condiciones actuales en la web de Render; para algo que vaya a usar alguien de verdad, pasa a un plan de pago.
- **Nunca ejecutes `seed_demo` en producción.** Está bloqueado (exige `DEBUG`) para que no haya cuentas con contraseñas conocidas.
- **Intentos de login:** tras 5 contraseñas incorrectas seguidas para el mismo usuario, ese usuario queda bloqueado 15 minutos. Si te pasa a ti, espera y vuelve a intentarlo.
- **Volver a una versión anterior:** en el servicio → **Events**, elige un despliegue anterior y pulsa **Rollback**. Ojo: eso vuelve al código anterior, pero no deshace migraciones de la base de datos.

## Copia de seguridad manual

En la base de datos (`devlead-crm-db`) → **Connect**, copia la **External Database URL** y, con PostgreSQL instalado en tu ordenador:

```bash
pg_dump "URL_EXTERNA_COPIADA" > copia-devlead-$(date +%F).sql
```

Esa URL contiene la contraseña de la base de datos: no la pegues en ningún sitio ni la subas a Git. Guarda la copia fuera del repositorio.
