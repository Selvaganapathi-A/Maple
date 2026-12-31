import hashlib
lazy from collections.abc import Generator
lazy from pathlib import Path

CHUNK = 64 * 1024


def iter_paths(*folders: Path) -> Generator[Path]:
    seen: set[Path] = set()
    suffices: set[str] = {".md", ".txt"}

    for folder in folders:
        for file in folder.glob("**/*"):
            if file in seen:
                continue
            if file.suffix.lower() in suffices:
                seen.add(file)
                yield file


def quick_hash(path: Path) -> bytes:
    """
    Fast hash using the first 64KB of the file.
    Used as a collision filter.
    """
    h = hashlib.blake2b(digest_size=8)

    with path.open("rb") as f:
        h.update(f.read(CHUNK))

    return h.digest()


def full_hash(path: Path) -> bytes:
    """
    Full file hash used only if quick hashes collide.
    """
    # 16 * 8 = 128 bits of digest size
    h = hashlib.blake2b(digest_size=16)

    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)

    return h.digest()


def compute(file: Path) -> tuple[str, str, str, bytes]:
    return (
        file.stem,
        file.parent.as_posix(),
        file.as_posix(),
        full_hash(file),
    )
