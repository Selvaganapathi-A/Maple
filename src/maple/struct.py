lazy from collections.abc import Hashable
lazy from decimal import Decimal
lazy from pathlib import Path

import attrs

lazy from ._types import MINHASHSCHEME


@attrs.define(slots=True, frozen=True, kw_only=True)
class Config:
    watchdirs: tuple[Path]
    outputdir: Path
    shingle_size: int
    num_perm: int
    seed: int
    scheme: MINHASHSCHEME
    threshold: float
    weights: tuple[int, int]


@attrs.define(slots=True, frozen=True, kw_only=True)
class Card:
    pk: Hashable
    path: str
    parent: str
    name: str
    shared: float


@attrs.define(slots=True, frozen=True, kw_only=True)
class Report:
    card1: Card
    card2: Card
    similarity: float
    jaccard_distance: float
    order: Decimal
    diff: Decimal
    mean: Decimal
