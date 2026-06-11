from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional
from datetime import datetime
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.models.models import Acta, Usuario
from app.schemas.schemas import ActaCreate, ActaUpdate, ActaRead, PaginatedResponse

router = APIRouter(prefix="/actas", tags=["Actas"])


@router.get("/", response_model=PaginatedResponse)
async def listar_actas(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    tipo: Optional[str] = None,
    firmada: Optional[bool] = None,
    buscar: Optional[str] = None,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    query = select(Acta).order_by(Acta.fecha.desc())
    count_q = select(func.count(Acta.id))

    if tipo:
        query = query.where(Acta.tipo == tipo)
        count_q = count_q.where(Acta.tipo == tipo)
    if firmada is not None:
        query = query.where(Acta.firmada == firmada)
        count_q = count_q.where(Acta.firmada == firmada)
    if buscar:
        pattern = f"%{buscar}%"
        query = query.where(
            (Acta.titulo.ilike(pattern)) | (Acta.numero.ilike(pattern))
        )
        count_q = count_q.where(
            (Acta.titulo.ilike(pattern)) | (Acta.numero.ilike(pattern))
        )

    total = session.exec(count_q).one()
    items = session.exec(query.offset((page - 1) * size).limit(size)).all()

    return PaginatedResponse(
        items=[ActaRead.model_validate(a) for a in items],
        total=total, page=page, size=size,
        pages=(total + size - 1) // size,
    )


@router.post("/", response_model=ActaRead, status_code=201)
async def crear_acta(
    body: ActaCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(require_roles("admin", "parroco", "secretaria")),
):
    # Verificar número único
    existing = session.exec(select(Acta).where(Acta.numero == body.numero)).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Ya existe un acta con número {body.numero}")

    acta = Acta(**body.model_dump(), creado_por_id=current_user.id)
    session.add(acta)
    session.commit()
    session.refresh(acta)
    return acta


@router.get("/{acta_id}", response_model=ActaRead)
async def obtener_acta(
    acta_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    acta = session.get(Acta, acta_id)
    if not acta:
        raise HTTPException(status_code=404, detail="Acta no encontrada")
    return acta


@router.patch("/{acta_id}", response_model=ActaRead)
async def actualizar_acta(
    acta_id: int,
    body: ActaUpdate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    acta = session.get(Acta, acta_id)
    if not acta:
        raise HTTPException(status_code=404, detail="Acta no encontrada")
    if acta.firmada:
        raise HTTPException(status_code=400, detail="No se puede editar un acta firmada")

    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(acta, k, v)
    acta.actualizado_en = datetime.utcnow()
    session.add(acta)
    session.commit()
    session.refresh(acta)
    return acta


@router.post("/{acta_id}/firmar")
async def firmar_acta(
    acta_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    acta = session.get(Acta, acta_id)
    if not acta:
        raise HTTPException(status_code=404, detail="Acta no encontrada")
    if acta.firmada:
        raise HTTPException(status_code=400, detail="El acta ya está firmada")
    acta.firmada = True
    acta.actualizado_en = datetime.utcnow()
    session.add(acta)
    session.commit()
    return {"detail": "Acta firmada correctamente"}


@router.delete("/{acta_id}")
async def eliminar_acta(
    acta_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    acta = session.get(Acta, acta_id)
    if not acta:
        raise HTTPException(status_code=404, detail="Acta no encontrada")
    if acta.firmada:
        raise HTTPException(status_code=400, detail="No se puede eliminar un acta firmada")
    session.delete(acta)
    session.commit()
    return {"detail": "Acta eliminada"}


@router.get("/tipos/lista")
async def listar_tipos(session: Session = Depends(get_session), _=Depends(get_current_user)):
    tipos = session.exec(select(Acta.tipo).distinct()).all()
    return list(tipos)
