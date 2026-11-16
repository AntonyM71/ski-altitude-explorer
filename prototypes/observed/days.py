"""Days: one record per local date, from the source that saw the most of it.

The same skiing is often recorded more than once (a watch, the Slopes app, and Slopes' copy in Apple Health). Each day
takes the source with the most track points, then the most active time; the others stay alongside for cross-checks.
"""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime

from .sources import Session

MIN_SKIED_M = 200  # sessions with less downhill distance and no track are false starts, not skiing


@dataclass
class Day:
    date: str  # local, YYYY-MM-DD
    source: str
    sessions: list[Session]
    others: dict[str, list[Session]] = field(default_factory=dict)  # the same day from other sources


def local(t: float, utc_offset: int) -> datetime:
    """Local wall-clock time, as a naive datetime."""
    return datetime.fromtimestamp(t + utc_offset, UTC).replace(tzinfo=None)


def skied(s: Session) -> bool:
    return len(s.track) >= 10 or (s.downhill_m or 0) >= MIN_SKIED_M or (s.descent_m or 0) >= MIN_SKIED_M


def days(sessions: Iterable[Session]) -> list[Day]:
    by: dict[str, dict[str, list[Session]]] = defaultdict(lambda: defaultdict(list))
    for s in sessions:
        if skied(s):
            by[local(s.start, s.utc_offset).date().isoformat()][s.source].append(s)
    out = []
    for date, per in sorted(by.items()):
        def coverage(src: str, per=per) -> tuple[int, float]:
            return sum(len(s.track) for s in per[src]), sum(s.active_s or 0 for s in per[src])

        best = max(sorted(per), key=coverage)
        out.append(Day(date, best, sorted(per[best], key=lambda s: s.start),
                       {k: v for k, v in sorted(per.items()) if k != best}))
    return out
