"""External black-box runner for DW-1 v1.0. Requires only Python 3.12."""
import argparse
import json
import subprocess
import sys
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
SMOKE = [
    ("RESET", "CLOCK 2026-06-15 12:00:00"),
    ("MODE", "ALARM 06:30 OFF"),
    ("MODE", "SW 0 ZERO"),
    ("MODE", "CLOCK 2026-06-15 12:00:00"),
    ("TICK", "CLOCK 2026-06-15 12:00:01"),
    ("RESET", "CLOCK 2026-06-15 12:00:00"),
]


def observe(steps, trace):
    """Use the public console only. Compare all lines, including extra ones."""
    commands, expected = zip(*steps)
    process = subprocess.run(
        [sys.executable, str(ROOT / "watch.py")],
        input="\n".join(commands) + "\n",
        capture_output=True, text=True, timeout=10,
    )
    actual = process.stdout.splitlines()
    matches = True
    for number, (cmd, want, got) in enumerate(
        zip_longest(commands, expected, actual), start=1
    ):
        if trace or want != got:
            print(f"  {number:2}. {cmd or '<extra output>':20} | {got!s}")
        if want != got:
            print(f"      MISMATCH: expected {want!r}, received {got!r}")
            matches = False
    if process.returncode or process.stderr:
        print(f"  Process exit {process.returncode}: {process.stderr.strip()}")
        matches = False
    return matches, actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", choices=CASES, help="One case ID, e.g. TC-10")
    parser.add_argument("--trace", action="store_true", help="Show every input and reply")
    args = parser.parse_args()
    selected = [args.case] if args.case else list(CASES)
    print(f"DW-1 v1.0 | Python {sys.version.split()[0]} | black-box functional tests")
    print("Smoke check (excluded from case totals)")
    ready, _ = observe(SMOKE, args.trace)
    if not ready:
        print(f"Smoke failed. Blocked: {len(selected)}")
        return 2
    print("Smoke: PASS")
    passed = trials = replies = 0
    for key in selected:
        case = CASES[key]
        print(f"\n{key} / {case['evidence']}  {case['title']}")
        sequences = []
        ok = True
        for trial in range(1, case["runs"] + 1):
            if args.trace:
                print(f"  Trial {trial} of {case['runs']}")
            matched, output = observe(case["steps"], args.trace)
            ok = ok and matched
            trials += 1
            replies += len(output)
            sequences.append(output)
        if case["runs"] > 1:
            same = all(seq == sequences[0] for seq in sequences)
            print(f"  Identical complete traces: {same}")
            ok = ok and same
        print(f"  {'PASS' if ok else 'FAIL'}  {case['requirements']}")
        passed += int(ok)
    print(f"\nCases: {len(selected)} | Pass: {passed} | Fail: {len(selected) - passed}")
    print(f"Trials: {trials} | Display replies: {replies} (including resets)")
    return 0 if passed == len(selected) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"Run incomplete: {exc}", file=sys.stderr)
        sys.exit(2)
