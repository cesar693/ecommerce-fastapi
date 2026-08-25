from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.db.database import Base


class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True, index=True)
    precio = Column(Float, nullable=False)
    en_stock = Column(Boolean, default=True)
    descuento = Column(Float, default=0.0, nullable=True)
    categoria_id = Column(Integer, ForeignKey("categoria.id"), nullable=False)

    categoria = relationship("Categoria", back_populates="productos")