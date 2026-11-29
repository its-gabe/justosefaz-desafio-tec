from fastapi import FastAPI

from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="API para gerenciamento de pedidos e pagamentos em sandbox.",
)


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "payflow-api",
        "environment": settings.app_env,
    }
