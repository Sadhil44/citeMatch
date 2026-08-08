from fastapi import FastAPI

from app.api.search import router

app = FastAPI(title="CiteMatch")
app.include_router(router)
