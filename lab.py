"""Generate offline evidence, replay a capture or build a portable dashboard."""
import argparse
import csv
import json
from pathlib import Path
from monitor import CASES, RECOVERY, STALE, Sample, simulate, trace, transitions

ROOT = Path(__file__).resolve().parent
HEADER = ["second", "primary", "witness"]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src, strict=True)
        if next(reader, None) != HEADER:
            raise ValueError(f"Expected header {','.join(HEADER)}")
        for line, fields in enumerate(reader, 2):
            if len(fields) != 3:
                raise ValueError(f"Expected three columns on line {line}")
            second, primary, witness = fields
            yield Sample(int(second), *[int(v) if v else None for v in (primary, witness)])


def build():
    data = {"stale": STALE, "recovery": RECOVERY, "runs": {}}
    for case in CASES:
        rows = list(simulate(case))
        data["runs"][case] = trace(rows)
        path = ROOT / "examples" / f"{case}.csv"
        path.parent.mkdir(exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as dst:
            writer = csv.writer(dst, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows((r.second, r.primary, r.witness) for r in rows)
    # The bundle contains only locally generated counters and fixed state codes.
    source = (ROOT / "dashboard.html").read_text(encoding="utf-8")
    bundle = json.dumps(data, separators=(",", ":"), allow_nan=False)
    (ROOT / "index.html").write_text(source.replace("/*DATA*/null", bundle), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--case", choices=CASES, default="loss")
    source.add_argument("--csv", type=Path)
    source.add_argument("--build", action="store_true")
    parser.add_argument("--json", action="store_true", help="Print all readings as JSON")
    args = parser.parse_args()
    if args.build:
        build()
        return
    try:
        frames = trace(read_csv(args.csv) if args.csv else simulate(args.case))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(frames, indent=2))
    else:
        print("time      state             last display   primary age   witness age")
        for i, state in transitions(frames):
            row = frames[i]
            def fmt(key):
                return "-" if row[key] is None else str(row[key])
            print(f"{i:>3}s      {state.value:<18}{fmt('display'):<15}"
                  f"{fmt('primary_age'):<14}{fmt('witness_age')}")


if __name__ == "__main__":
    main()
