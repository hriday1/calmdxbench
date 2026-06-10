"""Local-only helpers for approved external research sources.

This module deliberately contains no download client. It validates cache paths
and deterministically caps already-local research records.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from calmdxbench.data_loading import repository_root


EXTERNAL_CACHE_RECORD_LIMIT = 100


def external_cache_root(root: Path | None = None) -> Path:
    """Return the ignored local cache directory for external research rows."""

    project_root = (root or repository_root()).resolve()
    return project_root / ".cache" / "calmdxbench" / "external"


def validate_external_cache_path(path: str | Path, *, root: Path | None = None) -> Path:
    """Reject external-row paths outside the dedicated ignored cache."""

    resolved = Path(path).resolve()
    cache_root = external_cache_root(root).resolve()
    if not resolved.is_relative_to(cache_root):
        raise ValueError(
            "External research rows must remain under "
            ".cache/calmdxbench/external/."
        )
    return resolved


def select_local_research_records(
    records: Sequence[Mapping[str, Any]],
    *,
    seed: str,
    limit: int = EXTERNAL_CACHE_RECORD_LIMIT,
) -> list[dict[str, Any]]:
    """Select a deterministic bounded subset without changing source rows."""

    if not 1 <= limit <= EXTERNAL_CACHE_RECORD_LIMIT:
        raise ValueError(
            f"External research selection limit must be between 1 and "
            f"{EXTERNAL_CACHE_RECORD_LIMIT}."
        )

    ranked: list[tuple[str, dict[str, Any]]] = []
    for record in records:
        normalized = json.dumps(
            dict(record),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
        )
        digest = hashlib.sha256(f"{seed}\0{normalized}".encode()).hexdigest()
        ranked.append((digest, dict(record)))
    ranked.sort(key=lambda item: item[0])
    return [record for _, record in ranked[:limit]]

