"""
Seed inicial: crea usuario admin y datos de demostración.
Ejecutar: python -m app.utils.seed
"""
from sqlmodel import Session, select
from app.core.database import engine, create_db_and_tables
from app.core.security import hash_password
from app.models.models import (
    Usuario, Feligres, Sacramento, Grupo, MiembroGrupo,
    CategoriaFinanciera, MovimientoFinanciero, CategoriaInventario, ItemInventario,
    RolEnum, SacramentoEnum, TipoGrupoEnum, TipoMovimientoEnum, EstadoInventarioEnum
)
from datetime import date, timedelta
import random


def seed():
    create_db_and_tables()

    with Session(engine) as session:
        # ── Usuarios ──────────────────────────────────────────────────────────
        if not session.exec(select(Usuario).where(Usuario.email == "admin@parroquia.mx")).first():
            usuarios = [
                Usuario(nombre="Administrador", apellidos="Sistema", email="admin@parroquia.mx",
                        password_hash=hash_password("admin123"), rol=RolEnum.admin),
                Usuario(nombre="Juan", apellidos="Párroco", email="parroco@parroquia.mx",
                        password_hash=hash_password("parroco123"), rol=RolEnum.parroco),
                Usuario(nombre="María", apellidos="Secretaria", email="secretaria@parroquia.mx",
                        password_hash=hash_password("sec123"), rol=RolEnum.secretaria),
                Usuario(nombre="Ana", apellidos="Catequista", email="catequista@parroquia.mx",
                        password_hash=hash_password("cat123"), rol=RolEnum.catequista),
            ]
            for u in usuarios:
                session.add(u)
            session.commit()
            print("✅ Usuarios creados")

        # ── Feligreses ────────────────────────────────────────────────────────
        if session.exec(select(Feligres)).first() is None:
            nombres = ["Carlos", "Laura", "Miguel", "Sofia", "Jorge", "Ana", "Luis", "Carmen",
                       "Roberto", "Patricia", "Fernando", "Isabel", "Eduardo", "Rosa", "Héctor"]
            apellidos = ["García", "Martínez", "López", "Sánchez", "Ramírez", "Torres", "Flores",
                         "Rivera", "Morales", "Cruz", "Jiménez", "Reyes", "Hernández", "Pérez"]

            feligreses = []
            for i in range(30):
                f = Feligres(
                    nombre=random.choice(nombres),
                    apellidos=f"{random.choice(apellidos)} {random.choice(apellidos)}",
                    fecha_nacimiento=date(random.randint(1960, 2010), random.randint(1, 12), random.randint(1, 28)),
                    telefono=f"951{random.randint(1000000, 9999999)}",
                    colonia=random.choice(["Centro", "Jalatlaco", "San Felipe", "Santa Lucía", "Reforma"]),
                    activo=True,
                )
                session.add(f)
                feligreses.append(f)
            session.commit()

            # Sacramentos
            for f in feligreses[:20]:
                session.refresh(f)
                s = Sacramento(
                    feligres_id=f.id,
                    tipo=SacramentoEnum.bautismo,
                    fecha=f.fecha_nacimiento + timedelta(days=random.randint(30, 120)),
                    lugar="Parroquia San Juan Bautista",
                    ministro="P. Juan Pérez",
                )
                session.add(s)
            for f in feligreses[:10]:
                s = Sacramento(
                    feligres_id=f.id,
                    tipo=SacramentoEnum.primera_comunion,
                    fecha=date(random.randint(2005, 2020), 5, random.randint(1, 28)),
                    lugar="Parroquia San Juan Bautista",
                )
                session.add(s)
            session.commit()
            print("✅ Feligreses y sacramentos creados")

        # ── Grupos ────────────────────────────────────────────────────────────
        if session.exec(select(Grupo)).first() is None:
            grupos_data = [
                Grupo(nombre="Grupo Juvenil", tipo=TipoGrupoEnum.juvenil, lider_nombre="Pedro Ramos",
                      dia_reunion="Sábado", hora_reunion="18:00", lugar_reunion="Salón parroquial"),
                Grupo(nombre="Catequesis Bautismo", tipo=TipoGrupoEnum.catequesis, lider_nombre="Ana Catequista",
                      dia_reunion="Martes", hora_reunion="17:00", lugar_reunion="Aula 1"),
                Grupo(nombre="Coro Parroquial", tipo=TipoGrupoEnum.coro, lider_nombre="María López",
                      dia_reunion="Domingo", hora_reunion="10:00", lugar_reunion="Coro"),
                Grupo(nombre="Consejo Pastoral", tipo=TipoGrupoEnum.parroquial, lider_nombre="P. Juan",
                      dia_reunion="Primer lunes del mes", hora_reunion="19:00"),
            ]
            for g in grupos_data:
                session.add(g)
            session.commit()
            print("✅ Grupos creados")

        # ── Finanzas ──────────────────────────────────────────────────────────
        if session.exec(select(CategoriaFinanciera)).first() is None:
            cats = [
                CategoriaFinanciera(nombre="Diezmos", tipo=TipoMovimientoEnum.ingreso),
                CategoriaFinanciera(nombre="Limosnas", tipo=TipoMovimientoEnum.ingreso),
                CategoriaFinanciera(nombre="Servicios", tipo=TipoMovimientoEnum.ingreso),
                CategoriaFinanciera(nombre="Mantenimiento", tipo=TipoMovimientoEnum.egreso),
                CategoriaFinanciera(nombre="Servicios Básicos", tipo=TipoMovimientoEnum.egreso),
                CategoriaFinanciera(nombre="Material Catequesis", tipo=TipoMovimientoEnum.egreso),
            ]
            for c in cats:
                session.add(c)
            session.commit()

            # Movimientos de los últimos 6 meses
            hoy = date.today()
            for i in range(60):
                fecha = hoy - timedelta(days=random.randint(0, 180))
                tipo = random.choice([TipoMovimientoEnum.ingreso, TipoMovimientoEnum.egreso])
                monto = round(random.uniform(100, 5000), 2)
                conceptos_i = ["Diezmo dominical", "Colecta especial", "Bautismo", "Matrimonio", "Misa"]
                conceptos_e = ["Pago luz", "Material oficina", "Reparación", "Flores altar", "Limpieza"]
                concepto = random.choice(conceptos_i if tipo == TipoMovimientoEnum.ingreso else conceptos_e)
                m = MovimientoFinanciero(tipo=tipo, concepto=concepto, monto=monto, fecha=fecha)
                session.add(m)
            session.commit()
            print("✅ Finanzas creadas")

        # ── Inventario ────────────────────────────────────────────────────────
        if session.exec(select(ItemInventario)).first() is None:
            cat_inv = CategoriaInventario(nombre="Ornamentos Litúrgicos")
            cat_inv2 = CategoriaInventario(nombre="Mobiliario")
            cat_inv3 = CategoriaInventario(nombre="Equipamiento")
            session.add_all([cat_inv, cat_inv2, cat_inv3])
            session.commit()
            session.refresh(cat_inv)

            items = [
                ItemInventario(nombre="Cáliz dorado", categoria_id=cat_inv.id, cantidad=3,
                               estado=EstadoInventarioEnum.bueno, valor_estimado=1500.0),
                ItemInventario(nombre="Alba sacerdotal", categoria_id=cat_inv.id, cantidad=5,
                               estado=EstadoInventarioEnum.bueno, valor_estimado=800.0),
                ItemInventario(nombre="Misal Romano", categoria_id=cat_inv.id, cantidad=2,
                               estado=EstadoInventarioEnum.regular, valor_estimado=600.0),
                ItemInventario(nombre="Sillas", categoria_id=cat_inv2.id, cantidad=200,
                               estado=EstadoInventarioEnum.regular, valor_estimado=150.0),
                ItemInventario(nombre="Proyector", categoria_id=cat_inv3.id, cantidad=1,
                               estado=EstadoInventarioEnum.bueno, valor_estimado=8000.0),
            ]
            for item in items:
                session.add(item)
            session.commit()
            print("✅ Inventario creado")

        print("\n🎉 Seed completado")
        print("   admin@parroquia.mx / admin123")
        print("   parroco@parroquia.mx / parroco123")
        print("   secretaria@parroquia.mx / sec123")
        print("   catequista@parroquia.mx / cat123")


if __name__ == "__main__":
    seed()
