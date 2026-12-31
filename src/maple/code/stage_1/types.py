from typing import TypedDict


class ArgTypeFile(TypedDict):
    name: str
    path: str
    parent: str
    signature: bytes
    flag: bool
