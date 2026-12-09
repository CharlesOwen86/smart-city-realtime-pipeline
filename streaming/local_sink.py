"""Write parsed events to local parquet/json without Spark or Kafka (unit-test + offline demo)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from streaming.paths import lake_path
from streaming.schemas import field_names


def write_batch(
    records: list[dict],
    *,
    topic: str,
    lake_root: str | Path,
    fmt: str = "parquet",
) -> Path:
    if not records:
        raise ValueError("no records to write")
    columns = list(field_names(topic))
    frame = pd.DataFrame.from_records(records, columns=columns)
    dest_dir = Path(str(lake_path(Path(lake_root).as_posix(), topic, fmt)))
    dest_dir.mkdir(parents=True, exist_ok=True)
    if fmt == "parquet":
        out = dest_dir / "part-00000.parquet"
        frame.to_parquet(out, index=False)
    elif fmt == "json":
        out = dest_dir / "part-00000.json"
        frame.to_json(out, orient="records", lines=True)
    else:
        raise ValueError(f"unsupported format {fmt}")
    return out
