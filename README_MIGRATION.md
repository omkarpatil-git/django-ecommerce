# Django Ecommerce — Python 3.12 / Django 5.2 migration

## Migration result

The supplied source already targets Python 3 syntax, and its included `venv/pyvenv.cfg` identified Python 3.12. The migration therefore focuses on modernizing the Django project configuration and deployment helpers rather than running a Python 2-to-3 syntax converter.

This prepared copy uses **Python 3.12** and **Django 5.2.20 LTS**. Django 5.2 is an LTS release and supports Python 3.12.

## Local setup (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set a unique `DJANGO_SECRET_KEY`. Add Stripe test keys only if you intend to test payments. The clean source package creates a local SQLite database from the migrations; run the catalogue seeder after migrating. If you are upgrading an older local checkout that already has `db.sqlite3`, back it up before running migrations.

```powershell
python manage.py check
python manage.py showmigrations
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Azure deployment

The Azure settings module is `demo.azure` (the previous file incorrectly pointed WSGI at `market.wsgi`). Set `DJANGO_SETTINGS_MODULE=demo.azure`, `ENVIRONMENT=production`, and all PostgreSQL/Azure Storage variables shown in `.env.example`. Install the Azure/PostgreSQL dependencies from `requirements.txt`.

Do not use `DEBUG=True` or wildcard `ALLOWED_HOSTS` in production.

## Important items still requiring integration testing

1. **Stripe checkout:** the application calls `stripe.Charge.create`, the legacy Charges API. This is retained as a migration bridge, not certified as a current production checkout integration. Plan a move to Stripe PaymentIntents and test the payment template/JavaScript with Stripe test mode.
2. **Allauth / Google OAuth:** add valid Google OAuth credentials and test login, callback URLs, signup and logout. Placeholder credentials were removed.
3. **Azure Blob Storage / PostgreSQL:** deployment settings were modernized, but require real Azure credentials and an integration test.
4. **Existing database:** keep a backup of `db.sqlite3`; run `showmigrations` and `migrate` against a copy before using production data.
5. **Functional tests:** dashboard, cart-add and preference-based recommendations have automated tests. Checkout payment, Google OAuth, coupons, refunds and production admin workflows still need integration testing with real service credentials.

## Security actions required

The uploaded source contained hardcoded Django and Stripe keys. They have been removed from this prepared copy and replaced with environment variables. If those credentials were real or ever used, rotate/revoke them in their respective dashboards. Also inspect Git history and any deployed environments for copies of the old values. Never commit `.env`.

## Not included

The clean distribution excludes the Windows virtual environment, IDE metadata, Git object database, `.env` and local SQLite database. Create a fresh environment, migrate the schema and run `python manage.py seed_catalog`. Application templates, media assets and static assets are retained.
