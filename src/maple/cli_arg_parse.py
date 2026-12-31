import argparse
from pathlib import Path

from .struct import Config


def positive_int(value: str) -> int:
    """Validate an integer greater than zero."""
    try:
        number = int(value)
    except ValueError as exc:
        msg = f"expected an integer, got {value!r}"
        raise argparse.ArgumentTypeError(
            msg
        ) from exc

    if number <= 0:
        msg = "value must be greater than zero"
        raise argparse.ArgumentTypeError(msg)

    return number


def similarity_threshold(value: str) -> float:
    """Validate a Jaccard similarity threshold in (0, 1]."""
    try:
        number = float(value)
    except ValueError as exc:
        msg = f"expected a floating-point number, got {value!r}"
        raise argparse.ArgumentTypeError(
            msg
        ) from exc

    if not 0.0 < number <= 1.0:
        msg_0 = "threshold must be greater than 0 and at most 1"
        raise argparse.ArgumentTypeError(
            msg_0
        )

    return number


def similarity_weights(value: str) -> float:
    """Validate an individual optimization weight."""
    try:
        number = float(value)
    except ValueError as exc:
        msg = f"expected a floating-point number, got {value!r}"
        raise argparse.ArgumentTypeError(
            msg
        ) from exc

    if not 0.0 <= number <= 1.0:
        msg_0 = "weight must be between 0 and 1"
        raise argparse.ArgumentTypeError(msg_0)

    return number


def parser_cli_args() -> Config:
    """Parse Maple command-line arguments into a Config."""
    parser = argparse.ArgumentParser(
        prog="maple",
        description=(
            "Maple - Markdown and text similarity detection.\n\n"
            "Discover potentially duplicated or overlapping content "
            "across document collections using MinHash and LSH."
        ),
        epilog=(
            "Examples:\n"
            "  maple --watchdirs ./articles\n"
            "  maple --watchdirs ./articles ./archive "
            "--threshold 0.80\n"
            "  maple --watchdirs ./docs --outputdir ./maple-results "
            "--num-perm 128\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--watchdirs",
        nargs="+",
        type=Path,
        required=True,
        metavar="DIRECTORY",
        help=(
            "One or more directories containing Markdown or text files. "
            "Multiple directories can be supplied. "
            "Example: --watchdirs ./articles ./archive"
        ),
    )

    parser.add_argument(
        "--outputdir",
        type=Path,
        default=Path.cwd(),
        metavar="DIRECTORY",
        help=(
            "Directory for generated reports and persistent cache data. "
            "Defaults to the current working directory."
        ),
    )

    parser.add_argument(
        "--shingle-size",
        type=positive_int,
        default=3,
        metavar="N",
        help=(
            "Number of consecutive words per shingle. "
            "Larger values emphasize longer matching sequences. "
            "Default: 3."
        ),
    )

    parser.add_argument(
        "--num-perm",
        type=positive_int,
        default=64,
        metavar="N",
        help=(
            "Number of MinHash permutations. "
            "Higher values generally improve similarity estimation "
            "accuracy at additional computation and storage cost. "
            "Default: 64."
        ),
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=1_048_575,
        metavar="INTEGER",
        help=(
            "Seed used to generate the MinHash permutation functions. "
            "Keep it consistent when reusing persisted signatures. "
            "Default: 1048575."
        ),
    )

    parser.add_argument(
        "--threshold",
        type=similarity_threshold,
        default=0.75,
        metavar="FLOAT",
        help=(
            "Target Jaccard similarity threshold for LSH candidate "
            "retrieval, between 0 and 1 (exclusive of 0). "
            "Higher thresholds target more similar documents. "
            "Default: 0.75."
        ),
    )

    parser.add_argument(
        "--scheme",
        choices=("affine32", "affine64", "legacy"),
        default="affine64",
        metavar="SCHEME",
        help=(
            "MinHash permutation scheme. "
            "Available: affine32, affine64, legacy. "
            "Default: affine64."
        ),
    )

    parser.add_argument(
        "--weights",
        nargs=2,
        type=similarity_weights,
        default=(0.5, 0.5),
        metavar=("FP", "FN"),
        help=(
            "Relative weights for false-positive and false-negative "
            "optimization in that order. "
            "Both values must be between 0 and 1. "
            "Default: 0.5 0.5."
        ),
    )

    args = parser.parse_args()

    if sum(args.weights) == 0:
        parser.error("--weights must have a non-zero total weight")

    return Config(
        watchdirs=tuple(args.watchdirs),
        outputdir=args.outputdir,
        shingle_size=args.shingle_size,
        seed=args.seed,
        scheme=args.scheme,
        threshold=args.threshold,
        weights=tuple(args.weights),
        num_perm=args.num_perm,
    )
