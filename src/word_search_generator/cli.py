"""Word search generation, persistence and PDF export CLI."""

import argparse

from .database import connect, load_puzzle, save_many
from .generator import generate_quality
from .parser import parse_input
from .pdf_export import export_pdfs


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate word search previews")
    parser.add_argument("input", help="Text file containing one or more topic blocks")
    parser.add_argument("--size", type=int, default=20)
    parser.add_argument(
        "--words-per-topic",
        type=int,
        default=15,
        help="Required number of words per topic (default: 15)",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--min-quality", type=float, default=80)
    parser.add_argument("--candidates", type=int, default=100)
    parser.add_argument(
        "--db",
        help="SQLite file path; omit for preview-only mode",
    )
    parser.add_argument(
        "--pdf-dir",
        help="Export puzzle and solution PDFs from saved records",
    )
    parser.add_argument(
        "--alphabet", choices=("ascii", "latin-unicode"), default="ascii"
    )
    parser.add_argument("--unicode-font", help="TrueType font for Unicode PDF export")
    args = parser.parse_args()
    if args.alphabet == "latin-unicode" and args.pdf_dir:
        if not args.db:
            parser.error("Unicode PDF export requires --db")
        if not args.unicode_font:
            parser.error("Unicode PDF export requires --unicode-font")
    topics = parse_input(
        args.input,
        grid_size=args.size,
        words_per_topic=args.words_per_topic,
        alphabet=args.alphabet,
    )

    generated = []
    failed = []

    for index, topic in enumerate(topics):
        try:
            puzzle, report = generate_quality(
                topic,
                size=args.size,
                seed=args.seed + index * 100000,
                min_quality=args.min_quality,
                candidates=args.candidates,
                alphabet=args.alphabet,
            )
        except RuntimeError as exc:
            failed.append((topic.name, str(exc)))
            print(f"\n[SKIPPED] {topic.name}: {exc}")
            continue

        generated.append((topic, puzzle, report))

        print(f"\n{puzzle.topic} ({args.size}x{args.size})")
        print("\n".join(" ".join(row) for row in puzzle.grid))
        print("Words:", ", ".join(topic.words))

        print(
            f"Quality: {report.score}/100 (threshold {args.min_quality}) | "
            f"Difficulty: {report.difficulty}/100 ({report.difficulty_category})"
        )

        print(
            f"Metrics: entropy={report.spatial_entropy}, "
            f"directions={report.direction_diversity}, "
            f"coverage={report.spatial_coverage}, "
            f"intersections={report.intersection_quality}, "
            f"balance={report.placement_balance}"
        )

        if args.db:
            with connect(args.db) as conn:
                saved = save_many(
                    conn,
                    generated,
                    min_quality=args.min_quality,
                    alphabet=args.alphabet,
                )

                pdf_items = (
                    [
                        (puzzle_id, *load_puzzle(conn, puzzle_id)[:2])
                        for puzzle_id, _ in saved
                    ]
                    if args.pdf_dir
                    else []
                )

            for (topic, _, _), (puzzle_id, inserted) in zip(generated, saved):
                status = "saved" if inserted else "already exists"
                print(f"{topic.name}: puzzle #{puzzle_id} ({status})")
            if args.pdf_dir:
                paths = export_pdfs(
                    pdf_items, args.pdf_dir, unicode_font_path=args.unicode_font
                )
                print("PDF exports:", *paths, sep="\n  ")
        else:
            print("[PREVIEW ONLY: use --db to save; PDF is not implemented yet]")

        print("\n" + "=" * 50)
        print("BATCH GENERATION SUMMARY")
        print("=" * 50)
        print(f"Total topics : {len(topics)}")
        print(f"Successful   : {len(generated)}")
        print(f"Failed       : {len(failed)}")

        if failed:
            print("\nFailed topics:")
            for name, reason in failed:
                print(f"  - {name}: {reason}")


if __name__ == "__main__":
    main()
