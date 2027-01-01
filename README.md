# Linewatch · Packing line 04

**The display has been stuck at 12,480 for 13 seconds. Should the shift record a production stop?**

A small industrial monitoring lab about a decision at handover. Two faults leave exactly the same number on the operator screen. To distinguish them, check when the last sample arrived and whether a second counter is still advancing.

![At 28 seconds both displays read 12,480. In one run both traces are flat. In the other, the primary is missing while the independent counter keeps rising.](docs/comparison.svg)

**[Download the offline replay](https://github.com/ajdrus-sec/industrial-cyber-defense-platform/raw/refs/heads/main/index.html)** · [Shift report in English and Swedish](docs/incident.md) · [Decision rules](docs/design.md) · [Two-minute walkthrough](DEMO.md)

## Try it at 00:28

Download [index.html](index.html) with the **Download raw file** button and open the saved file in a browser. Alternatively, download the ZIP under **Code**, extract it and open `index.html`. The replay works offline with no server, accounts or installation.

1. Start with **Collector outage**. The display is 13 seconds old. The second counter has already seen 13 more packs.
2. Select **Line stop** without moving the slider. The display is identical. Both sample ages are now zero and the graph is flat.
3. Select **Both feeds lost**. The monitor cannot prove movement or a stop. The conveyor view removes the boxes rather than suggesting a condition it cannot observe.
4. Choose **Collector outage** again. Use **Next event** to jump to 40 s, then 43 s. Export the shift report at either point and compare the evidence.

A frozen display is a symptom. The decision changes who investigates and whether the shift can justify recording downtime.

## What happens at the alarm threshold?

Each replay has 61 ticks, from 0 to 60 seconds. The fault starts at 16 s. It ends just before the sample at 40 s. All four traces pass through the same detector without a scenario label.

| Replay | Evidence at 20 s | Decision | Cleared at |
| --- | --- | --- | --- |
| [Line stop](examples/stop.csv) | Two fresh, unchanged totals | LINE_STOP | 42 s |
| [Collector outage](examples/loss.csv) | Primary stale, independent counter rising | TELEMETRY_LOSS | 43 s |
| [Both feeds lost](examples/blind.csv) | Neither reading is fresh | UNKNOWN | 43 s |
| [Normal run](examples/normal.csv) | Both counters advancing | RUNNING | No alarm |

**Why the extra second?** In the stop case we have observations at both 39 and 40 seconds. In the outage case the observation at 39 is missing. The first rising interval we can verify on both paths ends at 41. Three such intervals take us to 43.

## Reproduce the decision

Python 3.10+ and the standard library. Run from the repository root. On Windows, use `py` in place of `python3`.

```sh
python3 lab.py --case stop
python3 lab.py --csv examples/loss.csv
python3 lab.py --case blind --json
python3 -m unittest -v
```

To rebuild the four fixtures, the [portable dashboard](index.html) and the chart above from source:

```sh
python3 lab.py --build
python3 compare.py
git diff --exit-code -- index.html examples docs/comparison.svg
```

The build overwrites the generated files. Keep any custom captures outside the examples directory.

| File | Responsibility |
| --- | --- |
| [monitor.py](monitor.py) | Synthetic packing line, evidence and state machine. The detector accepts timestamped samples only. |
| [lab.py](lab.py) | Strict CSV input, transition log, JSON output and offline build. |
| [dashboard.html](dashboard.html) | Source template. Open the generated index.html for the working replay. |
| [test_monitor.py](test_monitor.py) | Regression tests for equal counts, missing data, interrupted recovery, invalid input and consistency of published data. |

## Where I would be careful

This exercise assumes one pack per second during normal operation and an independent path that can still see the line when the collector fails. Two counters sharing a failed upstream source could tell the same wrong story. A real line also has idle periods and changeovers.

All readings and identifiers are fictional. The lab has no connection to plant equipment. It illustrates how to investigate a data availability incident in an OT environment. It cannot determine whether a gap was accidental or deliberate.
