from datetime import datetime
import json

from app.core.celery_app import celery
from app.core.database import SessionLocal

from app.models.job import Job
from app.models.transaction import Transaction
from app.models.summary import JobSummary

from app.services.csv_processor import clean_csv
from app.services.anomaly_detector import detect_anomalies
from app.services.llm_service import generate_summary


@celery.task
def process_csv(job_id, file_path):

    db = SessionLocal()

    try:

        job = db.query(Job).get(job_id)

        job.status = "processing"

        db.commit()

        df, raw_rows, clean_rows = clean_csv(
            file_path
        )

        anomalies = detect_anomalies(df)

        for idx, row in df.iterrows():

            is_anomaly = idx in anomalies

            reason = (
                ",".join(
                    anomalies[idx]
                )
                if is_anomaly
                else None
            )

            txn = Transaction(

                job_id=job_id,

                txn_id=str(
                    row.get("txn_id")
                ),

                date=str(
                    row.get("date")
                ),

                merchant=str(
                    row.get("merchant")
                ),

                amount=float(
                    row.get("amount")
                ),

                currency=str(
                    row.get("currency")
                ),

                status=str(
                    row.get("status")
                ),

                category=str(
                    row.get("category")
                ),

                account_id=str(
                    row.get("account_id")
                ),

                is_anomaly=is_anomaly,

                anomaly_reason=reason
            )

            db.add(txn)

        db.commit()

        summary_text = generate_summary(
            df
        )

        try:

            summary_json = json.loads(
                summary_text
            )

        except:

            summary_json = {
                "top_merchants": [],
                "anomaly_count": len(
                    anomalies
                ),
                "narrative":
                    "LLM failed",
                "risk_level":
                    "medium"
            }

        summary = JobSummary(

            job_id=job_id,

            total_spend_inr=str(
                df[
                    df["currency"]
                    == "INR"
                ]["amount"].sum()
            ),

            total_spend_usd=str(
                df[
                    df["currency"]
                    == "USD"
                ]["amount"].sum()
            ),

            top_merchants=
            summary_json.get(
                "top_merchants",
                []
            ),

            anomaly_count=
            summary_json.get(
                "anomaly_count",
                0
            ),

            narrative=
            summary_json.get(
                "narrative",
                ""
            ),

            risk_level=
            summary_json.get(
                "risk_level",
                "medium"
            )
        )

        db.add(summary)

        job.status = "completed"

        job.row_count_raw = raw_rows

        job.row_count_clean = clean_rows

        job.completed_at = datetime.utcnow()

        db.commit()

    except Exception as e:

        job = db.query(Job).get(job_id)

        job.status = "failed"

        job.error_message = str(e)

        db.commit()

        raise