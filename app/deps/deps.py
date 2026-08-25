from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import verificar_token
from app.crud import usuario as crud_usuario
from app.db.database import get_db
from app.models.usuario import Usuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    cred_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No autenticado o token inválido",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = verificar_token(token)
        if payload is None:
            raise cred_exc

        email: str | None = payload.get("sub")
        if email is None:
            raise cred_exc

    except Exception:
        raise cred_exc

    user = crud_usuario.obtener_usuario_por_email(db, email=email)
    if user is None:
        raise cred_exc

    return user


def require_admin(current_user: Usuario = Depends(get_current_user)) -> Usuario:
    if not current_user.es_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No autorizado: se requiere rol de administrador",
        )
    return current_user