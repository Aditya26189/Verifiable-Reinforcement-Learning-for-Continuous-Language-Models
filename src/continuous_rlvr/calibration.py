"""Versioned response contracts for the paired calibration."""

from typing import Any

from .codec import canonical, sha256
from .config import CALIBRATION_BARE_JSON, CALIBRATION_WRAPPED, Arm
from .tasks import WRAPPED_ANSWER_INSTRUCTION, Task, grade

PROMPT_MANIFEST = "prompts.jsonl"
BARE_JSON_INSTRUCTION = (
    'Return only one JSON object with exactly "material", '
    '"b_mm", and "h_mm". Any feasible design is accepted.'
)


def calibration_messages(task: Task, arm_id: str) -> list[dict[str, str]]:
    if arm_id == CALIBRATION_WRAPPED:
        return task.messages
    if arm_id != CALIBRATION_BARE_JSON:
        raise ValueError("Unrecognized calibration prompt format")
    user = task.messages[-1]
    if user["role"] != "user" or not user["content"].endswith(WRAPPED_ANSWER_INSTRUCTION):
        raise ValueError("Calibration task is missing the historical response instruction")
    content = user["content"].removesuffix(WRAPPED_ANSWER_INSTRUCTION) + BARE_JSON_INSTRUCTION
    return [*task.messages[:-1], {"role": "user", "content": content}]


def calibration_prompt_bytes(tasks: list[Task], arms: tuple[Arm, ...]) -> bytes:
    lines = []
    for task in tasks:
        for arm in arms:
            messages = calibration_messages(task, arm.arm_id)
            lines.append(
                canonical(
                    {
                        "task_id": task.task_id,
                        "arm_id": arm.arm_id,
                        "messages": messages,
                        "prompt_sha256": sha256(canonical(messages)),
                    }
                )
                + b"\n"
            )
    return b"".join(lines)


def calibration_verdict(task: Task, response: str, arm_id: str) -> dict[str, Any]:
    """Apply each format contract and score either extractable schema with the same oracle."""
    wrapped = grade(task, response)
    bare = None
    if "<answer>" not in response and "</answer>" not in response:
        bare = grade(task, "<answer>" + response + "</answer>")
    if arm_id not in {CALIBRATION_WRAPPED, CALIBRATION_BARE_JSON}:
        raise ValueError("Unrecognized calibration response format")
    matched = wrapped if arm_id == CALIBRATION_WRAPPED else bare
    shared = wrapped if wrapped["parse_ok"] or bare is None else bare
    return {
        "format_compliant": bool(matched and matched["parse_ok"]),
        "schema_extractable": shared["parse_ok"],
        "domain_valid": shared["parse_ok"] and "domain" not in shared["failures"],
        "selected_material": shared["selected_mode"],
        "material_feasible": shared["selected_viable"],
        "design": shared["design"],
        "physical_pass": shared["strict_pass"],
        "format_specific_pass": bool(matched and matched["strict_pass"]),
        "historical_strict_pass": wrapped["strict_pass"],
        "failures": shared["failures"],
    }
