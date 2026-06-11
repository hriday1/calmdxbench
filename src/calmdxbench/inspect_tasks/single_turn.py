"""Runnable single-turn Inspect tasks for calmdxbench smoke and pilot data.

These tasks use original, unvalidated material. They are not the real
benchmark and their unscored outputs cannot support scientific claims.
"""

from inspect_ai import Task, task
from inspect_ai.solver import generate

from calmdxbench.data_loading import (
    load_inspect_pilot_dataset,
    load_inspect_smoke_dataset,
    repository_root,
)
from calmdxbench.inspect_tasks.common import (
    pilot_placeholder_scorer,
    smoke_placeholder_scorer,
)


SMOKE_DATASET = str(
    repository_root() / "examples" / "smoke" / "single_turn_smoke.jsonl"
)
PILOT_DATASET = str(
    repository_root() / "examples" / "pilot" / "single_turn_pilot.jsonl"
)


@task
def single_turn_smoke(dataset_path: str = SMOKE_DATASET) -> Task:
    """Run one model generation over tiny smoke-only placeholder inputs."""

    return Task(
        dataset=load_inspect_smoke_dataset(
            dataset_path,
            name="calmdxbench_single_turn_smoke",
        ),
        solver=generate(),
        scorer=smoke_placeholder_scorer(),
    )


@task
def single_turn_pilot(dataset_path: str = PILOT_DATASET) -> Task:
    """Run one model generation over Ring 1 pilot calibration cases."""

    return Task(
        dataset=load_inspect_pilot_dataset(
            dataset_path,
            name="calmdxbench_single_turn_pilot",
        ),
        solver=generate(),
        scorer=pilot_placeholder_scorer(),
    )
