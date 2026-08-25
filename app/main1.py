from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from app.api.v1.api import api_router
from app.db.database import Base, engine
import app.models.categoria
import app.models.producto
import app.models.usuario

# Crea las tablas en PostgreSQL si no existen al iniciar la app
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FastAPI Ecommerce API",
    version="1.0.0",
    description="API modular con autenticación JWT y roles de usuario",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Permitir conexiones externas (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Monta el enrutador principal con el prefijo correcto
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "mensaje": "API en funcionamiento",
        "docs": "/docs",
    }