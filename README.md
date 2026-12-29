# Widthcheck

Catch short and extra CSV records before importing a file. A supplier might drop the same column from every row, including the header. Pass the agreed field count to catch that case.

## Try it

From this folder with Python 3.10 or later, run each command separately.

    python3 widthcheck.py demo.csv
    python3 widthcheck.py truncated.csv
    python3 widthcheck.py --expected-width 3 truncated.csv
    python3 -m unittest -v

The first command flags a short record in a synthetic two-header export inspired by [pandas #73364](https://github.com/pandas-dev/pandas/issues/73364). In that report, a short first data row caused later complete values to disappear. Widthcheck stops at detection. It never imports or repairs data.

    record 3 lines 3-3: expected 3, got 2
    width mismatches: 1

The second command succeeds because all rows have two fields. The third flags both records because the export contract requires three. For automation, proceed only on exit 0.

| Exit | Meaning |
|---|---|
| 0 | Every record matches the expected width |
| 1 | Width mismatch. Inspect the first 20 locations and total on stdout |
| 2 | Usage, input or parsing error. Read stderr and discard any partial output |

## Install locally

Run from the cloned repository with Python 3.10 or later. A local virtual environment keeps this tool isolated:

    python3 -m venv .venv
    .venv/bin/python -m pip install .
    .venv/bin/widthcheck --expected-width 3 truncated.csv

The last command intentionally exits 1. No runtime packages are required. Installation requires normal Python build tooling; `python3 widthcheck.py demo.csv` runs directly with the standard library. Independently tested on Linux CPython 3.12.16. Distribution via PyPI is not provided.

## Input contract

UTF-8 with optional BOM, comma delimiter and double quotes. A nonblank first record is required. By default it sets the width. An explicit positive integer checks every record, including the first. Header-only files and duplicate or empty column names are allowed. Later blank lines have zero fields. Quoted newlines count toward physical line numbers.

Maximum 131,072 parsed characters per field and 1,048,576 decoded characters per record including separators and line endings. Larger inputs fail with exit 2. Diagnostics omit field values but paths may appear. Use trusted, bounded files. See DESIGN.md for tradeoffs.

## License and attribution

Widthcheck is source-available under the [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0). You may use, modify and redistribute it for permitted noncommercial purposes subject to the license terms. When sharing copies, include the license text or its required link and preserve the Required Notice in NOTICE. See LICENSE for the full terms.

Commercial use outside those terms requires separate permission. [Husam’s GitHub profile](https://github.com/husam-cernovale) is the contact reference for commercial inquiries.

OpenAI Codex assisted with the implementation, synthetic examples, tests and documentation. This is a release candidate (0.3.0rc2).
