"""Single-source trend experiments. No live provider or production scoring."""
import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal, Protocol

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, HttpUrl, model_validator

from scripts.catalog import OUT, classify, save


class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_min_length=1,
                              allow_inf_nan=False)
    id: str
    source: str
    topic_id: str
    name: str
    kind: Literal["historical", "seasonal", "social"]
    at: AwareDatetime
    geography: str = Field(pattern="^[A-Z]{2}$")
    window_hours: int = Field(gt=0, strict=True)
    metric: str
    value: float | None = Field(ge=0, strict=True)
    unit: str
    normalization: str
    url: HttpUrl
    provenance: str
    access: str
    retention: str
    confidence: float = Field(ge=0, le=1, strict=True)
    synthetic: bool = Field(strict=True)

    @model_validator(mode="after")
    def check_origin(self):
        if self.synthetic != (self.source.casefold() == "synthetic"):
            raise ValueError("Inconsistent origin")
        return self


class Provider(Protocol):
    def read(self) -> list[Observation]: ...


class FileProvider:
    def __init__(self, path: Path):
        self.path = path

    def read(self) -> list[Observation]:
        rows = [Observation.model_validate(x) for x in json.loads(self.path.read_text(encoding="utf-8-sig"))]
        keys = {(r.topic_id, r.at, r.metric, r.geography, r.window_hours) for r in rows}
        if len({r.source for r in rows}) != 1 or len(keys) != len(rows) or len({r.id for r in rows}) != len(rows):
            raise ValueError("Require one source and unique observations")
        return rows


def fresh(row: Observation, as_of: datetime, ttl: timedelta) -> float | None:
    return row.value if timedelta(0) <= as_of - row.at <= ttl else None


def compare(values: list[float | None]) -> list[dict]:
    """Equally spaced windows. Reset state at gaps. Strict three-point mean."""
    results = []
    previous = growth = ema = None
    for i, value in enumerate(values):
        window = values[max(0, i-2):i+1]
        mean = sum(window)/3 if len(window) == 3 and None not in window else None
        change = value/previous-1 if value is not None and previous else None
        acceleration = change-growth if change is not None and growth is not None else None
        ema = value if ema is None or value is None else (ema+value)/2
        results.append(dict(raw=value, mean=mean, growth=change, acceleration=acceleration, ema=ema))
        previous, growth = value, change
    return results


START = datetime(2026, 1, 1, tzinfo=timezone.utc)
SERIES = {
    "stable": [20]*12,
    "viral": [2, 2, 3, 3, 4, 6, 10, 18, 32, 50, 75, 100],
    "decline": [100, 90, 65, 45, 30, 20, 10, 6, 4, 3, 2, 1],
    "seasonal": [8, 20, 60, 20]*3,
    "spike": [5]*5 + [100] + [5]*6,
    "missing": [10, None, 15, 14, 13, None, 8, 9],
}


def fixtures() -> list[Observation]:
    return [Observation(id=f"{name}-{day}", source="synthetic", topic_id=name,
                        name="Portable mini projectors" if name == "viral" else name,
                        kind={"seasonal": "seasonal", "stable": "historical"}.get(name, "social"),
                        at=START+timedelta(days=day), geography="US", window_hours=24,
                        metric="attention", value=value, unit="index", normalization="fixed 0-100",
                        url="https://example.invalid/scenarios", provenance="fictional-v1",
                        access="demo", retention="unlimited synthetic", confidence=0.0, synthetic=True)
            for name, values in SERIES.items() for day, value in enumerate(values)]


def match(topic: str, product: dict, verified_id: str | None = None) -> str:
    if verified_id and verified_id == product["id"]:
        return "exact"
    def words(text: str) -> set[str]:
        return {w.removesuffix("s") for w in re.findall("[a-z0-9]+", text.lower())}
    tokens = words(topic)
    overlap = tokens & words(product["title"])
    if len(overlap) >= 2 and len(overlap)/len(tokens) >= 2/3 and set(classify(topic, "")) & set(product["paths"]):
        return "candidate"
    return "unknown"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="Validate a permitted single-source JSON array locally")
    args = parser.parse_args()
    if args.input:
        print("Validated rows:", len(FileProvider(args.input).read()))
        return
    path = OUT / "synthetic_trends.json"
    save(path, [row.model_dump(mode="json") for row in fixtures()])
    rows = FileProvider(path).read()
    results = {}
    for key in SERIES:
        series = {r.at: r for r in rows if r.topic_id == key}
        times = [START+timedelta(days=i) for i in range(12)]
        results[key] = compare([series[t].value if t in series else None for t in times])
        results[key][-1]["latest"] = fresh(series[max(series)], times[-1], timedelta(days=2))
    save(OUT / "comparison.json", results)


if __name__ == "__main__":
    main()
