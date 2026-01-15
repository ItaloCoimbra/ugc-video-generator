from fastapi import APIRouter
from app.api import generate, jobs, avatars, niches

api_router = APIRouter(prefix="/api")

api_router.include_router(generate.router, tags=["Generate"])
api_router.include_router(jobs.router, tags=["Jobs"])
api_router.include_router(avatars.router, tags=["Avatars"])
api_router.include_router(niches.router, tags=["Niches"])
