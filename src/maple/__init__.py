from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

lazy from datasketch.lean_minhash import LeanMinHash
lazy from datasketch.lsh import MinHashLSH
lazy from sqlalchemy.orm import Session, sessionmaker

from .cli_arg_parse import parser_cli_args
from .cli_arg_validator import validate
from .code import stage_1, stage_2, stage_3, stage_4, stage_5, stage_6
from .database import operations
lazy from .struct import Config


def init(config: Config, session_local: sessionmaker[Session]) -> None:

    fileid_minhash: dict[int, LeanMinHash] = {}
    locality_sensitive_hash: MinHashLSH

    with (
        ProcessPoolExecutor(max_workers=4) as processpool,
        ThreadPoolExecutor(max_workers=16) as threadpool,
        session_local() as session,
    ):
        operations.initialize(session)
        operations.create_parameter(
            session,
            shingle_size=config.shingle_size,
            scheme=config.scheme,
            seed=config.seed,
            num_perm=config.num_perm,
        )

        print("1. Compute File, Signature.")
        stage_1.entry.run(config, session, processpool)

        print("2. Compute MinHash for new files.")
        stage_2.entry.run(config, session, threadpool)

        print("3. Build Locality Sensitive Hash.")
        (locality_sensitive_hash, fileid_minhash) = stage_3.entry.run(
            config, session
        )

        print("4. Generate Candidate Pairs.")
        candidates = stage_4.entry.run(fileid_minhash, locality_sensitive_hash)

        print("5. Generate Similarity Report.")
        reports = stage_5.entry.run(session, candidates, fileid_minhash)

        print("6. Write to file.")
        stage_6.entry.run(config.outputdir, reports)


def main() -> None:
    config: Config = parser_cli_args()
    validate(config)
    (engine, session_local) = operations.setup(config.outputdir / "maple.db")
    init(config, session_local)
    engine.dispose()

