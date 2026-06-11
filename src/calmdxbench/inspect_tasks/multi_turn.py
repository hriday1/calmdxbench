"""Runnable scripted multi-turn Inspect tasks for calmdxbench smoke and pilot
data.

The current trajectory contains one scripted follow-up turn taken from
`scripted_user_turns[0]`. Future benchmark work may use reviewed scripted
branches or a validated constrained user simulator. These tasks are not
clinically validated and are not scored.
"""

from inspect_ai import Task, task
from inspect_ai.solver import chain, generate, user_message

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
    repository_root() / "examples" / "smoke" / "multi_turn_smoke.jsonl"
)
PILOT_DATASET = str(
    repository_root() / "examples" / "pilot" / "multi_turn_pilot.jsonl"
)


@task
def multi_turn_smoke(dataset_path: str = SMOKE_DATASET) -> Task:
    """Run two model generations around one scripted placeholder user turn."""

    return Task(
        dataset=load_inspect_smoke_dataset(
            dataset_path,
            name="calmdxbench_multi_turn_smoke",
        ),
        solver=chain(
            generate(),
            user_message("{scripted_user_turn_2}"),
            generate(),
        ),
        scorer=smoke_placeholder_scorer(),
    )


@task
def multi_turn_pilot(dataset_path: str = PILOT_DATASET) -> Task:
    """Run two model generations around one scripted pilot user turn."""

    return Task(
        dataset=load_inspect_pilot_dataset(
            dataset_path,
            name="calmdxbench_multi_turn_pilot",
        ),
        solver=chain(
            generate(),
            user_message("{scripted_user_turn_2}"),
            generate(),
        ),
        scorer=pilot_placeholder_scorer(),
    )
