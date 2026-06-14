from fastapi import FastAPI

from app.models import job
from app.models import transaction
from app.models import summary

from app.core.database import Base
from app.core.database import engine

from app.api.jobs import router

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(router)