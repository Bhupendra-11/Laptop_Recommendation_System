# 11Laptops — Laptop Recommendation System

<img src="static/images/11Laptops%20Logo.png" alt="11Laptops project logo" width="420" />

Explainable Django starter for a laptop finder, catalog, comparisons, pre-loved listings, repair guide and retailer hand-off. The UI is intentionally simple: templates, CSS and a small JavaScript file. SQLite is the default database.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`; admin is at `/admin/`. Add verified records under **Laptops** and approve used listings in admin. The home screen and finder show an empty state until laptops are added. No sample prices are seeded by default.

## What is implemented

- **Laptop Finder:** beginner/intermediate/advanced level selector, budget, use category and RAM filters; up to three matches from the catalog. The first version uses visible filters, not a hidden AI claim.
- **Browse & details:** catalog search, launch/trending flags, a dedicated page with all populated workbook specifications shown immediately, and retailer hand-off links.
- **Compare:** select two or three finder results and compare the listed specifications.
- **Pre-loved bazaar:** sign-in/sign-up, listings held for admin approval, seller consent before public phone display, and seller removal controls.
- **Wishlist:** signed-in visitors can save laptops and manage them from their account menu.
- **Laptop photos:** staff can add photos to catalog laptops in admin; sellers can attach up to eight photos to each used-laptop listing. Every file is limited to 10 MB.
- **Repair guide:** Gemini-assisted, symptom-based first checks, with optional issue details and safety escalation for battery, liquid and electrical warning signs.
- **SQLite + Django auth/admin:** product and listing records are editable in admin.
- **Finder ML ranking:** a KNN shortlist ranker plus trained price and purpose models. `train_models.py` compares several simple algorithms, then saves the best price and purpose pipelines as `price_model.pkl` and `purpose_model.pkl`. The Finder loads both files when Django starts. Price estimates are approximate, not live offers.

### Train the Finder models

Run this from the project folder after installing `requirements.txt`:

```powershell
.\.venv\Scripts\python.exe train_models.py C:\Users\harsh\Downloads\Laptops_719_Formatted.xlsx
```

The script writes both `.pkl` files beside `manage.py` and prints the validation scores. Restart Django after training so the running server loads the new files. See [ML_GUIDE.md](ML_GUIDE.md) for the simple explanation and current scores.

### Gemini-assisted repair steps

- **Goal and audience:** let laptop owners describe a repair symptom and receive cautious first checks.
- **Form behavior:** keep the issue categories and show a details field for every category. Details are optional for preset issues and required for “Something else.”
- **Data flow:** on submit, send the selected category and up to 500 characters of user details from Django to Gemini. Do not save or log the problem text; keep the API key server-side.
- **Safety and reliability:** advise users not to include personal information; constrain Gemini to safe checks; keep the 20-second timeout and local fallback steps if the API is unavailable. The answer is guidance, not a confirmed diagnosis.
- **Assumptions and non-goals:** one request per form submission, low local traffic, no chat history, database changes, or new API client package.
- **Decisions:** keep the category picker and add optional detail input rather than switching to text-only or a chat, preserving quick choices and the existing fallback behavior.

### Laptop detail page

When a visitor selects **See details**, the dedicated page renders the laptop's saved workbook specifications in one visible list. Empty values are omitted, while meaningful values such as `0` and `False` remain visible. The page keeps its image, price, summary facts, comparison and wishlist actions. The imported `dataset_specs` field remains the source of truth; this display change does not alter the schema or workbook data.

**Design decisions:** keep the dedicated details page instead of expanding catalog cards; use a visible list rather than a “Show more” disclosure; hide missing values without hiding zero or false values. This avoids an extra click while preserving the existing catalog layout and saved data.

**Assumptions:** populated workbook values are meaningful and should be shown as imported; a missing value is `None` or an empty string; the local SQLite database is the catalog source.

## Where the code lives

Naye developer ke liye simple file-by-file guide: [BEGINNER_GUIDE.md](BEGINNER_GUIDE.md).

- `market/views.py` handles page requests. Finder filter choices and processor name matches are near the top of this file so you can edit them in one place.
- `market/models.py` describes the database records, such as laptops and used listings.
- `market/forms.py` checks the sign-up form and saves the account details.
- `market/admin.py` controls the records staff can edit; `market/context_processors.py` adds wishlist data to shared pages.
- `market/urls.py` and `market/auth_urls.py` map page addresses to view functions.
- `lapmate/settings.py` contains project settings; `lapmate/urls.py` joins the main URL lists; `lapmate/wsgi.py` starts the production web application.
- `templates/` contains the page HTML. `templates/README.md` explains the Django tags used there.
- `static/app.css`, `static/theme.css` and `static/project.css` control appearance; `static/app.js` handles page interactions such as menus and laptop comparison.
- `market/management/commands/` contains optional commands for clearly marked demo records. `market/ml_support.py` loads the optional model files exported by `mlmodel.ipynb`; Finder filters still work without them.

Python modules start with a short description. Import comments explain why a library is used. Most templates and stylesheets have section comments too. To change Finder choices, edit `RAM_OPTIONS`, `STORAGE_OPTIONS`, `SCREEN_OPTIONS`, `PROCESSOR_PATTERNS`, or `GPU_TIERS` near the top of `market/views.py`.

### Quick edit guide

- Page text and layout: edit the matching file in `templates/market/` or `templates/base.html` for the shared header.
- Colors and overall design: edit `static/theme.css`; page layout fixes go in `static/project.css`.
- Clicks, menus, live search and wishlist behavior: edit the matching commented section in `static/app.js`.
- Laptop fields and database relationships: edit `market/models.py`. Keep migration files intact; Django uses them to update existing databases.
- Catalog photos are added in admin under each laptop's **Photos** section. Sellers add photos on the **Sell my laptop** form; uploaded files are stored in `media/`.
- URL addresses: edit `market/urls.py`; account URLs are in `market/auth_urls.py`.

For a typical page, follow this path: **URL → view → model/database → template → CSS and JavaScript**.

### A few common code marks

- `=` stores a value; `==` checks whether two values match.
- `and` means both checks must pass; `or` uses a fallback when the first value is empty.
- In JavaScript, `&&` runs code only when both sides are true, `||` supplies a fallback, and `?.` safely checks an optional value.
- `Q(first) | Q(second)` joins database search checks with OR; `+=` adds to a running total.
- `[:3]` keeps the first three results; `@login_required` blocks a page until the user signs in.

Database migration files are generated history that tells Django how the schema changed. Keep them intact when simplifying app code.

## Retailer integrations

Retailer API/feed integration is not configured because authorized affiliate access is unavailable. Laptop catalog prices are manually entered and are not guaranteed to be current. Do not treat demo prices as live retailer offers. Automatic current prices need an authorized retailer account and provider credentials.

## Datasets for Google Colab

These are starting points, not current India retail feeds. Check each dataset's terms/license and currency/collection date before training or redistributing it:

- [Kaggle Laptop Price competition data](https://www.kaggle.com/competitions/laptop-price/data) — processor, RAM, storage, GPU, screen and price fields. Competition access/rules apply.
- [Kaggle Computer Prices 2025](https://www.kaggle.com/competitions/computer-prices-2025) — larger computer/laptop pricing dataset; inspect the files and license before using.
- [Kaggle laptop pricing dataset (Huzdaria)](https://www.kaggle.com/datasets/huzdaria/laptop-pricing) — another laptop-price dataset; verify its schema and terms on the dataset page.

### A straightforward Colab workflow

1. Download a dataset CSV from its source and upload it to Colab.
2. Inspect columns, missing values, duplicates, currency and collection period. Keep the actual dataset's license with your project notes.
3. Make a simple baseline first: for example, one-hot encode CPU/GPU/brand and train a RandomForestRegressor to estimate historical price. Use a held-out split and MAE so you can explain the error in rupees.
4. Use a KNN model only after scaling numeric columns and encoding categories; explain that similar specs are matched by distance. A historical dataset cannot tell today's live offer price.
5. Save a small, trusted scikit-learn model together with its ordered `features` list (the bundled pickle format is `{"model": estimator, "features": [...]}`). Place it at the project root as `price_model.pkl` or under `ml_models/`. Review `market/ml_support.py` before connecting a different feature schema. The Finder remains usable if the model is absent.

## Deployment settings

### Deploy to Render

Push this project to GitHub, then create the service in Render from `render.yaml`.

1. In Render, choose **New > Blueprint** and select the GitHub repository.
2. Render creates the PostgreSQL database, web service and persistent media disk.
3. Build runs `pip install -r requirements.txt`, Django migrations and `collectstatic`.
4. After deployment, open the Render service shell and create an admin:

```bash
python manage.py createsuperuser
```

The configured Blueprint variables are `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_SECURE_SSL_REDIRECT=true`, and `MEDIA_ROOT`.

The project always stores its database in `db.sqlite3` beside `manage.py`. For deployment, set these environment variables at your hosting provider (never commit real values):

- `DJANGO_DEBUG=false`
- `DJANGO_SECRET_KEY` to a newly generated, private random key
- `DJANGO_ALLOWED_HOSTS` to the exact host names serving the site, comma-separated
- `DJANGO_CSRF_TRUSTED_ORIGINS` to the full HTTPS origins used by forms, if they differ from the hosts
- `DJANGO_SECURE_SSL_REDIRECT=true` after HTTPS is available at the host or trusted proxy

Production startup fails if `DJANGO_DEBUG=false` and no secret key or allowed host is set. New used-laptop listings wait for approval in Django admin. Sellers must explicitly consent to public phone display. SQLite is the only configured database.

Uploaded photo files must be stored persistently in production and served from the configured media URL by the hosting provider. Local development serves them from `media/` automatically.

## Demo laptop data

To populate the local SQLite catalog with 20 clearly tagged sample rows, run python manage.py seed_demo_laptops. These entries are for interface practice only; each price and specification is illustrative, never a live retailer offer. The command is safe to repeat and does not create duplicate demo products. Remove demo records in Django admin when ready to use verified inventory.

To preview the used-laptop page with four sample listings, run python manage.py seed_demo_used_listings. These listings are clearly marked as demos, have no seller contact, and are not offers for sale. The command is safe to repeat. To update the database schema first, run python manage.py migrate.
#   L a p t o p _ R e c o m m e n d a t i o n _ S y s t e m  
 