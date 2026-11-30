from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.orders import router as orders_router
from app.api.routes.payments import router as payments_router
from app.api.routes.products import router as products_router
from app.core.config import settings

openapi_tags = [
    {
        "name": "products",
        "description": "Catálogo de produtos disponíveis para compra.",
    },
    {
        "name": "orders",
        "description": "Criação e consulta de pedidos com total calculado pelo sistema.",
    },
    {
        "name": "payments",
        "description": "Criação, consulta, sincronização e confirmação de cobranças de teste.",
    },
    {
        "name": "dashboard",
        "description": "Indicadores gerais e evolução diária das cobranças.",
    },
    {
        "name": "system",
        "description": "Verificação de disponibilidade da aplicação.",
    },
]

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "Serviço de demonstração para venda de produtos, criação de pedidos, "
        "cobranças em ambiente de testes e acompanhamento de resultados. "
        "Nenhuma operação movimenta dinheiro real."
    ),
    openapi_tags=openapi_tags,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(payments_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")


@app.get(
    "/health",
    tags=["system"],
    summary="Verificar disponibilidade",
    description="Confirma que o serviço está funcionando.",
)
async def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "payflow-api",
        "environment": settings.app_env,
    }
