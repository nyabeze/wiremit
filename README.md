# Wiremit Transfer Service

A RESTful transfer service built with Django REST Framework and PostgreSQL. The application allows customers to create and manage transfers to their saved recipients, with automatic fee calculation and transfer status management.

This repository is a monorepo with two applications that run independently:

- `backend/` - the Django REST API and PostgreSQL database.
- `mobile/` - the Flutter Android application.

The Flutter app communicates with the Django backend only through its REST API endpoints (see section 6).

## 1. Technology Stack

- **Backend:** Python, Django, Django REST Framework
- **Mobile:** Flutter (Android)
- **Database:** PostgreSQL
- **API Testing:** REST Client, Pytest
- **Containerisation:** Docker and Docker Compose
- **Version Control:** Git and GitHub

## 2. Features

- Customers and recipients stored in the database.
- Transfer creation and retrieval.
- Automatic transfer fee calculation.
- Transfer cancellation.
- Customer transfer history.
- Transfer status filtering.
- Database health monitoring.
- Input validation and error handling.

## 3. Transfer Fee Calculation

Wiremit charges a 3% transfer fee, subject to a minimum fee of USD 2.

**Formula:**

`Fee = MAX(Transfer Amount × 0.03, 2.00)`

The total payable is:

`Total = Transfer Amount + Fee`

| Transfer Amount | Fee | Total |
|---:|---:|---:|
| $10.00 | $2.00 | $12.00 |
| $50.00 | $2.00 | $52.00 |
| $100.00 | $3.00 | $103.00 |
| $1,000.00 | $30.00 | $1,030.00 |

Money calculations use Python's `Decimal` type to maintain decimal precision.

## 4. Project Structure

```text
wiremit/
├── backend/
│   ├── config/            # Django settings and root URLs
│   ├── transfers/         # Models, serializers, services, views, tests
│   │   ├── migrations/
│   │   └── tests/
│   ├── database/
│   │   ├── schema.sql
│   │   ├── sample_data.sql
│   │   └── queries.sql
│   ├── manage.py
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── test.rest          # Manual API requests (VS Code REST Client)
│   ├── .env.example
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .dockerignore
│
├── mobile/                # Flutter application
│   ├── android/
│   ├── ios/
│   ├── lib/main.dart
│   ├── test/
│   └── pubspec.yaml
│
├── .gitignore
└── README.md
```

## 5. Database Design

The application uses three main database entities:

- **Customers:** Stores customer information.
- **Recipients:** Stores saved recipients associated with customers.
- **Transfers:** Stores transfer amounts, fees, totals, statuses and timestamps.

Transfer statuses:

- `PENDING`
- `PAID`
- `FAILED`
- `CANCELLED`

The database schema, sample data and reporting queries are provided in the `backend/database/` directory.

> **Note:** The SQL files use the table names `customers`, `recipients` and `transfers`. Django's migrations create the same data in tables named `transfers_customer`, `transfers_recipient` and `transfers_transfer`. Run the SQL files against a database created from `backend/database/schema.sql`, or adjust the table names to match the Django tables.

## 6. API Endpoints

Base URL: `http://127.0.0.1:8000/api`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API and database health |
| POST | `/transfers` | Creates a transfer |
| GET | `/transfers/{id}` | Retrieves a transfer |
| PATCH | `/transfers/{id}/cancel` | Cancels a pending transfer |
| GET | `/customers/{id}/transfers` | Retrieves customer transfer history |

### Create a transfer

**Request:**

`POST /api/transfers`

```json
{
  "customerId": 1,
  "recipientId": 1,
  "amount": "100.00"
}
```

**Successful response:**

```json
{
  "id": 1,
  "customerId": 1,
  "recipientId": 1,
  "amount": "100.00",
  "fee": "3.00",
  "total": "103.00",
  "status": "PENDING",
  "created_at": "2026-12-11T10:00:00Z"
}
```

### Filter transfer history

`GET /api/customers/1/transfers?status=PENDING`

Supported statuses are `PENDING`, `PAID`, `FAILED` and `CANCELLED`.

## 7. Running the Backend Locally

All backend commands are run from the `backend/` folder.

### Prerequisites

- Python 3.12 or newer.
- PostgreSQL.
- Git.
- Flutter SDK (only for the mobile app).

### Clone the repository

```bash
git clone https://github.com/nyabeze/wiremit.git
cd wiremit
```

### Create a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

Then move into the backend folder:

```bash
cd backend
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment variables

Copy `.env.example` to `.env` inside `backend/`:

```bash
cp .env.example .env
```

Then set your PostgreSQL credentials and a Django secret key in `.env`. The `.env` file is not committed to Git.

### Run migrations

```bash
python manage.py migrate
```

### Start the development server

```bash
python manage.py runserver
```

The API will be available at:

`http://127.0.0.1:8000/api/`

## 8. Running Tests

The project uses Pytest and Django REST Framework's API testing tools.

Run the complete test suite from `backend/`:

```bash
pytest -v
```

Run individual test modules:

```bash
pytest transfers/tests/test_services.py -v
pytest transfers/tests/test_serializers.py -v
pytest transfers/tests/test_api.py -v
```

The tests cover fee calculation, request validation, transfer creation, retrieval, cancellation and customer transfer history.

Manual API requests are also available in `backend/test.rest` using the VS Code REST Client extension.

## 9. Running with Docker

Ensure Docker Desktop is installed and running, and that `backend/.env` exists (see section 7). Run the Docker commands from the `backend/` folder. Docker Compose reads the database name, user, password and secret key from it, and sets the database host to `db` automatically.

Start the application and database:

```bash
docker compose up --build
```

Run database migrations:

```bash
docker compose exec api python manage.py migrate
```

Check the API:

`http://localhost:8000/api/health`

Stop the services:

```bash
docker compose down
```

PostgreSQL data is persisted using a Docker volume.

## 10. Running the Mobile App

The Flutter app lives in `mobile/` and runs independently of the backend tooling. Install the Flutter SDK and Android Studio (or the Android SDK) first, then:

```bash
cd mobile
flutter pub get
flutter devices
flutter run
```

`flutter devices` lists the connected phones and emulators. `flutter run` builds and launches the app on the selected device.

The app calls the Django API over HTTP, so start the backend first. From the Android emulator, `127.0.0.1` points to the emulator itself, so use `http://10.0.2.2:8000/api` to reach the backend running on your computer. On a physical phone, use your computer's local network IP address.

## 11. SQL Reporting Queries

The `backend/database/queries.sql` file contains the following reports:

1. Pending transfers older than one hour, including customer and recipient names.
2. Total transfer amounts and fees per customer for the current month.
3. Customers who have never sent a transfer.

## 12. Design Decisions

- **Django REST Framework:** Provides a structured approach to API development and request validation.
- **PostgreSQL:** Provides relational data storage and integrity constraints.
- **Decimal arithmetic:** Avoids floating-point inaccuracies in monetary calculations.
- **Service layer:** Separates transfer business logic from HTTP request handling.
- **Database transactions:** Helps maintain consistency when creating and cancelling transfers.
- **Automated testing:** Provides repeatable verification of the application's core functionality.

## 13. Future Improvements

Potential improvements include:

- Authentication and role-based access control.
- Pagination for transfer history.
- More comprehensive database and integration tests.
- Production deployment with a dedicated application server.
- Integration with a payment provider.
- Improved logging and monitoring.

---

**Project:** Wiremit Transfer Service  
**Assessment:** Graduate Trainee Engineering Practical