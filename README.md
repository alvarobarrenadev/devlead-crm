# DevLead CRM

DevLead CRM is a sales management web application built for web development, software and digital services agencies. It brings clients, companies, sales opportunities and interactions together in one place, making it easier to follow up on business relationships and analyse the agency's performance.

The project was developed as part of the Conquer Blocks Full Stack Development Master's programme, applying good practices in software architecture, security, interface design and Spec-Driven Development.

The user interface is in Spanish.

## Main features

- **Dashboard:** overview of sales activity, performance indicators, active opportunities and upcoming follow-ups.
- **Client management:** create, view, edit, delete, search, filter and assign clients to sales representatives.
- **Company management:** manage companies and view their associated contacts.
- **Sales pipeline:** Kanban board to track and manage opportunities through each stage of the sales process.
- **Interaction history:** log of calls, emails, meetings, video calls and internal notes.
- **Follow-ups:** schedule, reschedule, complete and cancel upcoming contacts.
- **Analytics:** sales performance analysis with indicators, charts and time period filters.
- **Data export:** download clients as a CSV file.
- **User management:** manage the sales team, assign clients and control access by role.
- **Responsive design:** interface adapted to desktops, tablets and mobile devices.

## Technologies

### Backend

- Python
- Django
- Django ORM
- Django Auth
- Django Forms
- Django Templates

### Frontend

- HTML5
- Native CSS
- Vanilla JavaScript
- Chart.js
- Lucide Icons

### Database

- SQLite for development.
- PostgreSQL in production (Render).

### Quality and development tools

- Django TestCase
- Playwright
- Ruff
- Git
- GitHub

The frontend uses native CSS and JavaScript with no frameworks, preprocessors or build steps, which keeps dependencies to a minimum and makes the project easier to maintain.

## Architecture

DevLead CRM follows a modular monolithic architecture built on Django. Each module has a specific responsibility, keeping a clear separation between the application's functional domains.

| Module | Responsibility |
|---|---|
| `core` | Shared components and features |
| `accounts` | Authentication, users and sales team |
| `companies` | Company management |
| `clients` | Client management and sales pipeline |
| `interactions` | Interaction history |
| `followups` | Follow-ups |
| `dashboard` | Indicators and analytics |

The application uses server-side rendering with Django Templates, data management through the Django ORM and interactivity through native JavaScript.

## Data model

The system is built around five main entities:

| Entity | Description |
|---|---|
| `User` | System users: administrators and sales representatives |
| `Company` | Companies linked to clients |
| `Client` | Contacts and sales opportunities |
| `Interaction` | History of communications and sales activities |
| `FollowUp` | Scheduled follow-ups |

Each client is assigned to a sales representative, can belong to a company and has its own history of interactions and follow-ups.

## Sales pipeline

The lifecycle of a sales opportunity is organised into six stages:

1. New contact.
2. Contacted.
3. In negotiation.
4. Proposal sent.
5. Won.
6. Lost.

This structure shows how opportunities are progressing, highlights potential sales and gives the estimated value of the sales portfolio.

## Roles and permissions

### Administrator

Has global access to the agency's clients, companies, interactions, follow-ups and analytics. Can also manage the sales team and assign clients to sales representatives.

### Sales representative

Has access to their own client portfolio, interactions, follow-ups and opportunities, as well as the analytics for their own activity.

The system enforces authorisation checks on the server to keep each sales representative's data isolated.

## Security

The architecture includes security measures to protect information and guarantee data integrity:

- Session-based authentication.
- Role-based access control.
- Object-level authorisation.
- CSRF protection.
- XSS and SQL injection prevention.
- Server-side data validation.
- Secure password storage.
- Login rate limiting.
- CSV injection protection.
- Secrets managed through environment variables.
- Database integrity constraints.
- Transactional operations.

## Design and interface

The DevLead CRM interface is inspired by modern SaaS products such as Attio, Linear and Pipedrive, prioritising visual clarity, productivity and ease of use.

The design system has its own visual identity, reusable components, native CSS variables, a consistent colour palette and interfaces adapted to different screen sizes.

The design system is documented in `docs/design-system.md`.

## Development methodology

The project follows **Spec-Driven Development (SDD)**: functional requirements, business rules, architecture and acceptance criteria are defined before implementation starts.

Development is organised into eleven functional specifications, each made up of three documents:

- `spec.md`: functional requirements and acceptance criteria.
- `plan.md`: technical implementation plan.
- `tasks.md`: verifiable development tasks.

This methodology is complemented by Test-Driven Development (TDD) for critical features, especially authorisation, business rules and data integrity.

## Documentation

The project's functional and technical documentation (in Spanish) is organised in the following directories:

| Directory | Contents |
|---|---|
| `docs/` | Architecture, product, data model, business rules, security and design system |
| `specs/` | Functional specifications, technical plans and implementation tasks |

## Project status

Version 1.0 is complete. All 11 specifications are implemented and verified with automated tests (unit, integration and end-to-end with Playwright). The application is deployed on Render with PostgreSQL, Gunicorn and WhiteNoise.

## Installation and running locally

Requirements: Python 3.12 or later (verified with 3.13.0). No Node or frontend build step is needed.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt          # or requirements-dev.txt for linting and tests
cp .env.example .env                     # then replace DJANGO_SECRET_KEY with your own key
python manage.py migrate
DEVLEAD_DEMO_PASSWORD='Demo-Local-2026!' python manage.py seed_demo   # optional, local only
python manage.py runserver
```

You can generate a key with `python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"`.

`seed_demo` loads 4 users, 7 companies, 16 clients, 28 interactions and 15 follow-ups, with dates relative to the current day. It only runs with `DEBUG` enabled and does not duplicate data if run again. Users: `laura` (administrator), `carlos` and `marta` (sales representatives) and `david` (inactive sales representative). The password is the one set in `DEVLEAD_DEMO_PASSWORD`.

Tests and quality checks (with `requirements-dev.txt`):

```bash
python manage.py test apps                      # unit and integration tests
playwright install chromium                     # first time only
python manage.py test tests.e2e --tag e2e       # end-to-end tests with Playwright
ruff check . && ruff format --check .
```

The application has been validated locally with SQLite and PostgreSQL.

## Deployment

The repository includes the configuration for [Render](https://render.com) (`render.yaml` and `build.sh`): a web service with Gunicorn, managed PostgreSQL, static files served by WhiteNoise, HTTPS and login rate limiting. The step-by-step guide (in Spanish) is in [`docs/deploy-render.md`](docs/deploy-render.md).

## Author

**Álvaro Barrena Revilla**

Web developer.

- Portfolio: [alvarobarrena.com](https://www.alvarobarrena.com/)
- GitHub: [@alvarobarrenadev](https://github.com/alvarobarrenadev)
