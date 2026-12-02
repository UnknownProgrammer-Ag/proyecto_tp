from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routes.libro_routes import router as libro_router
from app.routes.retiro_routes import router as retiro_router
from app.routes.socio_routes import router as socio_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Crea las tablas de libreria.db si no existen
    init_db()
    yield


app = FastAPI(
    title="Libreria API (MVC)",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(socio_router)
app.include_router(libro_router)
app.include_router(retiro_router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
