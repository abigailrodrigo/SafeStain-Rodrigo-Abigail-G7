# SafeStain

SafeStain helps users record daily skin condition ratings and search a product catalog by name, brand, and stored safety rating.

## Links

- Deployment: https://safestain.onrender.com/login/
- GitHub repository: https://github.com/abigailrodrigo/SafeStain-Rodrigo-Abigail-G7

## Features

- Account registration, login/logout, profile editing, and role-based dashboards.
- Skin Diary: signed-in users create, view, update, and delete their own Happy, Okay, or Sad entries.
- Product Search: signed-in users filter products by name/brand and Red, Yellow, or Green safety rating.
- Product management: app-role Admin users can add catalog products.
- Diary ownership checks and custom 404/500 templates.

Product safety labels are stored catalog values. The app does not analyze ingredients or provide medical advice.

## Local development

Use Python 3.14.10 and PostgreSQL. From the repository root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill `.env` with a local-only `SECRET_KEY` and PostgreSQL connection details. Do not put real credentials in Git. Then run:

```powershell
py manage.py migrate
py manage.py runserver
```

Open `http://127.0.0.1:8000/login/`.

## Tests

Run the Django test suite from the repository root:

```powershell
py manage.py test
```

## Deployment

The Render Blueprint in `render.yaml` deploys the `main` branch. It uses Gunicorn, WhiteNoise, `collectstatic`, and database migrations. PostgreSQL is hosted by Supabase; set `DATABASE_URL` to the Supabase session-pooler connection string with SSL enabled. Set `SECRET_KEY` in Render (the Blueprint generates one), and keep `DEBUG=False`.

Render automatically supplies `RENDER_EXTERNAL_HOSTNAME`. Django adds that hostname to `ALLOWED_HOSTS` and its HTTPS origin to `CSRF_TRUSTED_ORIGINS`. Add any custom domain to the Render environment values for `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.

Set `SEED_DEMO_DATA=True` and provide the six `DEMO_ADMIN_*` and `DEMO_USER_*` variables in Render. The build script applies migrations and runs the idempotent seed command, creating both role accounts, three diary ratings, and sample products. Passwords are environment values and are not stored in source.

### Test accounts

Set one test-only account per role in Render:

| App role | Test username | Test-only password |
| --- | --- | --- |
| Admin | `safestain_admin` | `REPLACE_WITH_DEMO_ADMIN_TEST_PASSWORD` |
| User | `safestain_user` | `REPLACE_WITH_DEMO_USER_TEST_PASSWORD` |

Use these seeded evaluation usernames. Before final submission, replace each password placeholder with the matching test-only password configured in Render. Do not use a personal password.

## Future work

The 48-Hour Tracker and personalized Product Recommendation are not implemented in this release. They remain future work.

## Deployment steps

1. Merge the deployment work into `develop`, then open and merge the required PR from `develop` into `main`.
2. Create a Supabase PostgreSQL project and copy its session-pooler connection string. Keep the database password in the connection string encoded and private.
3. In Render, create a Blueprint from this repository and select `main` as the deploy branch.
4. Set `DATABASE_URL` and the demo account environment values when Render prompts for unsynchronized secrets.
5. Wait for the build to install requirements, collect static files, apply migrations, seed demo records, and start Gunicorn.
6. Open the HTTPS deployment URL in a private window. Sign in with each test role, exercise the diary and product search, and visit a nonexistent URL to verify the custom 404 page.

Free Render web services can sleep when idle. Supabase Free projects can pause after a week with too little database activity, so check the deployment regularly and resume the database if needed.
