from fastapi import FastAPI
from app.database import Base, engine
from app.routers import books, fetch_gutendex, search

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Books Search Engine API")

app.include_router(books.router)
app.include_router(fetch_gutendex.router)
app.include_router(search.router)