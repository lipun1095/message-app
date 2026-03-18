# Database Configuration
# For development, you can use SQLite by changing the database settings in settings.py
# To use PostgreSQL, make sure you have PostgreSQL running and update the credentials

# Option 1: Use SQLite for development (uncomment and comment out PostgreSQL config)
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.sqlite3",
#         "NAME": BASE_DIR / "db.sqlite3",
#     }
# }

# Option 2: Use PostgreSQL (current configuration)
# Make sure PostgreSQL is running and create the database:
# createdb messaging_db

# Start PostgreSQL on macOS:
# brew services start postgresql

# Create database user (if needed):
# createuser -s postgres
