from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional
from datetime import datetime

# ==========================================
# PRODUCTOS
# ==========================================
class ProductoBase(BaseModel):
    nombre: str
    precio: float
    en_stock: bool = True
    categoria_id: int
    descuento: Optional[float] = 0.0  # Nuevo campo opcional


class ProductoCreate(ProductoBase):
    pass


class ProductoResponse(ProductoBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# CATEGORÍAS
# ==========================================
class CategoriaBase(BaseModel):
    nombre: str


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaResponse(CategoriaBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# USUARIOS
# ==========================================
class UsuarioBase(BaseModel):
    nombre: str | None = None
    email: EmailStr


class UsuarioCreate(UsuarioBase):
    password: str
    es_admin: bool = False


class UsuarioResponse(UsuarioBase):
    id: int
    es_admin: bool

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# AUTENTICACIÓN / TOKEN
# ==========================================
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str | None = None
    es_admin: bool = False

# ==========================================
# CARRITO DE COMPRAS
# ==========================================
# --- Schemas Carrito ---
class ItemCarritoCreate(BaseModel):
    producto_id: int
    cantidad: int = 1

class ItemCarritoResponse(BaseModel):
    id: int
    producto_id: int
    cantidad: int
    producto: ProductoResponse

    class Config:
        from_attributes = True

class CarritoResponse(BaseModel):
    id: int
    usuario_id: int
    items: list[ItemCarritoResponse] = []

    class Config:
        from_attributes = True

# --- Schemas Pedido ---
class ItemPedidoResponse(BaseModel):
    id: int
    producto_id: int
    cantidad: int
    precio_unitario: float

    class Config:
        from_attributes = True

class PedidoResponse(BaseModel):
    id: int
    usuario_id: int
    total: float
    estado: str
    fecha_creacion: datetime
    items: list[ItemPedidoResponse] = []

    class Config:
        from_attributes = True