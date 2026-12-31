import re as regex
from pathlib import Path


def compute_shingles(filepath: str, /, shingle_size: int = 7) -> set[bytes]:
    file = Path(filepath)
    charskeep: regex.Pattern[str] = regex.compile(
        r"[^0-9a-zA-Z\ \u0b80-\u0bffz]"
    )
    spaces: regex.Pattern[str] = regex.compile(r"\s\s+")
    links: regex.Pattern[str] = regex.compile(r"!?\[.*?\]\(.*\)")

    text: str = file.read_text(encoding="utf-8", newline="\n")
    # strip yaml metadata
    count_need: int = 2
    has_count = text.count("---") == count_need
    has_startswith = text.startswith("---")
    if has_count & has_startswith:
        (_prefix, _metadata, text) = text.split("---", maxsplit=2)
    # text cleaning
    text = text.strip("\n")
    text = text.strip()
    text = charskeep.sub(" ", text)
    text = spaces.sub(" ", text)
    text = links.sub(" ", text)

    words: list[str] = [
        word
        for line in text.splitlines()
        for word in line.split(" ")
        if word.strip() != ""
    ]
    words_length: int = len(words)
    return {
        " ".join(words[index : index + shingle_size]).encode("utf-8")
        for index in range(words_length - shingle_size + 1)
    }
