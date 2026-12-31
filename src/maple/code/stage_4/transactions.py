lazy from collections.abc import Generator

from sqlalchemy import and_, select
lazy from sqlalchemy.orm import Session

from maple.database.models import File, MinHashValue


def get_hashvalues(
    session: Session, parameter_pk: int, buffer_size: int = 500
) -> Generator[tuple[int, bytes]]:
    statement = (
        select(MinHashValue.pk, MinHashValue.hashvalues)
        .join(File, MinHashValue.file_pk == File.pk)
        .filter(
            and_(MinHashValue.parameter_pk == parameter_pk, File.pk.is_(None))
        )
    )
    print(statement)
    response = session.execute(statement)
    buffer = response.fetchmany(buffer_size)

    while len(buffer) > 0:
        yield from ((pk, hashvalues) for pk, hashvalues in buffer)
        buffer = response.fetchmany(buffer_size)
