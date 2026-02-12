from fastapi import FastAPI
from app.database import Base, engine
from app.routers import books, categories_router, fetch_gutendex, search
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Books Search Engine API")

app.include_router(books.router)
app.include_router(fetch_gutendex.router)
app.include_router(search.router)
app.include_router(categories_router.router)


origins = [
    "*",   # autoriser tout (à éviter en prod)
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # domaines autorisés
    allow_credentials=True,         # cookies, sessions
    allow_methods=["*"],            # GET, POST, PUT, DELETE...
    allow_headers=["*"],            # headers autorisés
)
