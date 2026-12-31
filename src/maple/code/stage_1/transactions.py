from sqlalchemy.dialects.sqlite import insert
lazy from sqlalchemy.orm import Session

from maple.database.models import File

lazy from .types import ArgTypeFile


def add_files(session: Session, values: list[ArgTypeFile]) -> None:
    statement = insert(File)
    session.execute(
        statement.on_conflict_do_update(
            index_elements=("path",),
            set_={
                "flag": True,
                "name": statement.excluded.name,
                "parent": statement.excluded.parent,
                "signature": statement.excluded.signature,
            },
        ).values(values)
    )
    session.commit()
