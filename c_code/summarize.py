#!/usr/bin/env python3
"""Aggregate the output of bench.c as described in the Makefile.

Input: the text output of bench.c, whose table has the columns

    field  m  gates  op  min  p25  median  p75  max  IQR%  ins/op  raw/op

Modes
  --paper                 Table 12 of the paper: for each field and operation
                          (red = independent reduction, sqr+red = one step of a
                          squaring chain), the median over the function
                          placements (layout/results-<compiler>-L*.txt) of the
                          per-placement minimum over the trials, with the
                          range over the placements.
  --spread --stat S       Same aggregation for every field and operation, with
                          the median (S=median) or the minimum (S=min) over the
                          placements and the spread (max - min) over them.
  --recurrence            The same aggregation restricted to second(527,22),
                          for the recurrence-571-22 layouts.
  FILE [FILE ...]         Minima of the given single runs side by side.

Run from c_code/, after `make layouts`, or on the samples written by `make results`.
"""
import argparse
import glob
import re
import statistics
import sys
from collections import defaultdict

NUMERIC_TAIL = 11  # m, gates, op, min, p25, median, p75, max, IQR%, ins/op, raw/op
ROW_RE = re.compile(r"^\S")

TABLE12_FIELDS = [
    ("163", "163 second(71,46)"), ("163", "163 first(63,37)"), ("163", "163 first(74,15)"),
    ("163", "163 NIST"),
    ("233", "233 trinomial(74)"), ("233", "233 second(83,75)"), ("233", "233 second(201,16)"),
    ("233", "233 first(95,43)"), ("233", "233 first(79,75)"),
    ("283", "283 NIST"), ("283", "283 first(123,37)"), ("283", "283 first(111,61)"),
    ("409", "409 trinomial(87)"), ("409", "409 second(179,115)"), ("409", "409 second(265,72)"),
    ("571", "571 NIST"), ("571", "571 second(207,182)"), ("571", "571 second(359,106)"),
    ("571", "571 second(527,22)"), ("571", "571 first(218,135)"),
]


def parse_run(path):
    """Return {(field, op): (m, gates, min, median)} for one bench.c output."""
    rows = {}
    with open(path, encoding="utf8") as fh:
        for line in fh:
            if not ROW_RE.match(line) or line.startswith(("field", "#")):
                continue
            tok = line.split()
            if len(tok) < NUMERIC_TAIL + 1:
                continue
            tail = tok[-NUMERIC_TAIL:]
            name = " ".join(tok[:-NUMERIC_TAIL])
            # bench.c prints the degree in front of the name ("163 NIST"); keep it
            # so that NIST at 163, 283 and 571 are different keys
            name = f"{tok[-NUMERIC_TAIL]} {name}" if not name.startswith(tok[-NUMERIC_TAIL]) else name
            try:
                m, gates = int(tail[0]), int(tail[1])
                op = tail[2]
                vmin, vmed = float(tail[3]), float(tail[5])
            except ValueError:
                continue
            rows[(name, op)] = (m, gates, vmin, vmed)
    return rows


def collect(pattern):
    """Map (compiler, field, op) -> list of (min, median) over placements."""
    data = defaultdict(list)
    for path in sorted(glob.glob(pattern)):
        compiler = "clang" if "clang" in path else "gcc"
        for (field, op), (_, _, vmin, vmed) in parse_run(path).items():
            data[(compiler, field, op)].append((vmin, vmed))
    return data


def paper(args):
    data = collect("layout/results-*-L*.txt")
    if not data:
        sys.exit("no layout/results-*-L*.txt files; run `make layouts` first")
    print("# Table 12: median over placements of the minimum over trials (range over placements)")
    print(f"{'m':>4} {'field':<18} {'op':<8} {'clang':>22} {'gcc':>22}")
    for m, field in TABLE12_FIELDS:
        for op in ("red", "sqr+red"):
            cells = []
            for compiler in ("clang", "gcc"):
                vals = [v for v, _ in data.get((compiler, field, op), [])]
                if not vals:
                    cells.append("-")
                    continue
                med = statistics.median(vals)
                cells.append(f"{med:7.1f} [{min(vals):6.1f},{max(vals):6.1f}]")
            print(f"{m:>4} {field.split(' ', 1)[1]:<18} {op:<8} {cells[0]:>22} {cells[1]:>22}")


def spread(args):
    data = collect("layout/results-*-L*.txt")
    if not data:
        sys.exit("no layout/results-*-L*.txt files; run `make layouts` first")
    idx = 0 if args.stat == "min" else 1
    for key in sorted(data):
        vals = [pair[idx] for pair in data[key]]
        compiler, field, op = key
        print(f"{compiler:<6} {field:<18} {op:<8} {args.stat} {statistics.median(vals):8.1f}"
              f"  spread {max(vals) - min(vals):7.1f}  placements {len(vals)}")


def recurrence(args):
    data = collect("layout/recurrence-571-22/results-*-L*.txt")
    if not data:
        sys.exit("no layout/recurrence-571-22 results; run `make recurrence-571-22` first")
    for key in sorted(data):
        compiler, field, op = key
        if field != "571 second(527,22)":
            continue
        vals = [v for v, _ in data[key]]
        print(f"{compiler:<6} {field} {op:<8} median of minima {statistics.median(vals):8.1f}"
              f"  range [{min(vals):.1f}, {max(vals):.1f}]  placements {len(vals)}")


def summary(args):
    runs = {path: parse_run(path) for path in args.files}
    keys = sorted({k for r in runs.values() for k in r})
    names = [path.split("results-")[-1].replace(".txt", "") for path in args.files]
    print(f"{'field':<18} {'op':<8} " + " ".join(f"{n:>12}" for n in names))
    for field, op in keys:
        cells = []
        for path in args.files:
            r = runs[path].get((field, op))
            cells.append(f"{r[2]:12.1f}" if r else f"{'-':>12}")
        print(f"{field:<18} {op:<8} " + " ".join(cells))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--paper", action="store_true")
    ap.add_argument("--spread", action="store_true")
    ap.add_argument("--stat", choices=["min", "median"], default="median")
    ap.add_argument("--recurrence", action="store_true")
    args = ap.parse_args()
    if args.paper:
        paper(args)
    elif args.spread:
        spread(args)
    elif args.recurrence:
        recurrence(args)
    elif args.files:
        summary(args)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
