"""
Auth endpoints: login · refresh · me · logout · cambiar contraseña
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from datetime import datetime, timezone

from app.core.database import get_session
from app.core.security import (
    verify_password, hash_password,
    create_access_token, create_refresh_token, decode_token,
    get_current_user, require_admin,
)
from app.models.usuario import (
    Usuario, UsuarioCreate, UsuarioRead, UsuarioUpdate, TokenResponse, RolEnum
)

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
):
    user = session.exec(select(Usuario).where(Usuario.email == form.username)).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    if not user.activo:
        raise HTTPException(status_code=403, detail="Cuenta desactivada")

    user.ultimo_login = datetime.now(timezone.utc)
    session.add(user)
    session.commit()
    session.refresh(user)

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        user=UsuarioRead.model_validate(user),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    payload: dict,
    session: Session = Depends(get_session),
):
    """Recibe {"refresh_token": "..."}"""
    token = payload.get("refresh_token", "")
    data = decode_token(token)
    if data.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Token de refresco inválido")

    user = session.get(Usuario, int(data["sub"]))
    if not user or not user.activo:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        user=UsuarioRead.model_validate(user),
    )


@router.get("/me", response_model=UsuarioRead)
def me(current_user: Usuario = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UsuarioRead)
def update_me(
    data: UsuarioUpdate,
    current_user: Usuario = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if data.nombre:
        current_user.nombre = data.nombre
    if data.email:
        current_user.email = data.email
    if data.password:
        current_user.hashed_password = hash_password(data.password)
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return current_user


@router.post("/usuarios", response_model=UsuarioRead, status_code=201)
def crear_usuario(
    data: UsuarioCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin),
):
    existing = session.exec(select(Usuario).where(Usuario.email == data.email)).first()
    if existing:
        raise HTTPException(status_code=409, detail="El email ya está registrado")
    user = Usuario(
        nombre=data.nombre,
        email=data.email,
        rol=data.rol,
        hashed_password=hash_password(data.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.get("/usuarios", response_model=list[UsuarioRead])
def listar_usuarios(
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin),
):
    return session.exec(select(Usuario)).all()


@router.put("/usuarios/{user_id}", response_model=UsuarioRead)
def editar_usuario(
    user_id: int,
    data: UsuarioUpdate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin),
):
    user = session.get(Usuario, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    for field, value in data.model_dump(exclude_none=True).items():
        if field == "password":
            user.hashed_password = hash_password(value)
        else:
            setattr(user, field, value)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
