lazy from pathlib import Path

lazy from ._types import MINHASHSCHEME
lazy from .struct import Config


def validate_paths(*folders: Path) -> None:
    for folder in folders:
        if not folder.exists():
            raise FileNotFoundError


def validate_minhash_params(
    shingle_size: int, num_perm: int, seed: int, scheme: MINHASHSCHEME
) -> None:
    num_perm_minimum: int = 32
    seed_low: int = 1_000_000
    seed_high: int = 100_000_000

    if shingle_size <= 1:
        raise ValueError
    if num_perm < num_perm_minimum:
        raise ValueError
    if not seed_low <= seed <= seed_high:
        raise ValueError
    if scheme not in {"affine32", "affine64", "legacy"}:
        raise ValueError


def validate_minhashlsh_params(
    threshold: float, weights: tuple[int, int]
) -> None:
    false_positive: float
    false_negative: float
    if not (0 <= threshold <= 1):
        raise ValueError
    (false_positive, false_negative) = weights
    if false_positive + false_negative != 1:
        raise ValueError
    if not (0 <= false_positive <= 1):
        raise ValueError
    if not (0 <= false_negative <= 1):
        raise ValueError


def validate(config: Config) -> None:
    validate_paths(*config.watchdirs)
    validate_paths(config.outputdir)
    validate_minhash_params(
        config.shingle_size, config.num_perm, config.seed, config.scheme
    )
    validate_minhashlsh_params(config.threshold, config.weights)
