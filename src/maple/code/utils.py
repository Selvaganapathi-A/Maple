from itertools import count


class IdMapper[T]:
    __slots__: tuple[str, ...] = ("_counter", "_lookup", "_lookup_reverse")

    def __init__(self) -> None:
        self._counter: count[int] = count(start=0)
        self._lookup: dict[T, int] = {}
        self._lookup_reverse: list[T] = []

    def intern(self, item: T) -> int:
        index: int | None = self._lookup.get(item)
        if index is None:
            index = next(self._counter)
            self._lookup[item] = index
            self._lookup_reverse.append(item)
        return index

    def get_id(self, item: T) -> int | None:
        return self._lookup.get(item)

    def get_item(self, index: int) -> T:
        return self._lookup_reverse[index]

    def __len__(self) -> int:
        return len(self._lookup_reverse)

    def __contains__(self, item: T) -> bool:
        return item in self._lookup
