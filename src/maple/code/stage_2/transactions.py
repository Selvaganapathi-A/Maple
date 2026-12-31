lazy from collections.abc import Generator

from sqlalchemy import and_, literal, select
from sqlalchemy.dialects.sqlite import insert
lazy from sqlalchemy.orm import Session

from maple.database.models import File, MinHashValue

from .types import ArgTypeFile, ReturnTypeFile


def retrive_new_files(
    session: Session, parameter_pk: int, buffer_size: int = 1000
) -> Generator[ReturnTypeFile]:
    hv = MinHashValue.__table__.alias("hv")
    fs = File.__table__.alias("fs")
    statement = select(fs.c.pk, fs.c.path).filter(
        and_(
            fs.c.flag.is_(True),
            ~select(literal(1))
            .filter(
                and_(hv.c.parameter_pk == parameter_pk, fs.c.pk == hv.c.file_pk)
            )
            .exists(),
        )
    )
    result_response = session.execute(statement)
    buffer = result_response.fetchmany(buffer_size)
    while len(buffer) > 0:
        yield from (
            ReturnTypeFile(file_pk=row[0], path=row[1]) for row in buffer
        )
        buffer = result_response.fetchmany(buffer_size)


def add_files(session: Session, values: list[ArgTypeFile]) -> None:
    """statement = insert(MinHashValue).prefix_with("OR REPLACE").values(values)"""
    statement = insert(MinHashValue).values(values).on_conflict_do_nothing()
    session.execute(statement)
    session.commit()
