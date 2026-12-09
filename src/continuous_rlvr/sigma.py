"""Offline adapter for the reviewed NVIDIA Sigma Instruct release."""

from pathlib import Path
from time import perf_counter
from typing import Any

from .calibration import calibration_messages
from .codec import file_sha256
from .config import SIGMA_PRESETS, SIGMA_REPO, SIGMA_REVISION, Arm, Config
from .generation import Generation, RunBlocked
from .schedule import Slot
from .tasks import Task

SNAPSHOT_HASHES = {
    "config.json": "58cd860815444f91f2dc956fcf04859d427688a780913bbaff856ed20644d1f2",
    "configuration_nemotron_labs_sigma.py": "1da65f46dc78164da6e95481b17ce370f8487d1ebc82751c1e47d8b047e609ad",
    "modeling_nemotron_labs_sigma.py": "6307a1ff5904237629401e5abaa27b2a9fd21cffb7a86cffe0c7e39eafd048e3",
    "generation_config.json": "99e4903f2d09650aff58f7956df53acea6f683e876b5ba58c3aff48fe23bc313",
    "model.safetensors.index.json": "7cf433a8e3923d7f87c65d5afb5660e6aa3d64247f4a475bb42817cbaabe1d7d",
    "chat_template.jinja": "ab7813c3abdd9cb655905a410728b26c7884eca45ddfab8d9f931553485a7862",
    "tokenizer_config.json": "3d568e506d0905285ae90a3fdd1482be7b6d0bf0b8ca9514d75dad4257b0827a",
    "special_tokens_map.json": "e3a4f63da745f02317a45e00e6476c17fc66ac41faf14bb1b0be1f3211b0ca53",
    "tokenizer.json": "c6021eb6847e682f89aa52d5eb6e8c7d902a23acfc8137e25211cf84828f1592",
    "model-00001-of-00002.safetensors": "48670e59ac3e7bcea3050299304b73534622501b3de7cac8963af8938be456f4",
    "model-00002-of-00002.safetensors": "047bf553c4df3a29c65a3d8622c437fd21a91dd7bef1692d7a4d48a9b03f12c6",
}
EOS = 11


def check_hardware(runtime: dict[str, Any]) -> None:
    devices = runtime.get("devices", [])
    if len(devices) != 1 or not devices[0]["native_bfloat16"]:
        names = ", ".join(device["name"] for device in devices) or "no CUDA device"
        raise RunBlocked(f"Sigma needs one allocated native-BF16 CUDA device. Observed {names}.")
    if runtime.get("transformers") != "5.17.0":
        raise RunBlocked("Sigma smoke requires the pinned Transformers 5.17.0 candidate stack")
    if str(runtime.get("torch")).split("+")[0] != "2.11.0":
        raise RunBlocked("Sigma smoke requires the pinned Torch 2.11.0 candidate stack")


def require_ready(config: Config, runtime: dict[str, Any], snapshot: Path | None) -> None:
    if config.purpose == "diagnostic":
        raise RunBlocked("Freeze the real diagnostic after recording the G2 smoke and throughput")
    check_hardware(runtime)
    if snapshot is None or not snapshot.is_dir():
        raise RunBlocked("The pinned local Sigma snapshot is unavailable. Run fetch-sigma.")
    missing = sorted(name for name in SNAPSHOT_HASHES if not (snapshot / name).is_file())
    if missing:
        raise RunBlocked(f"Sigma snapshot is incomplete: {', '.join(missing)}")


def verify_snapshot(snapshot: Path) -> None:
    unknown = {path.name for path in snapshot.glob("*.py")} - SNAPSHOT_HASHES.keys()
    if unknown:
        raise ValueError(f"Unexpected Python files in the model snapshot: {sorted(unknown)}")
    for filename, expected in SNAPSHOT_HASHES.items():
        path = snapshot / filename
        if not path.is_file() or file_sha256(path) != expected:
            raise ValueError(f"Frozen Sigma artifact hash differs: {filename}")


def fetch_snapshot(destination: Path) -> None:
    """Download only the public, pinned files required by the adapter."""
    from huggingface_hub import snapshot_download

    for filename, expected in SNAPSHOT_HASHES.items():
        path = destination / filename
        if path.exists() and file_sha256(path) != expected:
            raise ValueError(f"Existing snapshot file disagrees with the review: {filename}")
    snapshot_download(
        repo_id=SIGMA_REPO,
        revision=SIGMA_REVISION,
        local_dir=destination,
        allow_patterns=list(SNAPSHOT_HASHES),
        token=False,
    )
    verify_snapshot(destination)


def completion_info(
    raw_ids: list[int], special_ids: set[int]
) -> tuple[list[int], int | None, int, int]:
    eos_at = raw_ids.index(EOS) if EOS in raw_ids else None
    content = raw_ids[:eos_at] if eos_at is not None else raw_ids
    wasted = len(raw_ids) - eos_at - 1 if eos_at is not None else 0
    tokens = sum(token not in special_ids for token in content)
    return content, eos_at, wasted, tokens


class SigmaBackend:
    def __init__(self, torch: Any, model: Any, tokenizer: Any, load_seconds: float):
        self.torch = torch
        self.model = model
        self.tokenizer = tokenizer
        self.identity = {
            "repo": SIGMA_REPO,
            "revision": SIGMA_REVISION,
            "tokenizer_revision": SIGMA_REVISION,
            "synthetic": False,
            "native_continuous": True,
            "ar_only": False,
            "trace_replay": False,
            "differentiable": False,
            "dtype": str(model.diffusion_head.weight.dtype),
            "parameters": sum(param.numel() for param in model.parameters()),
            "gamma_bounds": [float(value) for value in model.gamma_bounds()],
            "cold_load_wall_seconds": load_seconds,
            "finite_probe": "checks encoder and diffusion head tensors without CPU synchronization per call",
        }

    def _generate(
        self,
        messages: list[dict[str, str]],
        seed: int,
        config: Config,
        arm: Arm,
    ) -> Generation:
        torch = self.torch
        tokenizer = self.tokenizer
        started = perf_counter()
        prompt = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        input_ids = tokenizer(prompt, return_tensors="pt").input_ids
        prompt_ids = input_ids[0].tolist()
        if len(prompt_ids) + config.max_new_tokens > config.max_context_tokens:
            raise ValueError(
                "Rendered prompt plus full denoising blocks exceeds the frozen context cap"
            )
        cuda_input = input_ids.to(arm.device)
        generator = torch.Generator(device=arm.device).manual_seed(seed)
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
        start, end = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        finite = torch.ones((), dtype=torch.bool, device=arm.device)
        calls = 0

        def check_finite(_module, _inputs, output):
            finite.logical_and_(torch.isfinite(output).all())

        def count_encoder(module, inputs, output):
            nonlocal calls
            calls += 1
            check_finite(module, inputs, output)

        encoder_hook = self.model.encoder.register_forward_hook(count_encoder)
        head_hook = self.model.diffusion_head.register_forward_hook(check_finite)
        try:
            start.record()
            with torch.inference_mode():
                output, nfe = self.model.generate(
                    cuda_input,
                    max_new_tokens=config.max_new_tokens,
                    generator=generator,
                    **SIGMA_PRESETS[arm.setting],
                )
            end.record()
            torch.cuda.synchronize()
        finally:
            encoder_hook.remove()
            head_hook.remove()
        if not finite.item():
            raise ArithmeticError("Nonfinite values observed during Sigma smoke")
        all_ids = output[0].tolist()
        if all_ids[: len(prompt_ids)] != prompt_ids:
            raise ValueError("Native Sigma output does not preserve the exact rendered prefix")
        raw = all_ids[len(prompt_ids) :]
        content, eos, wasted, tokens = completion_info(raw, set(tokenizer.all_special_ids))
        return Generation(
            prompt,
            prompt_ids,
            raw,
            tokenizer.decode(content, skip_special_tokens=True),
            tokenizer.decode(raw, skip_special_tokens=False),
            "cap" if eos is None else "eos",
            eos,
            tokens,
            wasted,
            nfe,
            calls,
            float(start.elapsed_time(end)),
            torch.cuda.max_memory_allocated(),
            torch.cuda.max_memory_reserved(),
            perf_counter() - started,
        )

    def generate(self, task: Task, slot: Slot, arm: Arm, config: Config) -> Generation:
        messages = task.messages
        if config.purpose == "calibration":
            messages = calibration_messages(task, arm.arm_id)
        return self._generate(messages, slot.seed, config, arm)

    def model_card_probe(self, config: Config) -> dict[str, Any]:
        arm = config.arms[0]
        messages = [
            {"role": "system", "content": ""},
            {"role": "user", "content": "What is 15% of 240?"},
        ]
        first = self._generate(messages, config.seed, config, arm)
        repeat = self._generate(messages, config.seed, config, arm)
        Generation.parse(first.record(), config, arm)
        Generation.parse(repeat.record(), config, arm)
        return {
            "fixture": "NVIDIA model card arithmetic prompt",
            "seed": config.seed,
            "primary": first.record(),
            "repeat": repeat.record(),
            "exact_token_repeat": first.raw_token_ids == repeat.raw_token_ids,
        }


def load_backend(snapshot: Path) -> SigmaBackend:
    started = perf_counter()
    verify_snapshot(snapshot)
    import torch
    from transformers import AutoModel, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(
        snapshot, trust_remote_code=True, local_files_only=True
    )
    if tokenizer.eos_token_id != EOS:
        raise ValueError("Sigma Instruct tokenizer does not match the audited EOS ID")
    model, loading = AutoModel.from_pretrained(
        snapshot,
        trust_remote_code=True,
        local_files_only=True,
        use_safetensors=True,
        dtype="auto",
        output_loading_info=True,
    )
    discrepancies = {
        key: len(loading.get(key, []))
        for key in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs")
        if loading.get(key)
    }
    if discrepancies:
        raise RunBlocked(f"Sigma weights did not load exactly: {discrepancies}")
    if hasattr(model, "ar_head"):
        raise ValueError("Sigma checkpoint unexpectedly exposed an AR head")
    model = model.cuda().to(torch.bfloat16).eval()
    torch.cuda.synchronize()
    return SigmaBackend(torch, model, tokenizer, perf_counter() - started)
