from itertools import batched

from datasketch.minhash import MinHash

from maple.code.string import compute_shingles
lazy from maple._types import MINHASHSCHEME

lazy from .types import ArgTypeFile


def compute_minhash(
    filepath: str,
    /,
    num_perm: int,
    seed: int,
    scheme: MINHASHSCHEME,
    *,
    shingle_size: int = 7,
) -> bytes:
    shingles: set[bytes] = set(
        compute_shingles(filepath, shingle_size=shingle_size)
    )

    minhash: MinHash = MinHash(num_perm=num_perm, seed=seed, scheme=scheme)

    for batch in batched(shingles, n=256, strict=False):
        minhash.update_batch(batch)
    return minhash.hashvalues.tobytes()


def compute_minhash_wrapper(
    args: tuple[int, int, str, int, int, MINHASHSCHEME, int],
) -> ArgTypeFile:
    parameter_pk: int
    file_pk: int
    filepath: str
    num_perm: int
    seed: int
    scheme: MINHASHSCHEME
    shingle_size: int
    (parameter_pk, file_pk, filepath, num_perm, seed, scheme, shingle_size) = (
        args
    )
    return {
        "parameter_pk": parameter_pk,
        "file_pk": file_pk,
        "hashvalues": compute_minhash(
            filepath,
            num_perm=num_perm,
            seed=seed,
            scheme=scheme,
            shingle_size=shingle_size,
        ),
    }
