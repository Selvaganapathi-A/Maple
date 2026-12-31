lazy from collections.abc import Generator

from sqlalchemy import and_, literal, select
lazy from sqlalchemy.orm import Session

from maple.database.models import File, MinHashValue


def get_hashvalues(
    session: Session, parameter_pk: int, buffer_size: int = 500
) -> Generator[tuple[int, bytes]]:
    file = File.__table__.alias("fs")
    minhashvalue = MinHashValue.__table__.alias("minhashvalue")

    statement = select(minhashvalue.c.pk, minhashvalue.c.hashvalues).filter(
        and_(
            minhashvalue.c.parameter_pk == parameter_pk,
            select(literal(1))
            .filter(
                and_(file.c.flag.is_(True), file.c.pk == minhashvalue.c.file_pk)
            )
            .exists(),
        )
    )

    response = session.execute(statement)
    buffer = response.fetchmany(buffer_size)

    while len(buffer) > 0:
        yield from ((pk, hashvalues) for pk, hashvalues in buffer)
        buffer = response.fetchmany(buffer_size)
