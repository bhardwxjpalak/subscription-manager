# Subscription Intelligence Manager

Subscription Intelligence Manager is a Django web application for tracking recurring subscriptions such as Netflix, Spotify, cloud storage, learning platforms, and fitness plans. It helps users avoid hidden charges by showing renewal alerts, unused subscription signals, monthly cost breakdowns, and savings opportunities.

The project was built to satisfy the Web Programming Lab project checklist from `WP_Lab_Course_Project.pdf`: HTML, CSS, JavaScript, AJAX, jQuery, Bootstrap, Django, RESTful APIs, MySQL, Django ORM, authentication, CRUD, search/filtering, dashboard visualization, source code, schema/models, and report-ready documentation.

## Features

- User registration, login, logout, and session-based access control.
- Add, edit, delete, search, and filter subscriptions.
- AJAX-powered subscription list, form submission, update, delete, and "mark used" actions.
- Renewal alerts for subscriptions due in the next 7 days.
- Unused subscription detection based on no usage, missing last-used date, or 45+ idle days.
- Dashboard metrics for monthly cost, annual projection, renewal risk, and potential savings.
- Chart.js monthly cost breakdown by category.
- Smart cancellation score for each subscription with explainable reasons.
- Budget guardrail with saved monthly budget, remaining amount, and over-budget status.
- What-if savings simulator for selected cancellation candidates.
- Price increase tracker with previous cost, current cost, increase amount, and percentage.
- REST endpoint at `/subscription-analysis/` returning cost, renewal, unused, and insight data as JSON.
- MySQL-ready configuration with SQLite as the local development fallback.
- Demo data command for quick evaluation.

## Tech Stack

- Frontend: HTML, CSS, Bootstrap 5, JavaScript, jQuery, AJAX, Chart.js
- Backend: Python, Django 4.2
- Database: MySQL for submission/deployment, SQLite for local quick start
- ORM: Django models and migrations
- Deployment: WSGI/Gunicorn-compatible configuration, static collection support

## Project Structure

```text
Wp project/
  manage.py
  requirements.txt
  database_setup.sql
  .env.example
  Procfile
  sample_data/
    subscriptions.csv
  subscription_manager/
    settings.py
    urls.py
    asgi.py
    wsgi.py
  subscriptions/
    admin.py
    forms.py
    models.py
    services.py
    urls.py
    views.py
    migrations/
    management/commands/seed_demo.py
    templates/subscriptions/
    static/subscriptions/
```

## Quick Start With SQLite

```powershell
cd "C:\Users\Palak\Desktop\Wp project"
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

Demo login:

```text
Username: demo
Password: DemoPass123
```

## MySQL Setup For Final Submission

Create the database and user:

```powershell
mysql -u root -p < database_setup.sql
```

Set environment variables:

```powershell
$env:DATABASE_ENGINE="mysql"
$env:MYSQL_DATABASE="subscription_manager"
$env:MYSQL_USER="sim_user"
$env:MYSQL_PASSWORD="sim_password"
$env:MYSQL_HOST="127.0.0.1"
$env:MYSQL_PORT="3306"
```

Then run:

```powershell
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

## REST API Endpoints

`GET /subscription-analysis/`

Returns summary metrics, category breakdown, renewal alerts, unused subscriptions, and optimization insights.

`GET /api/subscriptions/?search=netflix&status=active&category=entertainment&page=1`

Returns paginated subscription records for the logged-in user.

`POST /api/subscriptions/`

Creates a subscription using form data.

`GET /api/subscriptions/<id>/`

Returns one subscription as JSON.

`PUT /api/subscriptions/<id>/`

Updates one subscription using JSON.

`DELETE /api/subscriptions/<id>/`

Deletes one subscription.

`POST /api/subscriptions/<id>/mark-used/`

Increments usage count and sets last-used date to today.

`GET /api/cancellation-score/`

Returns rule-based cancellation scores and reasons for active subscriptions.

`GET /api/budget-health/`

Returns current spend compared with the user's monthly budget.

`POST /api/budget-health/`

Updates the user's monthly budget.

`POST /api/savings-simulator/`

Accepts `subscription_ids` as JSON and returns monthly and yearly savings if those subscriptions are cancelled.

## Database Models

`Subscription`

- User owner
- Service name, category, plan name
- Monthly cost, billing cycle, renewal date
- Previous monthly cost and price-changed date
- Payment method and auto-renew flag
- Last-used date and usage count
- Notes and active status

`UsageLog`

- Subscription reference
- Used date
- Minutes used
- Note

## Report Notes

Project title: Subscription Intelligence Manager

Objective: Build a complete web application that helps users manage recurring subscription payments, reduce unused spending, and receive upcoming renewal alerts.

Workflow:

1. User registers or logs in.
2. User adds subscription records through the Bootstrap form.
3. jQuery AJAX sends CRUD requests to Django endpoints without page reloads.
4. Django validates data with forms and stores records using Django ORM.
5. Dashboard calls service-layer analysis to calculate alerts, savings, category totals, and insights.
6. REST API exposes `/subscription-analysis/` for frontend or external clients.

Deployment checklist:

- Set `DJANGO_DEBUG=False`.
- Set a strong `DJANGO_SECRET_KEY`.
- Set `DJANGO_ALLOWED_HOSTS` for the deployment domain.
- Use MySQL by setting `DATABASE_ENGINE=mysql`.
- Run `python manage.py migrate`.
- Run `python manage.py collectstatic`.
- Serve with Gunicorn, uWSGI, Apache mod_wsgi, or a platform that supports WSGI.

## Course Requirement Mapping

- HTML: Django templates in `subscriptions/templates/subscriptions/`
- CSS: custom stylesheet in `subscriptions/static/subscriptions/css/style.css`
- JavaScript and jQuery: `subscriptions/static/subscriptions/js/main.js`
- AJAX: CRUD, mark-used, search, filter, pagination
- Bootstrap: layout, navbar, modal, buttons, table, badges
- Django Framework: project and app structure
- RESTful API: `/subscription-analysis/` and `/api/subscriptions/`
- MySQL Database: environment-driven MySQL settings and `database_setup.sql`
- Django ORM: `Subscription` and `UsageLog` models
- Dashboard/data visualization: Chart.js breakdown and KPI dashboard
- Novel intelligence features: cancellation scoring, budget guardrails, savings simulator, price increase tracking
