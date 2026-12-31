lazy from collections.abc import Generator, Hashable

from sqlalchemy import select
lazy from sqlalchemy.orm import Session

from maple.database.models import File, MinHashValue


def get_file_paths(
    session: Session, pks: list[Hashable], *, buffer_size: int = 100
) -> Generator[tuple[int, str, str, str]]:
    statement = (
        select(MinHashValue.pk, File.path, File.parent, File.name)
        .join(MinHashValue, MinHashValue.file_pk == File.pk)
        .filter(MinHashValue.pk.in_(pks))
    )

    response = session.execute(statement)
    buffer = response.fetchmany(buffer_size)

    while len(buffer) > 0:
        yield from (
            (pk, path, parent, name) for pk, path, parent, name in buffer
        )
        buffer = response.fetchmany(buffer_size)
