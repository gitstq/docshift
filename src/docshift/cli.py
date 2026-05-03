"""
DocShift CLI - Command-line interface for document conversion.
"""

import argparse
import sys
from pathlib import Path

from .engine import DocShift
from . import __version__


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="docshift",
        description="DocShift - Lightweight Intelligent Document Format Conversion Engine",
        epilog="Examples:\n"
               "  docshift convert data.csv -o output.md\n"
               "  docshift batch ./docs/ -o ./markdown/\n"
               "  docshift watch ./src/ -o ./wiki/\n"
               "  docshift list\n"
               "  docshift info report.json",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Convert command
    convert_parser = subparsers.add_parser(
        "convert",
        help="Convert a single file to Markdown",
    )
    convert_parser.add_argument(
        "input",
        help="Input file path",
    )
    convert_parser.add_argument(
        "-o", "--output",
        help="Output file path (default: stdout)",
        default=None,
    )
    convert_parser.add_argument(
        "--no-metadata",
        action="store_true",
        help="Exclude metadata header from output",
    )
    convert_parser.add_argument(
        "--no-lang-tag",
        action="store_true",
        help="Exclude language tags from code blocks",
    )

    # Batch command
    batch_parser = subparsers.add_parser(
        "batch",
        help="Convert multiple files or a directory",
    )
    batch_parser.add_argument(
        "input",
        help="Input file(s) or directory path",
        nargs="+",
    )
    batch_parser.add_argument(
        "-o", "--output-dir",
        help="Output directory for converted files",
        default=None,
    )
    batch_parser.add_argument(
        "--no-recursive",
        action="store_true",
        help="Do not search subdirectories",
    )
    batch_parser.add_argument(
        "-e", "--extensions",
        help="Filter by file extensions (comma-separated, e.g. csv,json)",
        default=None,
    )
    batch_parser.add_argument(
        "-w", "--workers",
        type=int,
        default=4,
        help="Number of concurrent workers (default: 4)",
    )
    batch_parser.add_argument(
        "--no-metadata",
        action="store_true",
        help="Exclude metadata header from output",
    )

    # Watch command
    watch_parser = subparsers.add_parser(
        "watch",
        help="Watch a directory and auto-convert new/changed files",
    )
    watch_parser.add_argument(
        "input_dir",
        help="Directory to watch",
    )
    watch_parser.add_argument(
        "-o", "--output-dir",
        help="Output directory for converted files",
        required=True,
    )
    watch_parser.add_argument(
        "--interval",
        type=float,
        default=2.0,
        help="Watch interval in seconds (default: 2.0)",
    )

    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List all supported file formats",
    )

    # Info command
    info_parser = subparsers.add_parser(
        "info",
        help="Show information about a file",
    )
    info_parser.add_argument(
        "input",
        help="Input file path",
    )

    return parser


def cmd_convert(args) -> int:
    """Execute the convert command."""
    engine = DocShift(
        include_metadata=not args.no_metadata,
        code_block_language=not args.no_lang_tag,
    )

    result = engine.convert_file(args.input, args.output)

    if result.success:
        if not args.output:
            print(result.content)
        else:
            print(f"✅ Converted: {args.input} -> {args.output}")
        return 0
    else:
        print(f"❌ Error: {result.error}", file=sys.stderr)
        return 1


def cmd_batch(args) -> int:
    """Execute the batch command."""
    engine = DocShift(
        include_metadata=not args.no_metadata,
        max_workers=args.workers,
        verbose=True,
    )

    # Determine if inputs are files or directories
    input_paths = args.input
    extensions = args.extensions.split(",") if args.extensions else None

    all_results = []
    for input_path in input_paths:
        p = Path(input_path)
        if p.is_dir():
            results = engine.convert_directory(
                p,
                args.output_dir,
                recursive=not args.no_recursive,
                extensions=extensions,
            )
            all_results.extend(results)
        elif p.is_file():
            result = engine.convert_file(p, args.output_dir)
            all_results.append(result)
        else:
            print(f"⚠️  Not found: {input_path}", file=sys.stderr)

    # Summary
    success = sum(1 for r in all_results if r.success)
    failed = sum(1 for r in all_results if not r.success)
    print(f"\n📊 Summary: {success} succeeded, {failed} failed, {len(all_results)} total")

    return 0 if failed == 0 else 1


def cmd_watch(args) -> int:
    """Execute the watch command."""
    import time

    engine = DocShift(include_metadata=True)
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"👀 Watching: {input_dir}")
    print(f"📤 Output:   {output_dir}")
    print(f"⏱️  Interval: {args.interval}s")
    print("Press Ctrl+C to stop.\n")

    # Track processed files with their mtimes
    processed: dict = {}

    try:
        while True:
            for file_path in input_dir.rglob("*"):
                if not file_path.is_file():
                    continue
                if not DocShift.is_supported(file_path):
                    continue

                mtime = file_path.stat().st_mtime
                key = str(file_path)

                if key not in processed or processed[key] < mtime:
                    out = output_dir / (file_path.stem + ".md")
                    result = engine.convert_file(file_path, out)
                    if result.success:
                        status = "🔄 Updated" if key in processed else "🆕 New"
                        print(f"{status}: {file_path.name} -> {out.name}")
                    processed[key] = mtime

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n👋 Watch stopped.")

    return 0


def cmd_list(args) -> int:
    """Execute the list command."""
    formats = DocShift.supported_formats()

    print("\n📋 Supported File Formats\n")
    print(f"{'Format':<15} {'Extensions':<40}")
    print("-" * 55)

    for fmt, exts in formats.items():
        ext_str = ", ".join(exts)
        print(f"{fmt:<15} {ext_str:<40}")

    print(f"\n✅ Total: {sum(len(e) for e in formats.values())} extensions supported\n")
    return 0


def cmd_info(args) -> int:
    """Execute the info command."""
    file_path = Path(args.input)

    if not file_path.exists():
        print(f"❌ File not found: {args.input}", file=sys.stderr)
        return 1

    stat = file_path.stat()
    supported = DocShift.is_supported(file_path)

    print(f"\n📄 File Information\n")
    print(f"  Name:       {file_path.name}")
    print(f"  Path:       {file_path.resolve()}")
    print(f"  Extension:  {file_path.suffix}")
    print(f"  Size:       {stat.st_size:,} bytes")
    print(f"  Modified:   {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stat.st_mtime))}")
    print(f"  Supported:  {'✅ Yes' if supported else '❌ No'}")

    if supported:
        print(f"\n🚀 Run: docshift convert {args.input} -o output.md")

    print()
    return 0


def main() -> int:
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    commands = {
        "convert": cmd_convert,
        "batch": cmd_batch,
        "watch": cmd_watch,
        "list": cmd_list,
        "info": cmd_info,
    }

    handler = commands.get(args.command)
    if handler:
        return handler(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
