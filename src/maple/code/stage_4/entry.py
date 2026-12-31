from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from datasketch import LeanMinHash, MinHashLSH


def run(
    file_minhash: dict[int, LeanMinHash],
    locality_sensitive_hash: MinHashLSH,
) -> set[tuple[int, int]]:
    fileid1: int
    fileid2: int
    pair: tuple[int, int]

    candidate_pairs: set[tuple[int, int]] = set()

    for _fileid1, leanminhash in file_minhash.items():
        for _fileid2 in locality_sensitive_hash.query(leanminhash):
            fileid1 = _fileid1
            fileid2 = cast("int", _fileid2)

            if fileid1 == fileid2:
                continue

            if fileid2 < fileid1:
                fileid1, fileid2 = fileid2, fileid1

            pair = (fileid1, fileid2)
            candidate_pairs.add(pair)

    print(f"{len(candidate_pairs)} candidates matched.")
    return candidate_pairs
