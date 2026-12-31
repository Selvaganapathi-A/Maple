from itertools import batched
lazy from concurrent.futures import Executor

lazy from sqlalchemy.orm import Session

lazy from maple.struct import Config

from .code import compute, iter_paths
from .transactions import add_files
from .types import ArgTypeFile


def run(
    config: Config, session: Session, processpoolexecutor: Executor
) -> None:
    found: int = 0
    print(f"{found} files hashed.", end="\r")
    for batch in batched(iter_paths(*config.watchdirs), n=100, strict=False):
        items = processpoolexecutor.map(compute, batch)
        items_mappings = [
            ArgTypeFile(
                name=item[0],
                parent=item[1],
                path=item[2],
                signature=item[3],
                flag=True,
            )
            for item in items
        ]
        add_files(session=session, values=items_mappings)
        found += len(items_mappings)
        print(f"{found} files hashed.", end="\r")
    print()
