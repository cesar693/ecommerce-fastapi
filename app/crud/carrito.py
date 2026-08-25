from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.carrito import Carrito, ItemCarrito, Pedido, ItemPedido
from app.models.producto import Producto
from app import schemas


def obtener_o_crear_carrito(db: Session, usuario_id: int) -> Carrito:
    carrito = db.query(Carrito).filter(Carrito.usuario_id == usuario_id).first()
    if not carrito:
        carrito = Carrito(usuario_id=usuario_id)
        db.add(carrito)
        db.commit()
        db.refresh(carrito)
    return carrito


def agregar_item_al_carrito(db: Session, usuario_id: int, item_in: schemas.ItemCarritoCreate):
    carrito = obtener_o_crear_carrito(db, usuario_id)
    
    # Validar que el producto exista y esté en stock
    producto = db.query(Producto).filter(Producto.id == item_in.producto_id).first()
    if not producto or not producto.en_stock:
        raise HTTPException(status_code=400, detail="Producto no disponible o sin stock")

    # Si ya está en el carrito, sumar cantidad; si no, crear item
    item_existente = db.query(ItemCarrito).filter(
        ItemCarrito.carrito_id == carrito.id,
        ItemCarrito.producto_id == item_in.producto_id
    ).first()

    if item_existente:
        item_existente.cantidad += item_in.cantidad
    else:
        nuevo_item = ItemCarrito(
            carrito_id=carrito.id,
            producto_id=item_in.producto_id,
            cantidad=item_in.cantidad
        )
        db.add(nuevo_item)

    db.commit()
    db.refresh(carrito)
    return carrito


def convertir_carrito_en_pedido(db: Session, usuario_id: int) -> Pedido:
    carrito = obtener_o_crear_carrito(db, usuario_id)
    if not carrito.items:
        raise HTTPException(status_code=400, detail="El carrito está vacío")

    total = 0.0
    items_pedido = []

    for item in carrito.items:
        # Calcular precio considerando descuento si existe
        precio_final = item.producto.precio - (item.producto.descuento or 0.0)
        total += precio_final * item.cantidad

        items_pedido.append(
            ItemPedido(
                producto_id=item.producto_id,
                cantidad=item.cantidad,
                precio_unitario=precio_final
            )
        )

    # 1. Crear el Pedido
    pedido = Pedido(usuario_id=usuario_id, total=total, estado="PAGADO")
    pedido.items = items_pedido
    db.add(pedido)

    # 2. Vaciar el Carrito
    db.query(ItemCarrito).filter(ItemCarrito.carrito_id == carrito.id).delete()

    db.commit()
    db.refresh(pedido)
    return pedido