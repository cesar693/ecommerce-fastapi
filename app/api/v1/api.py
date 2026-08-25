from fastapi import APIRouter
from app.api.v1 import auth, productos, categorias, carrito, pedidos

api_router = APIRouter()

api_router.include_router(auth.api_router, prefix="/auth", tags=["auth"])
api_router.include_router(productos.api_router, prefix="/productos", tags=["productos"])
api_router.include_router(categorias.api_router, prefix="/categorias", tags=["categorias"])
api_router.include_router(carrito.api_router, prefix="/carrito", tags=["Carrito de Compras"])
api_router.include_router(pedidos.api_router, prefix="/pedidos", tags=["Pedidos"])