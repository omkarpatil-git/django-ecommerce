# Omkar Shop — Django E-commerce + Product Assistant

A Django 5.2 e-commerce project with user authentication, Google OAuth configuration, product categories, product details, a persistent cart, checkout flow and a preference-based product recommendation assistant.

## What's included

- **Shopper dashboard:** successful sign-in redirects to `/dashboard/`. Users can browse products, add products to their cart and see their current cart contents when they return.
- **Product catalogue:** run `python manage.py seed_catalog` to create seven categories with ten sample products in each category (70 products total), including locally generated product artwork. The command is safe to run more than once; existing product records are not overwritten.
- **Product assistant:** the dashboard's **Ask AI to find products** button opens `/recommendations/`. The assistant asks for free-text preferences, an optional category and a maximum budget, then ranks active products from the store catalogue and explains each match.
- **Cart and checkout:** add, remove and change product quantities, review the cart, enter a billing address and proceed to the configured payment flow.
- **Authentication:** Django Allauth username/email sign-in and registration. Google OAuth credentials are read from environment variables.
- **Database:** Django ORM and migrations; SQLite is used for local development.

### About the recommendation system

The assistant uses a lightweight, explainable content-based ranking algorithm over product names, descriptions, categories and prices. It runs locally and does not need an external LLM key or send shopper preferences to a third-party AI service. It is an AI-assisted recommendation feature, not a generative chatbot.

## Local setup (Windows PowerShell)

Use Python 3.12 for the included dependency set.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and set a unique `DJANGO_SECRET_KEY`. For local development, the email backend prints verification emails to the terminal and `ACCOUNT_EMAIL_VERIFICATION=none` is enabled by default. You can keep the optional Google and Stripe credentials blank until you configure those services.

Create your local database and the demo catalogue:

```powershell
python manage.py migrate
python manage.py seed_catalog
python manage.py check
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Create an account using **Sign Up**. After signing in, the browser opens the dashboard. Add products to the cart; the cart is tied to the signed-in account and is shown on the dashboard.

## Google OAuth setup

1. Create an OAuth 2.0 Web application credential in Google Cloud Console.
2. Add this Authorized redirect URI for local development: `http://127.0.0.1:8000/accounts/google/login/callback/`.
3. Copy the client ID and secret into `.env` as `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`.
4. Restart Django and use the Google sign-in option on the account page.

Google OAuth is not active until valid credentials are supplied. For production, register the production callback URI in Google Cloud Console and set the matching credentials in your hosting environment.

## Stripe / checkout setup

The checkout form and Stripe settings are retained from the supplied project. Add Stripe **test** credentials to `STRIPE_PUBLIC_KEY` and `STRIPE_SECRET_KEY` in `.env` before trying a test payment. Do not put live keys in source control. The current project still uses Stripe's older Charges API; it should be upgraded to PaymentIntents and tested before production use. PayPal is still shown by the inherited checkout form but is not implemented as a working payment provider.

## GitHub: push these changes

This ZIP intentionally excludes `.git`, `.env`, the local SQLite database and virtual environments. To push the updated source to the existing repository:

```powershell
# 1. Clone your repository (or open your existing local clone)
git clone https://github.com/omkarpatil-git/django-ecommerce.git
cd django-ecommerce

# 2. Copy the updated project source files into this folder.
#    Do not copy .env, .venv, venv, db.sqlite3 or any secret files.

# 3. Check exactly what will be committed
git status
git diff --check

# 4. Commit and push
git add .
git commit -m "Add shopper dashboard and AI product recommendations"
git push origin main
```

If you already have the repository cloned, skip `git clone` and `cd` into that existing folder before copying the updated source files. Keep `.env` local; `.gitignore` now excludes it and `db.sqlite3`.

## Data and configuration notes

- The local database is created from migrations and seeded with demo catalogue data. The original archive's SQLite file is intentionally not included because it contained local account and order records; create a fresh database using the commands above.
- The old SQLite database is intentionally excluded because it contained historical account and order records. The clean package ships without demo user accounts, and the storefront branding is **Omkar Shop**.
- Do not commit `.env`, database files, access tokens, OAuth secrets or Stripe keys.
- For production, set `DEBUG=false`, use a strong secret key, define `DJANGO_ALLOWED_HOSTS`, configure SMTP, set Google OAuth callback URLs, and use a supported production database and storage service.
