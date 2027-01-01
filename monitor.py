"""Linewatch. Offline, one-second sampling of two independent totalizers."""
from dataclasses import asdict, dataclass
from enum import Enum
from collections.abc import Iterable

STALE = 5
RECOVERY = 3
END = 60
CASES = ("stop", "loss", "blind", "normal")


class State(str, Enum):
    START = "WARMUP"
    WAIT = "PENDING"
    RUN = "RUNNING"
    STOP = "LINE_STOP"
    LOST = "TELEMETRY_LOSS"
    UNKNOWN = "UNKNOWN"
    CHECK = "RECOVERING"


@dataclass(frozen=True)
class Sample:
    second: int
    primary: int | None
    witness: int | None


@dataclass(frozen=True)
class Reading:
    second: int
    display: int | None
    primary_age: int | None
    witness_age: int | None
    state: State
    good_intervals: int


def simulate(case: str) -> Iterable[Sample]:
    """The fault switch lives here only. The detector never sees the case name."""
    if case not in CASES:
        raise ValueError(f"Unknown scenario: {case}")
    count = 12465
    for t in range(END + 1):
        fault = 16 <= t < 40
        if t and not (fault and case == "stop"):
            count += 1
        primary = None if fault and case in ("loss", "blind") else count
        witness = None if fault and case == "blind" else count
        yield Sample(t, primary, witness)


def replay(samples: Iterable[Sample]) -> Iterable[Reading]:
    """One pass with constant memory. Missing measurements are explicit ticks."""
    last = [None, None]
    seen = [None, None]
    changed = [None, None]
    previous = [None, None]
    state = State.START
    incident = False
    good = 0
    for t, row in enumerate(samples):
        if type(row.second) is not int or row.second != t:
            raise ValueError(f"Expected second {t}. Use blank counters for missing data.")
        values = [row.primary, row.witness]
        for i, count in enumerate(values):
            if count is None:
                continue
            if type(count) is not int or count < 0:
                raise ValueError(f"Invalid counter at second {t}")
            if last[i] is not None and count < last[i]:
                raise ValueError(f"Counter reset at second {t}. Start a new replay.")
            if count != last[i]:
                changed[i] = t
            last[i], seen[i] = count, t

        ages = [None if s is None else t - s for s in seen]
        pa, wa = ages
        both = None not in values
        # A reconnected sample can jump. It cannot certify progress during a gap.
        advancing = [x is not None and y is not None and x > y
                     for x, y in zip(values, previous)]
        healthy = both and all(advancing)
        fault = None
        if pa is None or wa is None:
            if t >= STALE:
                fault = State.UNKNOWN
        elif wa >= STALE:
            fault = State.UNKNOWN
        elif pa >= STALE:
            # Require current, independent evidence of movement after data went stale.
            fault = State.LOST if advancing[1] else State.UNKNOWN
        elif both and all(t - when >= STALE for when in changed):
            fault = State.STOP
        elif both and any(t - when >= STALE for when in changed):
            fault = State.UNKNOWN

        if fault is not None:
            incident, good, state = True, 0, fault
        elif incident:
            good = good + 1 if healthy else 0
            if good >= RECOVERY:
                state, incident = State.RUN, False
            elif both:
                state = State.CHECK
            else:
                state = State.UNKNOWN
        else:
            state = State.START if t == 0 else State.RUN if healthy else State.WAIT
        previous = values
        yield Reading(t, last[0], pa, wa, state, min(good, RECOVERY))


def trace(samples: Iterable[Sample]) -> list[dict]:
    rows = list(samples)
    if not rows:
        raise ValueError("No samples")
    return [asdict(row) | asdict(reading)
            for row, reading in zip(rows, replay(rows), strict=True)]


def transitions(frames):
    for i, frame in enumerate(frames):
        if i == 0 or frame["state"] != frames[i-1]["state"]:
            yield i, frame["state"]
