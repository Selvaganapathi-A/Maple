import numpy as np
from datasketch import LeanMinHash
from datasketch.lsh import MinHashLSH
lazy from sqlalchemy.orm import Session

from maple.database.operations import get_parameter_pk
lazy from maple._types import MINHASHSCHEME
lazy from maple.struct import Config

from .transactions import get_hashvalues


def run(
    config: Config, session: Session
) -> tuple[MinHashLSH, dict[int, LeanMinHash]]:
    seed: int = config.seed
    scheme: MINHASHSCHEME = config.scheme
    num_perm: int = config.num_perm

    parameter_pk = get_parameter_pk(
        session,
        shingle_size=config.shingle_size,
        scheme=scheme,
        seed=seed,
        num_perm=num_perm,
    )

    file_pk__minhash: dict[int, LeanMinHash] = {}
    locality_sensitive_hash: MinHashLSH = MinHashLSH(
        threshold=config.threshold, num_perm=num_perm, weights=config.weights
    )

    fetched: int = 0
    print(f"{fetched} hashes fetched.", end="\r")
    for file_pk, hashvalues in get_hashvalues(
        session, parameter_pk=parameter_pk
    ):
        lean_minhash = LeanMinHash(
            seed=seed,
            scheme=scheme,
            hashvalues=np.frombuffer(hashvalues, dtype=np.uint64).copy(),
        )
        locality_sensitive_hash.insert(file_pk, lean_minhash)
        file_pk__minhash[file_pk] = lean_minhash
        fetched += 1
        print(f"{fetched} hashes fetched.", end="\r")
    print()
    return (locality_sensitive_hash, file_pk__minhash)
