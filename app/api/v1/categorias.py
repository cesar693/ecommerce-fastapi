from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, status, HTTPException
from app.deps.deps import get_current_user
from app.models.usuario import Usuario
from app import schemas
from app.crud import categoria as crud
from app.db.database import get_db

api_router = APIRouter()


@api_router.post("", response_model=schemas.CategoriaResponse, status_code=status.HTTP_201_CREATED)
def crear_categoria(
    categoria_in: schemas.CategoriaCreate,
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(get_current_user)
):
    if not usuario_actual.es_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permisos insuficientes. Se requiere rol de Administrador."
        )
    return crud.categoria.crear_categoria(db, categoria_in)


@api_router.get("", response_model=list[schemas.CategoriaResponse])
def listar_categoria(db: Session = Depends(get_db)):
    return crud.obtener_categorias(db)