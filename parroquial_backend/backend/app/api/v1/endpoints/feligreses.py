"""
Feligreses: CRUD + búsqueda + foto
"""
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlmodel import Session, select, or_, func
from typing import Optional
import os, uuid, shutil

from app.core.database import get_session
from app.core.security import get_current_user, require_admin_secretaria
from app.core.config import settings
from app.models.feligres import Feligres, FeligresCreate, FeligresRead, FeligresUpdate
from app.models.usuario import Usuario

router = APIRouter(prefix="/feligreses", tags=["Feligreses"])


def _generar_codigo(session: Session) -> str:
    count = session.exec(select(func.count()).select_from(Feligres)).one()
    return f"FEL-{count + 1:05d}"


@router.get("", response_model=list[FeligresRead])
def listar(
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    q: Optional[str] = None,
    activo: Optional[bool] = None,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Feligres)
    if q:
        stmt = stmt.where(
            or_(
                Feligres.nombre.ilike(f"%{q}%"),
                Feligres.apellido.ilike(f"%{q}%"),
                Feligres.email.ilike(f"%{q}%"),
                Feligres.codigo.ilike(f"%{q}%"),
            )
        )
    if activo is not None:
        stmt = stmt.where(Feligres.activo == activo)
    return session.exec(stmt.offset(skip).limit(limit)).all()


@router.get("/count")
def contar(session: Session = Depends(get_session), _: Usuario = Depends(get_current_user)):
    total = session.exec(select(func.count()).select_from(Feligres)).one()
    activos = session.exec(select(func.count()).select_from(Feligres).where(Feligres.activo == True)).one()
    return {"total": total, "activos": activos, "inactivos": total - activos}


@router.post("", response_model=FeligresRead, status_code=201)
def crear(
    data: FeligresCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    feligres = Feligres(**data.model_dump(), codigo=_generar_codigo(session))
    session.add(feligres)
    session.commit()
    session.refresh(feligres)
    return feligres


@router.get("/{fid}", response_model=FeligresRead)
def obtener(
    fid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    f = session.get(Feligres, fid)
    if not f:
        raise HTTPException(404, "Feligrés no encontrado")
    return f


@router.put("/{fid}", response_model=FeligresRead)
def actualizar(
    fid: int,
    data: FeligresUpdate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    f = session.get(Feligres, fid)
    if not f:
        raise HTTPException(404, "Feligrés no encontrado")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(f, field, value)
    session.add(f)
    session.commit()
    session.refresh(f)
    return f


@router.delete("/{fid}", status_code=204)
def eliminar(
    fid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    f = session.get(Feligres, fid)
    if not f:
        raise HTTPException(404, "Feligrés no encontrado")
    f.activo = False
    session.add(f)
    session.commit()


@router.post("/{fid}/foto")
def subir_foto(
    fid: int,
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    f = session.get(Feligres, fid)
    if not f:
        raise HTTPException(404, "Feligrés no encontrado")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise HTTPException(400, "Formato de imagen no permitido")

    upload_dir = os.path.join(settings.UPLOAD_DIR, "fotos")
    os.makedirs(upload_dir, exist_ok=True)
    filename = f"{uuid.uuid4()}{ext}"
    path = os.path.join(upload_dir, filename)

    with open(path, "wb") as out:
        shutil.copyfileobj(file.file, out)

    f.foto_url = f"/static/fotos/{filename}"
    session.add(f)
    session.commit()
    return {"foto_url": f.foto_url}
