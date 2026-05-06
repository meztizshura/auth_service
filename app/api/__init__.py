from fastapi import APIRouter
from .auth import router as auth_router
from .resources import router as resources_router
router = APIRouter()

# app/api/__init__.py
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(resources_router, prefix="/resources", tags=["resources"])
