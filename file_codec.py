import argparse
import base64
from pathlib import Path


HEADER_PREFIX = "# original_filename="


def encode_file(input_path: Path, output_path: Path | None) -> Path:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    target_path = output_path or input_path.with_suffix(input_path.suffix + ".txt")
    encoded = base64.b64encode(input_path.read_bytes()).decode("ascii")
    content = f"{HEADER_PREFIX}{input_path.name}\n{encoded}\n"
    target_path.write_text(content, encoding="utf-8", newline="\n")
    return target_path


def decode_file(input_path: Path, output_path: Path | None) -> Path:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    lines = input_path.read_text(encoding="utf-8").splitlines()
    if len(lines) < 2:
        raise ValueError("Encoded text is incomplete.")

    header = lines[0]
    if not header.startswith(HEADER_PREFIX):
        raise ValueError("First line must start with '# original_filename='.")

    original_name = header[len(HEADER_PREFIX):].strip()
    if not original_name:
        raise ValueError("Original filename in header is empty.")

    payload = "".join(line.strip() for line in lines[1:] if line.strip())
    if not payload:
        raise ValueError("Base64 payload is empty.")

    try:
        raw = base64.b64decode(payload, validate=True)
    except Exception as exc:
        raise ValueError("Invalid Base64 payload.") from exc

    target_path = output_path or input_path.with_name(original_name)
    target_path.write_bytes(raw)
    return target_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Encode files to a text archive format and decode them back."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    encode_parser = subparsers.add_parser("encode", help="Encode a file into Base64 text.")
    encode_parser.add_argument("input", type=Path, help="Path to the source file.")
    encode_parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Path to the generated text file. Defaults to <input>.txt.",
    )

    decode_parser = subparsers.add_parser("decode", help="Decode a text archive back to a file.")
    decode_parser.add_argument("input", type=Path, help="Path to the encoded text file.")
    decode_parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Path to the restored file. Defaults to the filename from the header.",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "encode":
        result = encode_file(args.input, args.output)
        print(f"Encoded to: {result}")
        return

    if args.command == "decode":
        result = decode_file(args.input, args.output)
        print(f"Decoded to: {result}")
        return

    parser.error("Unknown command.")


if __name__ == "__main__":
    main()
