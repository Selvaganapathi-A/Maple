lazy from pathlib import Path

from sqlalchemy import (
    CheckFirst,
    Engine,
    StaticPool,
    and_,
    create_engine,
    select,
    update,
)
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session, sessionmaker

from maple.database.models import File, Parameters
lazy from maple._types import MINHASHSCHEME

from .models import Base


def setup(
    file: Path, *, rebuild: bool = False
) -> tuple[Engine, sessionmaker[Session]]:
    engine = create_engine(
        f"sqlite:///{file.as_posix()}",
        connect_args={
            "check_same_thread": True,
            "autocommit": False,
            "cached_statements": 256,
            "isolation_level": "EXCLUSIVE",
            "timeout": 10.0,
        },
        poolclass=StaticPool,
    )
    session_local: sessionmaker[Session] = sessionmaker(
        bind=engine, autoflush=False
    )
    if rebuild:
        Base.metadata.drop_all(bind=engine, checkfirst=CheckFirst.ALL)
    Base.metadata.create_all(bind=engine, checkfirst=CheckFirst.ALL)
    return (engine, session_local)


def create_parameter(
    session: Session,
    shingle_size: int,
    scheme: MINHASHSCHEME,
    seed: int,
    num_perm: int,
) -> None:
    statement = (
        insert(Parameters)
        .values(
            shingle_size=shingle_size,
            scheme=scheme,
            seed=seed,
            num_perm=num_perm,
        )
        .on_conflict_do_nothing()
    )
    session.execute(statement)
    session.commit()


def get_parameter_pk(
    session: Session,
    shingle_size: int,
    scheme: MINHASHSCHEME,
    seed: int,
    num_perm: int,
) -> int:
    statement = select(Parameters.pk).filter(
        and_(
            Parameters.shingle_size == shingle_size,
            Parameters.scheme == scheme,
            Parameters.seed == seed,
            Parameters.num_perm == num_perm,
        )
    )
    return session.execute(statement).scalar_one()


def initialize(session: Session) -> None:
    """Invalidate Previously Cached Files."""
    statement = update(File).values(flag=False)
    session.execute(statement)
    session.commit()
