from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from datetime import datetime, timezone
from app.core.database import get_session
from app.core.security import (
    verify_password, hash_password, create_access_token,
    create_refresh_token, decode_token, get_current_user, require_roles
)
from app.models.models import Usuario
from app.schemas.schemas import (
    TokenResponse, RefreshRequest, UsuarioCreate, UsuarioRead, ChangePasswordRequest
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    user = session.exec(select(Usuario).where(Usuario.email == form.username)).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    if not user.activo:
        raise HTTPException(status_code=403, detail="Usuario inactivo")

    user.ultimo_acceso = datetime.now(timezone.utc)
    session.add(user)
    session.commit()

    return TokenResponse(
        access_token=create_access_token({"sub": str(user.id)}),
        refresh_token=create_refresh_token({"sub": str(user.id)}),
        rol=user.rol,
        nombre=f"{user.nombre} {user.apellidos}",
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    body: RefreshRequest,
    session: Session = Depends(get_session)
):
    payload = decode_token(body.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Token de tipo incorrecto")
    user = session.get(Usuario, int(payload["sub"]))
    if not user or not user.activo:
        raise HTTPException(status_code=401, detail="Usuario no válido")

    return TokenResponse(
        access_token=create_access_token({"sub": str(user.id)}),
        refresh_token=create_refresh_token({"sub": str(user.id)}),
        rol=user.rol,
        nombre=f"{user.nombre} {user.apellidos}",
    )


@router.get("/me", response_model=UsuarioRead)
async def get_me(current_user: Usuario = Depends(get_current_user)):
    return current_user


@router.post("/register", response_model=UsuarioRead, status_code=201)
async def register(
    body: UsuarioCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    existing = session.exec(select(Usuario).where(Usuario.email == body.email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email ya registrado")

    user = Usuario(
        nombre=body.nombre,
        apellidos=body.apellidos,
        email=body.email,
        password_hash=hash_password(body.password),
        rol=body.rol,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.post("/cambiar-password")
async def change_password(
    body: ChangePasswordRequest,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    if not verify_password(body.password_actual, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Contraseña actual incorrecta")
    current_user.password_hash = hash_password(body.password_nuevo)
    session.add(current_user)
    session.commit()
    return {"detail": "Contraseña actualizada"}
