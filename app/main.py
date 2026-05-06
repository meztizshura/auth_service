from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from app.api import router
from app.db.init_db import init_db
from app.db.session import engine, Base, AsyncSessionLocal


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    db = AsyncSessionLocal()
    try:
        await init_db(db)
    finally:
        await db.close()

    yield


def init_app() -> FastAPI:
    app = FastAPI(title="Auth System", lifespan=lifespan)
    app.include_router(router)
    return app



if __name__ == "__main__":
    app = init_app()
    uvicorn.run(app, host="0.0.0.0", port=8000)
