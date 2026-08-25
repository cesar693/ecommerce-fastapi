from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app import schemas, crud
from app.deps.deps import get_current_user as obtener_usuario_actual
from app.models.usuario import Usuario

api_router = APIRouter()

@api_router.get("", response_model=schemas.CarritoResponse)
def ver_mi_carrito(
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)
):
    return crud.carrito.obtener_o_crear_carrito(db, usuario_id=usuario_actual.id)

@api_router.post("/items", response_model=schemas.CarritoResponse, status_code=status.HTTP_201_CREATED)
def agregar_producto_al_carrito(
    item_in: schemas.ItemCarritoCreate,
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)
):
    return crud.carrito.agregar_item_al_carrito(db, usuario_id=usuario_actual.id, item_in=item_in)