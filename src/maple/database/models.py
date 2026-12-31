from sqlalchemy import (
    Boolean,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm.decl_api import DeclarativeBase

lazy from maple._types import MINHASHSCHEME


class Base(DeclarativeBase):
    pass


class Parameters(Base):
    __tablename__: str = "parameters"
    __table_args__ = (
        UniqueConstraint(
            "shingle_size", "scheme", "seed", "num_perm", name="unique_columns"
        ),
    )
    pk: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    shingle_size: Mapped[int] = mapped_column(Integer, nullable=False)
    scheme: Mapped[MINHASHSCHEME] = mapped_column(
        String(length=16, collation="RTRIM"), nullable=False
    )
    seed: Mapped[int] = mapped_column(Integer, nullable=False)
    num_perm: Mapped[int] = mapped_column(Integer, nullable=False)


class File(Base):
    __tablename__: str = "file"
    __table_args__ = (
        UniqueConstraint("path", "signature", name="unique_columns"),
    )
    pk: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    flag: Mapped[bool] = mapped_column(Boolean(), default=False, nullable=False)
    name: Mapped[str] = mapped_column(
        String(length=8192, collation="RTRIM"), nullable=False
    )
    path: Mapped[str] = mapped_column(
        String(length=8192, collation="RTRIM"), nullable=False, unique=True
    )
    parent: Mapped[str] = mapped_column(
        String(length=8192, collation="RTRIM"), nullable=False
    )
    signature: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)


class MinHashValue(Base):
    __tablename__: str = "hashvalue"
    __table_args__ = (
        UniqueConstraint("parameter_pk", "file_pk", name="unique_columns"),
    )
    pk: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    parameter_pk: Mapped[int] = mapped_column(
        ForeignKey(Parameters.pk, ondelete="CASCADE", onupdate="CASCADE")
    )
    file_pk: Mapped[int] = mapped_column(
        ForeignKey(File.pk, ondelete="CASCADE", onupdate="CASCADE")
    )
    hashvalues: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
