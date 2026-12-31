from itertools import batched
lazy from pathlib import Path

lazy from maple.struct import Report


def run(outdir: Path, reports: list[Report]) -> None:
    if len(reports) < 1:
        return

    script_file: Path = outdir / "cleanup.sh"
    markdown_file: Path = outdir / "report.md"

    script_bucket: list[str] = []
    markdown_bucket: list[str] = []

    markdown_bucket.append("# Similarity Report")

    for batch_number, batch in enumerate(
        batched(reports, n=5, strict=False), start=1
    ):
        script_bucket.append(f"echo batch : {batch_number:_^80}")
        markdown_bucket.append(f"## Batch : {batch_number:_^80}")
        for report in batch:
            markdown_bucket.extend(
                (
                    f"1. Match : {report.jaccard_distance * 100: >9.4f} %",
                    f"\t-         - {report.card1.parent}",
                    f"\t- {report.card1.shared * 100: > 6.2f}% - {report.card1.name}",
                    f"\t\t- {report.card1.path}",
                    f"\t-         - {report.card2.parent}",
                    f"\t- {report.card2.shared * 100: > 6.2f}% - {report.card2.name}",
                    f"\t\t- {report.card2.path}",
                    "",
                    "",
                )
            )
            script_bucket.extend(
                (
                    f"echo Jaccard Distance : {report.jaccard_distance * 100: <9.4f}%",
                    f"echo With Other       : {report.card1.shared * 100: <9.4f}% - '{report.card1.parent}'",
                    f"                                   - '{report.card1.name}'",
                    f"echo With Other       : {report.card2.shared * 100: <9.4f}% - '{report.card2.parent}'",
                    f"                                   - '{report.card2.name}'",
                    f'code -d -r "{report.card1.path}" "{report.card2.path}"',
                    "echo " + "-" * 80,
                )
            )
        script_bucket.extend(("echo " + "*" * 80, "exit 0", "", ""))

    script_file.write_text("\n".join(script_bucket), encoding="utf-8", newline="\n")
    markdown_file.write_text("\n".join(markdown_bucket), encoding="utf-8", newline="\n")
    print("Script written to " + script_file.as_posix())
    print("Report written to " + markdown_file.as_posix())
