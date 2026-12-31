from typing import TypedDict


class ReturnTypeFile(TypedDict):
    file_pk: int
    path: str


class ArgTypeFile(TypedDict):
    parameter_pk: int
    file_pk: int
    hashvalues: bytes
