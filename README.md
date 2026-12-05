# Mood Weather

IT317 – G7 | Justin Chrisleigh M. Alqueza

A personal mood-tracking app that shows your day as weather. Built with Django (templates) and PostgreSQL / Supabase.

## Deployment
**Live site:** https://moodweather-alqueza.onrender.com

Free hosting sleeps when idle, so the first load may take about 1 minute.

## Test Accounts
| Role | Username | Password |
|---|---|---|
| Admin | testadmin | TestAdmin123! |
| Member | testmember | YOUR_MEMBER_PASSWORD |

These are test passwords only.

## Standard features (Project Development 1)
Registration, login/logout, role-based dashboards (Member, Admin) and user profile.

## Core feature (Project Development 2): Daily Mood Entry and Mood Weather Card
Members record one entry per day with four ratings (1–5): **mood, stress, energy, sleep quality**, plus an optional note. The system converts the ratings into a weather category and shows it as a **Mood Weather Card**.

| Operation | Page | Who |
|---|---|---|
| Create | `/moods/new/` | Member |
| Read (list) | `/moods/` | Member (own entries only) |
| Read (card) | `/moods/<id>/` | Member (own), Admin (any, read-only) |
| Update | `/moods/<id>/edit/` | Member (own entries only) |
| Delete | `/moods/<id>/delete/` | Member (own entries only) |
| Overview | `/moods/all/` | Admin (read-only, search and weather filter) |

### Classification rule
```
score = 2*mood + energy + sleep_quality + (6 - stress)     # 5 to 25
>= 21 Sunny | 17-20 Partly Cloudy | 13-16 Cloudy | 9-12 Rainy | <= 8 Stormy
```
The weather is computed on the server every time an entry is saved. Users cannot set it directly.

### Business rules and validation
- Ratings must be whole numbers from 1 to 5; all four ratings and the date are required.
- One entry per user per day (database unique constraint plus form check).
- No entries for future dates.
- Every entry has a ForeignKey to its owner. Members can only see and change their own entries; other members' entries return 404.
- Admins can view every entry but cannot create, edit or delete them.
- Success and error messages are shown for every action.

### Data model
`User (1) ── (many) MoodEntry`: `user`, `entry_date`, `mood`, `stress`, `energy`, `sleep_quality`, `note`, `weather`, `created_at`, `updated_at`.

## Hardening (Project Development 3)
- `DEBUG` is off by default and the secret key is read from the environment.
- Custom 403, 404 and 500 error pages.
- Password validation, ownership checks and database constraints for data integrity.
- Automated hardening tests (see Tests).

## Production settings
- `DEBUG = False` on the deployed site.
- `SECRET_KEY` and database credentials are environment variables on Render, never in the code.
- `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` include the deployment domain.
- Static files are served with WhiteNoise after `collectstatic`.
- The app runs under gunicorn.
- Secure session and CSRF cookies over HTTPS.
- All migrations are applied to the hosted Supabase PostgreSQL database.

## Deployment Steps
1. Added `gunicorn` and `whitenoise` to `requirements.txt`.
2. Configured production settings in `settings.py` (see above).
3. Created a Supabase PostgreSQL project and copied the Session pooler connection details.
4. Merged `develop` into `main` through a Pull Request.
5. Created a Render Web Service named `moodweather-alqueza` from the `main` branch (Free instance).
6. Build command: `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate`
7. Start command: `gunicorn moodweather.wsgi:application`
8. Set environment variables on Render: `PYTHON_VERSION`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_SSLMODE=require`.
9. Created the admin account with `python manage.py createadminuser`, registered a member on the live site, and added sample mood entries.
10. Tested the live site in an incognito window (login, core feature, custom 404 page).

## Local setup
```bash
git clone <repo-url>
cd MoodWeather-Alqueza-Justin-G7
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env             # then fill in your PostgreSQL / Supabase credentials
python manage.py migrate
python manage.py createadminuser admin admin@example.com "YourPassword123!"
python manage.py runserver
```
Open http://127.0.0.1:8000/. Register to create a Member; the command above creates an Admin.
For Supabase use the Session pooler host and `DB_SSLMODE=require` in `.env`.

## Tests
    python manage.py test
Tests run on an in-memory SQLite database by default (fast). To test on PostgreSQL/Supabase, set `TEST_ON_POSTGRES=True` in `.env`.
50 tests cover registration, login, role access, profile, mood-entry CRUD, validation, ownership, error pages and data integrity.

## Branching
`main` (stable, deployed) ← `develop` (integration) ← work branches:
`feature/*` (new features), `hardening/*` and `fix/*` (hardening and bug fixes), `docs/*` (reports) and `deploy/*` (deployment work).
Work branches are merged into `develop` by Pull Request, then `develop` is merged into `main` by Pull Request. See `docs/` for the PD2, PD3 and Final SRS documents.

## Known limitations
- Free hosting sleeps when idle; the first request can take about a minute.
- Uploaded profile photos are stored on the host's local disk, which is not permanent on the free plan.

## Future work
Mood history and statistics, monthly pattern analysis, forecast, daily reminders.