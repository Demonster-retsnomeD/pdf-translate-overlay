"""
Command-line interface for PDF English→Chinese overlay translation.

Usage:
    python cli.py input.pdf output.pdf
    python cli.py input.pdf output.pdf --engine ollama --model qwen2.5:3b
    python cli.py input.pdf output.pdf --coverage 0.15
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from core import process_pdf, make_translator, find_cjk_font


def main():
    parser = argparse.ArgumentParser(
        description="Translate English PDF → Chinese overlay PDF"
    )
    parser.add_argument("input",  help="Input PDF path")
    parser.add_argument("output", help="Output PDF path")
    parser.add_argument(
        "--engine", choices=["bing", "ollama"], default="bing",
        help="Translation engine (default: bing)"
    )
    parser.add_argument(
        "--ollama-url", default="http://localhost:11434",
        help="Ollama server URL"
    )
    parser.add_argument(
        "--model", default="qwen2.5:3b",
        help="Ollama model name"
    )
    parser.add_argument(
        "--coverage", type=float, default=0.18,
        help="Min text coverage ratio to translate page (default: 0.18)"
    )
    args = parser.parse_args()

    # Font
    print("Detecting CJK font…")
    try:
        font_path = find_cjk_font()
        print(f"Font: {font_path}")
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    # Translator
    if args.engine == "ollama":
        translate_fn = make_translator(
            "ollama", ollama_url=args.ollama_url, model=args.model
        )
        print(f"Engine: Ollama ({args.ollama_url}, model={args.model})")
    else:
        translate_fn = make_translator("bing")
        print("Engine: Bing")

    # Progress
    def on_progress(page_num, total, msg):
        print(f"\r{msg}", end="", flush=True)

    print(f"Processing: {args.input}")
    try:
        process_pdf(
            args.input, args.output, font_path,
            translate_fn,
            min_coverage=args.coverage,
            progress_cb=on_progress,
        )
        print(f"\nDone → {args.output}")
    except Exception as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
