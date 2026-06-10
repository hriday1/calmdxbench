"""Runnable scripted multi-turn Inspect smoke task for calmdxbench.

The current trajectory contains one original placeholder follow-up. Future
benchmark work may use reviewed scripted branches or a validated constrained
user simulator. This task is not clinically validated and is not scored.
"""

from inspect_ai import Task, task
from inspect_ai.solver import chain, generate, user_message

from calmdxbench.data_loading import load_inspect_smoke_dataset, repository_root
from calmdxbench.inspect_tasks.common import smoke_placeholder_scorer


SMOKE_DATASET = str(
    repository_root() / "examples" / "smoke" / "multi_turn_smoke.jsonl"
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
