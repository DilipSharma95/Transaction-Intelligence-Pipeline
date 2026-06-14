# Transaction Intelligence Pipeline

## Features

- CSV Upload API
- Transaction Cleaning
- Categorization
- Currency Segregation
- Anomaly Detection
- Summary Generation
- SQLite Storage
- FastAPI REST APIs

## Run Locally

### Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Start Server

```bash
python -m uvicorn app.main:app --reload
```

### Swagger

http://127.0.0.1:8000/docs

## API Endpoints

POST /jobs/upload

GET /jobs

GET /jobs/{id}/status

GET /jobs/{id}/results

## Database

SQLite

database.db

## Anomaly Logic

Transaction amount greater than 3x account median is flagged as anomaly.
