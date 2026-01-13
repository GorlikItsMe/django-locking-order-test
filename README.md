# Django locking order test

Based on Django ticket #27193: https://code.djangoproject.com/ticket/27193

As you can see in `testapp/tests.py` when you add `order_by('id')` there is no deadlock.

## Setup

1. **Create and activate virtual environment**:

   ```bash
   python -m venv .venv
   .venv\Scripts\Activate.ps1  # Windows PowerShell
   # or: source .venv/bin/activate  # macOS/Linux
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Start PostgreSQL database**:

   ```bash
   docker-compose up -d
   ```

4. **Run migrations**:

   ```bash
   python manage.py migrate
   ```

5. **Run the development server**:

   ```bash
   python manage.py runserver
   ```

   Server available at `http://127.0.0.1:8000/`

## Database

PostgreSQL credentials:

- Database: postgres
- User: postgres
- Password: postgres
- Host: localhost
- Port: 5432

Stop database: `docker-compose down`  
Stop and remove data: `docker-compose down -v`
