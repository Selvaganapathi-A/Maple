from itertools import batched
lazy from concurrent.futures import Executor

lazy from sqlalchemy.orm import Session

from maple.database.operations import create_parameter, get_parameter_pk
lazy from maple._types import MINHASHSCHEME
lazy from maple.struct import Config

from . import code, transactions


def run(
    config: Config, session: Session, processpoolexecutor: Executor
) -> None:
    num_perm: int = config.num_perm
    seed: int = config.seed
    scheme: MINHASHSCHEME = config.scheme
    shingle_size: int = config.shingle_size

    create_parameter(
        session,
        shingle_size=shingle_size,
        scheme=scheme,
        seed=seed,
        num_perm=num_perm,
    )
    parameter_pk = get_parameter_pk(
        session,
        shingle_size=shingle_size,
        scheme=scheme,
        seed=seed,
        num_perm=num_perm,
    )

    minhashed: int = 0
    print(f"{minhashed} files minhash computed.", end="\r")
    for batch in batched(
        transactions.retrive_new_files(session, parameter_pk, buffer_size=100),
        n=100,
        strict=False,
    ):
        args = tuple(
            (
                parameter_pk,
                item["file_pk"],
                item["path"],
                num_perm,
                seed,
                scheme,
                shingle_size,
            )
            for item in batch
        )
        result: list[code.ArgTypeFile] = list(
            processpoolexecutor.map(code.compute_minhash_wrapper, args)
        )
        transactions.add_files(session, result)
        minhashed += len(args)
        print(f"{minhashed} files minhash computed.", end="\r")
    print()
