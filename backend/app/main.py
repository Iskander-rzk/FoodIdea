from fastapi import FastAPI


from app.api.routers.health import router as health_router
from app.api.routers.recipes import router as recipes_router
from app.api.routers.auth import router as auth_router
from app.api.routers.users import router as users_router
from app.api.routers.profiles import router as profiles_router

app = FastAPI(
    title="FoodIdea API",
    description="API для персонализированного формирования рациона питания",
    version="0.1.0"
)
app.include_router(health_router)
app.include_router(recipes_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(profiles_router)
