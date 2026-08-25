from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app import schemas, crud
from app.deps.deps import get_current_user as obtener_usuario_actual
from app.models.usuario import Usuario
from app.models.carrito import Pedido

api_router = APIRouter()

@api_router.post("/checkout", response_model=schemas.PedidoResponse, status_code=status.HTTP_201_CREATED)
def realizar_pedido_desde_carrito(
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)
):
    return crud.carrito.convertir_carrito_en_pedido(db, usuario_id=usuario_actual.id)

@api_router.get("", response_model=list[schemas.PedidoResponse])
def listar_mis_pedidos(
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)
):
    return db.query(Pedido).filter(Pedido.usuario_id == usuario_actual.id).order_by(Pedido.fecha_creacion.desc()).all()