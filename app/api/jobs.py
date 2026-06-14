import os

from fastapi import APIRouter, UploadFile, File

from app.models.job import Job
from app.models.transaction import Transaction
from app.models.summary import JobSummary

from app.core.database import SessionLocal
from app.workers.tasks import process_csv

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/jobs/upload")
async def upload_csv(file: UploadFile = File(...)):
    db = SessionLocal()

    path = f"{UPLOAD_DIR}/{file.filename}"

    with open(path, "wb") as f:
        f.write(await file.read())

    job = Job(
        filename=file.filename,
        status="pending"
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    process_csv(job.id, path)

    return {
        "job_id": job.id,
        "status": "pending"
    }


@router.get("/jobs")
def list_jobs():
    db = SessionLocal()
    return db.query(Job).all()


@router.get("/jobs/{job_id}/status")
def job_status(job_id: int):
    db = SessionLocal()

    job = db.query(Job).filter(
        Job.id == job_id
    ).first()

    if not job:
        return {"error": "Job not found"}

    return {
        "job_id": job.id,
        "status": job.status,
        "raw_rows": job.row_count_raw,
        "clean_rows": job.row_count_clean
    }


@router.get("/jobs/{job_id}/results")
def results(job_id: int):
    db = SessionLocal()

    txns = db.query(Transaction).filter(
        Transaction.job_id == job_id
    ).all()

    summary = db.query(JobSummary).filter(
        JobSummary.job_id == job_id
    ).first()

    transactions = []

    for txn in txns:
        transactions.append({
            "txn_id": txn.txn_id,
            "merchant": txn.merchant,
            "amount": txn.amount,
            "currency": txn.currency,
            "category": txn.category,
            "is_anomaly": txn.is_anomaly,
            "anomaly_reason": txn.anomaly_reason
        })

    summary_data = None

    if summary:
        summary_data = {
            "total_spend_inr": summary.total_spend_inr,
            "total_spend_usd": summary.total_spend_usd,
            "top_merchants": summary.top_merchants,
            "anomaly_count": summary.anomaly_count,
            "narrative": summary.narrative,
            "risk_level": summary.risk_level
        }

    return {
        "job_id": job_id,
        "transactions": transactions,
        "summary": summary_data
    }