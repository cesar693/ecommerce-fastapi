from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import schemas
from app.crud import productos as crud
from app.db.database import get_db
from app.deps.deps import require_admin

api_router = APIRouter()


@api_router.get("", response_model=list[schemas.ProductoResponse])
def listar_productos(db: Session = Depends(get_db)):
    return crud.obtener_productos(db)


@api_router.post(
    "",
    response_model=schemas.ProductoResponse,
    dependencies=[Depends(require_admin)],
    status_code=status.HTTP_201_CREATED,
)
def agregar_productos(
    producto: schemas.ProductoCreate, db: Session = Depends(get_db)
):
    try:
        return crud.crear_producto(db, producto)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error al crear producto: verifica que la categoría exista.",
        )


@api_router.put("/{producto_id}", response_model=schemas.ProductoResponse)
def actualizar_producto(
    producto_id: int, datos: schemas.ProductoCreate, db: Session = Depends(get_db)
):
    producto = crud.actualizar_producto(db, producto_id, datos)
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )
    return producto


@api_router.delete("/{producto_id}")
def eliminar_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = crud.eliminar_producto(db, producto_id)
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )
    return {"mensaje": "Producto eliminado"}