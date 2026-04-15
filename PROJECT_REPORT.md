# Subscription Intelligence Manager - Project Report

## 1. Project Title And Objective

Subscription Intelligence Manager is a web-based system that helps users track paid subscriptions and avoid hidden recurring charges. The objective is to give every user a clear view of monthly subscription cost, upcoming renewal dates, unused services, and possible savings.

## 2. Problem Statement

Many users subscribe to streaming, music, productivity, storage, learning, and fitness services. These payments are often small individually, but they become expensive when users forget renewal dates or stop using a service. This project solves that real problem by combining subscription CRUD management with automated analytics.

## 3. Technologies Used

- HTML for structured web pages.
- CSS for custom styling.
- Bootstrap 5 for responsive UI components.
- JavaScript and jQuery for browser-side behavior.
- AJAX for asynchronous create, read, update, delete, search, filter, pagination, and usage updates.
- Django for backend routing, authentication, validation, templates, and server-side logic.
- Django ORM for database operations.
- MySQL for final course deployment.
- SQLite as a local development fallback.
- Chart.js for dashboard visualization.

## 4. System Architecture

The application uses a classic Django MVC-style architecture.

Frontend templates render the dashboard, authentication pages, and management page. Static JavaScript captures user actions and sends AJAX requests to backend endpoints. Django views validate requests, call service-layer analytics, and return either HTML pages or JSON responses. Django models store subscription records in the database through the ORM.

Main modules:

- `subscription_manager/settings.py`: project settings, database configuration, app registration.
- `subscription_manager/urls.py`: root URL routing.
- `subscriptions/models.py`: database schema for subscriptions and usage logs.
- `subscriptions/forms.py`: registration and subscription validation forms.
- `subscriptions/views.py`: page views and REST-like JSON endpoints.
- `subscriptions/services.py`: renewal, savings, unused-subscription, and category analysis.
- `subscriptions/static/`: custom CSS and JavaScript.
- `subscriptions/templates/`: Bootstrap-based HTML templates.

## 5. Core Features

User management:

- New users can register.
- Existing users can log in and log out.
- Each user only sees their own subscription records.

Subscription management:

- Add a subscription with service name, plan, category, monthly cost, renewal date, payment method, usage details, and notes.
- Search by service name.
- Filter by active/inactive status and category.
- Edit subscription details through an AJAX-powered modal.
- Delete subscriptions.
- Mark a subscription as used, which updates usage count and last-used date.

Analytics:

- Monthly spending total.
- Annual spending projection.
- Renewals due in the next 7 days.
- Unused subscriptions based on no usage, no last-used date, or 45+ idle days.
- Potential monthly savings from unused subscriptions.
- Category-wise cost breakdown.
- Smart cancellation score that labels subscriptions as Keep, Review, or Cancel Candidate.
- Budget guardrail that compares current monthly spend with the user's saved budget.
- What-if savings simulator that calculates savings from selected cancellations.
- Price increase tracker that records previous and current subscription cost.
- Optimization insights for the dashboard.

## 6. REST API Design

The required REST endpoint is:

`GET /subscription-analysis/`

It returns:

- Summary metrics.
- Category breakdown.
- Renewal alerts.
- Unused subscriptions.
- Insight messages.

Additional API endpoints:

- `GET /api/subscriptions/`
- `POST /api/subscriptions/`
- `GET /api/subscriptions/<id>/`
- `PUT /api/subscriptions/<id>/`
- `DELETE /api/subscriptions/<id>/`
- `POST /api/subscriptions/<id>/mark-used/`
- `GET /api/cancellation-score/`
- `GET /api/budget-health/`
- `POST /api/budget-health/`
- `POST /api/savings-simulator/`

## 7. Database Schema

`Subscription` table:

- `user`: owner of the record.
- `service_name`: name such as Netflix or Spotify.
- `category`: entertainment, music, productivity, cloud, fitness, education, finance, or other.
- `plan_name`: plan tier.
- `monthly_cost`: recurring monthly amount.
- `previous_monthly_cost`: older price before an increase.
- `price_changed_on`: date when the price changed.
- `billing_cycle`: monthly, quarterly, or yearly.
- `renewal_date`: next renewal date.
- `payment_method`: card, UPI, bank, or similar.
- `auto_renew`: whether payment renews automatically.
- `last_used_at`: last usage date.
- `usage_count`: count of user-recorded usage.
- `notes`: optional notes.
- `is_active`: active or inactive status.

`UsageLog` table:

- Linked subscription.
- Used date.
- Minutes used.
- Note.

`UserBudget` table:

- Linked user.
- Monthly subscription budget.
- Created and updated timestamps.

## 8. Workflow

1. User logs in.
2. Dashboard displays live analytics from database records.
3. User opens the subscription management page.
4. User adds, edits, deletes, searches, or filters records.
5. jQuery sends AJAX requests to Django endpoints.
6. Django validates and stores data through ORM models.
7. Analytics service recalculates cost, alerts, and savings.
8. Smart scoring, budget health, price increase tracking, and simulator results are shown.
9. Dashboard visualization updates when data changes.

## 9. Requirement Mapping

- HTML: all pages use Django templates.
- CSS: custom stylesheet controls the look and responsive layout.
- JavaScript: browser logic in `main.js`.
- AJAX: async CRUD and search operations.
- jQuery: request handling and DOM updates.
- Bootstrap: navbar, layout grid, modal, table, badges, buttons.
- Django: backend framework.
- RESTful API: `/subscription-analysis/` and JSON CRUD endpoints.
- MySQL: configured through environment variables and `database_setup.sql`.
- ORM: Django model queries and migrations.
- Dashboard/data visualization: KPI cards and Chart.js category breakdown.
- Novel features: cancellation score, budget guardrail, what-if savings simulator, price increase tracker.

## 10. Future Scope

- Email or SMS reminders for renewal alerts.
- Import subscriptions from bank statement CSV files.
- Payment provider integration.
- Team or family shared subscription tracking.
- Monthly budget limits and warning notifications.
