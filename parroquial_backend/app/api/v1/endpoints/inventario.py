from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional
from datetime import datetime
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.models.models import ItemInventario, CategoriaInventario, EstadoInventarioEnum
from app.schemas.schemas import (
    ItemInventarioCreate, ItemInventarioUpdate, ItemInventarioRead,
    CategoriaInventarioCreate, PaginatedResponse
)

router = APIRouter(prefix="/inventario", tags=["Inventario"])


@router.get("/categorias")
async def listar_categorias(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    return session.exec(select(CategoriaInventario)).all()


@router.post("/categorias", status_code=201)
async def crear_categoria(
    body: CategoriaInventarioCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    cat = CategoriaInventario(**body.model_dump())
    session.add(cat)
    session.commit()
    session.refresh(cat)
    return cat


@router.get("/items", response_model=PaginatedResponse)
async def listar_items(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    buscar: Optional[str] = None,
    estado: Optional[EstadoInventarioEnum] = None,
    categoria_id: Optional[int] = None,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    query = select(ItemInventario)
    count_q = select(func.count(ItemInventario.id))

    if buscar:
        pattern = f"%{buscar}%"
        query = query.where(ItemInventario.nombre.ilike(pattern))
        count_q = count_q.where(ItemInventario.nombre.ilike(pattern))
    if estado:
        query = query.where(ItemInventario.estado == estado)
        count_q = count_q.where(ItemInventario.estado == estado)
    if categoria_id:
        query = query.where(ItemInventario.categoria_id == categoria_id)
        count_q = count_q.where(ItemInventario.categoria_id == categoria_id)

    total = session.exec(count_q).one()
    items = session.exec(query.offset((page - 1) * size).limit(size)).all()

    return PaginatedResponse(
        items=[ItemInventarioRead.model_validate(i) for i in items],
        total=total, page=page, size=size,
        pages=(total + size - 1) // size,
    )


@router.post("/items", response_model=ItemInventarioRead, status_code=201)
async def crear_item(
    body: ItemInventarioCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    item = ItemInventario(**body.model_dump())
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.get("/items/{item_id}", response_model=ItemInventarioRead)
async def obtener_item(
    item_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    item = session.get(ItemInventario, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    return item


@router.patch("/items/{item_id}", response_model=ItemInventarioRead)
async def actualizar_item(
    item_id: int,
    body: ItemInventarioUpdate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    item = session.get(ItemInventario, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    item.actualizado_en = datetime.utcnow()
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/items/{item_id}")
async def eliminar_item(
    item_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    item = session.get(ItemInventario, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    item.estado = EstadoInventarioEnum.baja
    item.actualizado_en = datetime.utcnow()
    session.add(item)
    session.commit()
    return {"detail": "Item dado de baja"}


@router.get("/estadisticas")
async def estadisticas_inventario(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    total = session.exec(select(func.count(ItemInventario.id))).one()
    por_estado = session.exec(
        select(ItemInventario.estado, func.count(ItemInventario.id).label("cantidad"))
        .group_by(ItemInventario.estado)
    ).all()
    valor_total = session.exec(
        select(func.coalesce(func.sum(ItemInventario.valor_estimado), 0.0))
    ).one()

    return {
        "total_items": total,
        "valor_total_estimado": float(valor_total),
        "por_estado": [{"estado": r[0], "cantidad": r[1]} for r in por_estado],
    }
