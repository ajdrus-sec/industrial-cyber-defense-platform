# Why two clocks matter

A sample can be new even if its value is old. For each channel, the detector keeps the last count, the last receipt time, the last change time and the previous raw sample. Receipt time is measured by replay tick. There are no device clocks in this model.

```mermaid
flowchart LR
    A["Simulated output"] --> B["Display collector"]
    A --> C["Independent counter"]
    B --> D["Sample or blank"]
    C --> D
    D --> E["Detector"]
    E --> F["Transitions and evidence"]
    F --> G["Offline replay"]
    C --> H["Motion illustration"]
```

The Python generator knows the scenario. The detector accepts samples only. The browser replays Python's decisions and uses the independent channel to illustrate movement. The illustration is derived from that counter and cannot corroborate it.

## Decision order

One row arrives every second, starting at zero. A blank is missing. Zero is a valid count. Sample age is time since last receipt. Flat duration is time since the last change. The display carries the most recent primary total with its age attached.

| Evidence | Decision |
| --- | --- |
| No baseline for either input after 5 s, or independent input stale | UNKNOWN |
| Primary age at least 5 s and independent counter rose on the last interval | TELEMETRY_LOSS |
| Primary stale without evidence of progress | UNKNOWN |
| Both inputs present this tick, neither changed for at least 5 s | LINE_STOP |
| Both present, only one unchanged for at least 5 s | UNKNOWN |
| Open incident, both present, fewer than 3 consecutive intervals of dual progress | RECOVERING |
| Open incident, incomplete evidence during clearance | UNKNOWN |
| Both advancing, no active incident or third good interval complete | RUNNING |

At startup, wait for a baseline. Short stalls and brief gaps outside an incident pass through PENDING. A new qualifying alarm takes priority over recovery. An interval needs values on **both ends** for both channels. A second interruption resets the recovery streak. A process stop clears at 42 s, a collector gap at 43 s. The extra second is required because the missing value at 39 s makes the interval ending at 40 s unverifiable.

## What this model cannot decide

- Two failed sensors that keep repeating the same fresh reading can mimic a real stop. Independence is an assumption, not a result of this lab.
- A five-second quiet period only makes sense at this simulated cadence. A slow or intentionally idle line needs a mode signal and its own threshold.
- Progress does not prove that the two totals reconcile. A persistent offset needs a separate reconciliation check.
- No plant network, controller or safety system is connected. This replay cannot establish the cause of data loss, detect malicious intent, or direct physical equipment.

## Evidence contract

UTF-8 CSV with exactly `second,primary,witness`. Time starts at zero and increases by exactly one. Empty counters explicitly record non-delivery. A reset, negative counter, duplicate tick or out-of-order time invalidates the run. Split captures at meter replacements. A stream that stops producing ticks cannot advance the detector.

`replay()` consumes a single pass in constant working memory. The CLI and web bundle deliberately materialize short traces for audit. The interactive chart is calibrated to these four fixtures. Use the CLI to replay other synthetic CSVs. The built-in export contains only the visible prefix and is a report, not a three-column input file.
