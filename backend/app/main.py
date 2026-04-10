from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db
from app.routers import health, reservoirs, recommendations


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="StillWater Tips API", version="0.1.0", lifespan=lifespan)
app.include_router(health.router)
app.include_router(reservoirs.router)
app.include_router(recommendations.router)
