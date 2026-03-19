from fastapi import FastAPI
from .auth.routers import auth_router
from contextlib import asynccontextmanager
from .db.main import init_db
from .books.routers import book_router

@asynccontextmanager
async def life_span(app: FastAPI):
    print(f"Server is starting ... ")
    await init_db()
    yield
    print(f"Server has been stopped")

version = "v1"

app = FastAPI(
    title = "Bookly",
    description = "A REST API for a book review web service",
    version = version,
    lifespan = life_span
    )

app.include_router(
    book_router,
    prefix=f"/api/{version}/books",
    tags = ["Books"]
    )

app.include_router(
    auth_router,
    prefix = f"/api/{version}/auth",
    tags = ["Users"]
    )
