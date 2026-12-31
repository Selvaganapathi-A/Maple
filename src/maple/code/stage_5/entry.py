from decimal import Decimal

lazy from datasketch import LeanMinHash
lazy from sqlalchemy.orm import Session

from maple.code.string import compute_shingles
from maple.struct import Card, Report

from . import transactions


def run(
    session: Session,
    candidates: set[tuple[int, int]],
    file__minhash: dict[int, LeanMinHash],
) -> list[Report]:
    report_bucket: list[Report] = []
    ids: set[int] = set()
    id__parent: dict[int, str] = {}
    id__name: dict[int, str] = {}
    id__path: dict[int, str] = {}

    path__shingles: dict[str, list[bytes]] = {}

    for id1, id2 in candidates:
        ids.update((id1, id2))

    for pk, path, parent, name in transactions.get_file_paths(
        session, list(ids), buffer_size=100
    ):
        id__name[pk] = name
        id__path[pk] = path
        id__parent[pk] = parent
        path__shingles[path] = compute_shingles(path)

    for id1, id2 in candidates:
        jaccard_distance: float = file__minhash[id1].jaccard(file__minhash[id2])

        path_id1 = id__path[id1]
        path_id2 = id__path[id2]

        sh1 = path__shingles[path_id1]
        sh1_set = set(sh1)
        sh2 = path__shingles[path_id2]
        sh2_set = set(sh2)

        if (len(sh1_set) == 0) or (len(sh2_set) == 0):
            continue

        common = len(sh1 & sh2)

        a2b = common / len(sh1)
        b2a = common / len(sh2)

        diff = Decimal(abs(a2b - b2a))
        mean = Decimal((a2b + b2a) / 2)

        similarity = max((jaccard_distance, a2b, b2a))

        order = Decimal(1 - similarity)

        report_bucket.append(
            Report(
                card1=Card(
                    pk=id1,
                    path=path_id1,
                    parent=id__parent[id1],
                    name=id__name[id1],
                    shared=a2b,
                ),
                card2=Card(
                    pk=id2,
                    path=path_id2,
                    parent=id__parent[id2],
                    name=id__name[id2],
                    shared=b2a,
                ),
                similarity=similarity,
                jaccard_distance=jaccard_distance,
                order=order,
                diff=diff,
                mean=mean,
            )
        )
    report_bucket.sort(
        key=lambda x: (
            *sorted(
                (1 - x.jaccard_distance, 1 - x.card1.shared, 1 - x.card2.shared)
            ),
            x.mean,
            x.diff,
            x.card1.parent,
            x.card2.parent,
        )
    )
    return report_bucket
