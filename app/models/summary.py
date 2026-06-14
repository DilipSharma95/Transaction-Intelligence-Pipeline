from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import JSON
from sqlalchemy import ForeignKey

from app.core.database import Base


class JobSummary(Base):

    __tablename__ = "summaries"

    id = Column(Integer, primary_key=True)

    job_id = Column(
        Integer,
        ForeignKey("jobs.id")
    )

    total_spend_inr = Column(String)

    total_spend_usd = Column(String)

    top_merchants = Column(JSON)

    anomaly_count = Column(Integer)

    narrative = Column(String)

    risk_level = Column(String)