from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes.chat import router as chat_router
from app.api.routes.sources import router as sources_router
from app.api.routes.models import router as models_router
from app.api.routes.auth import router as auth_router
from app.api.routes.inventory import router as inventory_router
from app.core.config import get_settings
from app.core.di import init_dependencies
from app.database.database import create_tables


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="QueryFlow API",
        version="0.1.0",
        default_response_class=JSONResponse,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    init_dependencies(app)
    
    # Create database tables
    create_tables()

    app.include_router(auth_router, prefix="/api")
    app.include_router(chat_router, prefix="/api")
    app.include_router(sources_router, prefix="/api")
    app.include_router(models_router, prefix="/api")
    app.include_router(inventory_router, prefix="/api")

    return app


app = create_app()



