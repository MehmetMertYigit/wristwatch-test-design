# DW-1 · Digital wristwatch tests

[![DW-1 functional tests](https://github.com/MehmetMertYigit/wristwatch-test-design/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/MehmetMertYigit/wristwatch-test-design/actions/workflows/check.yml)

**Does an enabled alarm signal exactly once at 07:00:00?** Two trials begin at 06:59:58 with the same date, target and clock ticks. Only the alarm setting changes.

| Observed output | TC-10 · Alarm ON | TC-11 · Alarm OFF |
| --- | --- | --- |
| One second before | 06:59:59 | 06:59:59 |
| At the target | **07:00:00 RING** | 07:00:00 |
| One second after | 07:00:01 | 07:00:01 |

The enabled trial produced the same ten replies in three fresh processes. This experiment tests the public command interface of a representative wristwatch model. The alert is a display marker. The experiment does not measure physical clock drift, sound or battery performance.

**[Inspect the recorded run](test_results.txt)** · [Compare predictions](cases.json) · [Read the model](watch.py) · [Review the runner](test_watch.py)

## Reproduce the experiment

Choose **Code → Download ZIP**, extract the folder and open a terminal in the directory containing `test_watch.py`. Use Python 3.12. All dependencies are in the standard library.

```sh
python test_watch.py
```

The recorded run under Python 3.12.16 returned 15 passes, 0 failures, 17 trials and 110 display replies. The six smoke replies are counted separately. On systems where Python 3 is named `python3`, substitute that command.

| Task | Command |
| --- | --- |
| Show every input and response | `python test_watch.py --trace` |
| Repeat the enabled alarm three times | `python test_watch.py TC-10 --trace` |
| Check the disabled control | `python test_watch.py TC-11 --trace` |
| Try the watch manually | `python watch.py` |

## How a verdict is reached

The runner starts a fresh process for each trial. It sends commands over standard input and compares each complete display line with a fixed prediction in [cases.json](cases.json). Each pair is an input followed by its expected response. The runner neither imports the model nor reads its state. Missing lines, extra output and unexpected markers cause a mismatch.

The smoke check verifies access to all three faces, the tick and reset. Trials then follow risk order, starting with the alarm comparison. Both resets count toward the reply total. TC-10 contributes one case verdict and three trials. A repeatable answer must also match the predicted display.

Exit codes are `0` for all selected cases passing, `1` for a failed case and `2` for a failed setup, invalid selection or interrupted process.

## Traceability

| Requirement | Scenario | Cases | Observable check |
| --- | --- | --- | --- |
| REQ-01 | SC-01 | TC-01, TC-02, TC-03 | Ordinary, minimum and maximum time |
| REQ-02 | SC-02 | TC-04, TC-05 | Invalid hour or minute preserves the prior time |
| REQ-03 | SC-03 | TC-06, TC-07 | February 29 accepted in 2028 and rejected in 2027 |
| REQ-04 | SC-04 | TC-03, TC-08, TC-09 | Year end and both February rollovers |
| REQ-05 | SC-05 | TC-10, TC-11 | Alert at the target second only when enabled |
| REQ-06 | SC-06 | TC-12, TC-13 | Pause, resume and state-dependent CLEAR |
| REQ-07 | SC-07 | TC-14 | Hidden stopwatch continues to count |
| REQ-08 | SC-08 | TC-15 | CLOCK → ALARM → SW → CLOCK |

TC-03 tests two requirements. All eight requirements have planned tests. The chosen values sample equivalence classes, boundaries and state transitions. Other inputs and transitions remain possible.

## Try a boundary by hand

After starting `python watch.py`, enter each line separately. The model waits for input. Only TICK advances time.

```text
RESET
TIME 23:59:59
DATE 2026-12-31
TICK
```

The last line should read `CLOCK 2027-01-01 00:00:00`. Send `RESET` to restore the baseline. To finish, use Ctrl+Z then Enter on Windows or Ctrl+D on Unix.

DW-1 v1.0 accepts complete numeric edits in the defined experiment. Missing arguments, malformed input, invalid alarm formats and stopwatch overflow are outside the tested scope.
