from sqlalchemy.orm import Session
from app.core.security import hash_password
from app.models.usuario import Usuario
from app.schemas import UsuarioCreate


def obtener_usuario_por_email(db: Session, email: str) -> Usuario | None:
    return db.query(Usuario).filter(Usuario.email == email).first()


def crear_usuario(db: Session, usuario: UsuarioCreate) -> Usuario:
    # Verificar si el email ya está registrado
    db_usuario = obtener_usuario_por_email(db, email=usuario.email)
    if db_usuario:
        raise ValueError("El correo ya se encuentra registrado")
    
    # Hashear la contraseña antes de persistir
    password_hasheada = hash_password(usuario.password)
    
    db_usuario = Usuario(
        nombre=getattr(usuario, 'nombre', None),
        email=usuario.email,
        hashed_password=password_hasheada,
        es_admin=getattr(usuario, 'es_admin', False),
    )
    db.add(db_usuario)
    db.commit()
    db.refresh(db_usuario)
    return db_usuario