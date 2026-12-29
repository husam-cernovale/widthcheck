"""Check CSV record widths before import."""
import argparse
import csv
import sys


class RecordLines:
    """Reset the physical line budget only after csv completes a record."""

    def __init__(self, stream):
        self.stream = stream
        self.used = 0

    def __iter__(self):
        return self

    def __next__(self):
        line = self.stream.readline(1_048_577 - self.used)
        if not line:
            raise StopIteration
        self.used += len(line)
        if self.used > 1_048_576:
            raise ValueError("record exceeds 1048576 characters")
        return line


def check(stream, expected=None):
    stream = RecordLines(stream)
    reader = csv.reader(stream, strict=True)
    count = 0
    end = 0
    for number, row in enumerate(reader, 1):
        stream.used = 0
        if number == 1:
            if not row:
                raise ValueError("missing or blank header")
            if expected is None:
                expected = len(row)
        if len(row) != expected:
            count += 1
            if count <= 20:
                print(f"record {number} lines {end+1}-{reader.line_num}: expected {expected}, got {len(row)}")
        end = reader.line_num
    if not end:
        raise ValueError("missing or blank header")
    print(f"width mismatches: {count}")
    return int(count > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--expected-width", type=int, metavar="N",
                        help="check every record including the header against N fields")
    args = parser.parse_args()
    if args.expected_width is not None and args.expected_width < 1:
        parser.error("--expected-width must be positive")
    csv.field_size_limit(131072)
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            return check(stream, args.expected_width)
    except (OSError, ValueError, csv.Error) as error:
        print(f"check incomplete: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
