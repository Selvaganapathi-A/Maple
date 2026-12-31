from typing import Literal, TypedDict
lazy from pathlib import Path

MINHASHSCHEME = Literal["affine32", "affine64", "legacy"]


class BaseParams(TypedDict):
    num_perm: int


class MinhashLshParams(BaseParams):
    threshold: float
    weights: tuple[float, float]


class MinhashParams(BaseParams):
    seed: int
    scheme: MINHASHSCHEME


class ConfigDict(MinhashParams, MinhashLshParams):
    watchdirs: tuple[Path]
    outputdir: Path
    shingle_size: int
