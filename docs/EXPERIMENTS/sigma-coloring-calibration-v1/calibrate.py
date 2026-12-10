"""Prepare, execute or independently regrade the bounded coloring calibration."""

import argparse
import signal
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean, median
from time import monotonic, perf_counter

from continuous_rlvr.codec import canonical, file_sha256, read_json, sha256, utc_now, write_json
from continuous_rlvr.coloring import brute_force, grade, graph_shape, read_families, solve
from continuous_rlvr.config import SIGMA_REPO, SIGMA_REVISION, Config
from continuous_rlvr.generation import Generation
from continuous_rlvr.metrics import mode_metrics
from continuous_rlvr.provenance import runtime_identity, source_identity
from continuous_rlvr.sigma import check_hardware, load_backend

HERE = Path(__file__).resolve().parent
EXPERIMENT = HERE.name
SEED = 2026121001
VARIANTS = ("base", "switch", "sham")
SETTINGS = {
    "reference": {
        "repo": "Qwen/Qwen2.5-0.5B-Instruct",
        "revision": "7ae557604adf67be50417f59c2c2f167def9a775",
        "dtype": "float32",
        "device": "cpu",
        "threads": 4,
        "sampling": {"temperature": 0.7, "top_p": 0.95, "top_k": 0, "do_sample": True},
    },
    "sigma": {
        "repo": SIGMA_REPO,
        "revision": SIGMA_REVISION,
        "dtype": "bfloat16",
        "device": "cuda:0",
        "preset": "card-ddim-32",
        "stopping": "native-full-block-budget",
    },
}
REFERENCE_HASHES = {
    "config.json": "18e18afcaccafade98daf13a54092927904649e1dd4eba8299ab717d5d94ff45",
    "generation_config.json": "e558847a8b4402616f1273797b015104dc266fe4b520056fca88823ba8f8ebe6",
    "model.safetensors": "fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe",
    "tokenizer.json": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
    "tokenizer_config.json": "5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583",
}
T4_REFERENCE = "reference-t4"
T4_FP32_REFERENCE = "reference-t4-fp32"
T4_EXAMPLE_REFERENCE = "reference-t4-fp32-example-v1"
T4_SETTINGS = {
    "repo": "Qwen/Qwen2.5-1.5B-Instruct",
    "revision": "989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
    "device": "cuda:0",
    "dtype": "float16",
    "transformers": "5.8.0",
    "eos_ids": [151645, 151643],
    "pad_id": 151643,
    "sampling": SETTINGS["reference"]["sampling"],
}
T4_HASHES = {
    "config.json": "98d2ff8cc47488d08a2b0b3acf4eb99ef210779b42bd48605f6b8e36acdbf670",
    "model.safetensors": "dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee",
    "tokenizer.json": REFERENCE_HASHES["tokenizer.json"],
    "tokenizer_config.json": REFERENCE_HASHES["tokenizer_config.json"],
}
T4_MODELS = {
    T4_REFERENCE: T4_SETTINGS,
    T4_FP32_REFERENCE: {**T4_SETTINGS, "dtype": "float32"},
    T4_EXAMPLE_REFERENCE: {**T4_SETTINGS, "dtype": "float32", "prompt": "worked-example-v1"},
}
EXAMPLE_PREFIX = (
    "Use plain JSON for the answer. The first non-whitespace character must be [ and "
    "the last must be ]. Do not add Markdown, code fences, or an explanation.\n\n"
    "Worked example: vertices 1 through 4, edges (1,2), (1,3), (1,4), (2,3), (2,4). "
    "Vertices 1, 2, and 3 keep colors 1, 2, and 3. The answer is this line:\n"
    "[1,2,3,3]\n\nNow solve the separate graph below.\n"
)
EXAMPLE_PROMPTS_SHA256 = "e92d2ec23f1c1a7b557a8e7853f97cd958163f07b73a18c5e5744c682bb772e6"
MAX_NEW = 64
MAX_CONTEXT = 4096
INFERENCE_SECONDS = 600


def build_plan():
    families = read_families(HERE / "families.json")
    tasks = {
        getattr(family, case).task_id: getattr(family, case)
        for family in families
        for case in VARIANTS
    }
    modes = {key: solve(task) for key, task in tasks.items()}
    shapes = {key: graph_shape(task) for key, task in tasks.items()}
    if len(set(shapes.values())) != len(tasks) or any(
        modes[key] != brute_force(task) for key, task in tasks.items()
    ):
        raise ValueError("Graph isomorphism overlap or exact solvers disagree")
    certificates = {}
    for family in families:
        base, switch, sham = (modes[getattr(family, case).task_id] for case in VARIANTS)
        if not (len(switch) >= 2 and switch < base == sham):
            raise ValueError(f"Uncertified paired interventions in {family.family_id}")
        certificates[family.family_id] = {
            "difficulty": family.difficulty,
            "base_modes": sorted(base),
            "switch_modes": sorted(switch),
            "sham_modes": sorted(sham),
            "invalidated_modes": sorted(base - switch),
        }
    slots = []
    for draw in range(2):
        for index, family in enumerate(families):
            start = (index + draw) % len(VARIANTS)
            for variant in VARIANTS[start:] + VARIANTS[:start]:
                task_id = getattr(family, variant).task_id
                key = [EXPERIMENT, family.family_id, variant, draw]
                seeds = {
                    model: int(sha256(canonical([SEED, model, *key]))[:16], 16) % 2**63
                    for model in SETTINGS
                }
                slots.append(
                    {
                        "slot_id": sha256(canonical(key)),
                        "task_id": task_id,
                        "family_id": family.family_id,
                        "difficulty": family.difficulty,
                        "variant": variant,
                        "draw": draw,
                        "seeds": seeds,
                    }
                )
    seeds = [seed for slot in slots for seed in slot["seeds"].values()]
    if len(set(seeds)) != len(seeds):
        raise ValueError("Duplicate sampling seeds")
    plan = {
        "experiment": EXPERIMENT,
        "seed": SEED,
        "max_new_tokens": MAX_NEW,
        "max_context_tokens": MAX_CONTEXT,
        "inference_seconds_cap": INFERENCE_SECONDS,
        "models": SETTINGS,
        "reference_asset_hashes": REFERENCE_HASHES,
        "inputs": {name: file_sha256(HERE / name) for name in ("families.json", "protocol.md")},
        "slots": slots,
        "prompts": {key: task.messages for key, task in tasks.items()},
        "certificates": certificates,
        "excluded_confirmation_shapes": {
            key: sha256(canonical(shape)) for key, shape in shapes.items()
        },
    }
    return tasks, plan


def sigma_config() -> Config:
    settings = SETTINGS["sigma"]
    return Config.parse(
        {
            "schema_version": "1.0",
            "experiment_id": EXPERIMENT,
            "purpose": "smoke",
            "seed": SEED,
            "arms": [
                {
                    "arm_id": "sigma",
                    "backend": "sigma_native",
                    "repo_id": settings["repo"],
                    "revision": settings["revision"],
                    "dtype": settings["dtype"],
                    "device": settings["device"],
                    "setting": settings["preset"],
                }
            ],
            "sampling": {
                "max_new_tokens": MAX_NEW,
                "max_context_tokens": MAX_CONTEXT,
                "batch_size": 1,
                "samples_per_task": 2,
            },
            "budget": {"wall_seconds_cap": INFERENCE_SECONDS, "max_cost_usd": 0},
            "analysis": {"ks": [1, 2], "bootstrap_seed": SEED, "bootstrap_replicates": 1},
        }
    )


def uniform_baseline(tasks, plan):
    probabilities = {"panel": {case: [] for case in VARIANTS}}
    expected_opportunities = Fraction()
    for slot in plan["slots"]:
        task = tasks[slot["task_id"]]
        tier, case = slot["difficulty"], slot["variant"]
        certificate = plan["certificates"][slot["family_id"]]
        population = 3 ** (task.vertices - 3)
        probability = Fraction(len(certificate[f"{case}_modes"]), population)
        probabilities.setdefault(tier, {variant: [] for variant in VARIANTS})[case].append(
            probability
        )
        probabilities["panel"][case].append(probability)
        if case == "base":
            expected_opportunities += Fraction(len(certificate["invalidated_modes"]), population)
    return {
        "strict_pass_probability": {
            tier: {case: str(mean(values)) for case, values in cases.items()}
            for tier, cases in probabilities.items()
        },
        "expected_panel_passes": str(
            sum(sum(values) for values in probabilities["panel"].values())
        ),
        "expected_invalidated_correct_base_draws": str(expected_opportunities),
    }


def prompts_for(plan, model):
    if model != T4_EXAMPLE_REFERENCE:
        return plan["prompts"]
    prompts = {
        task: [{"role": "user", "content": EXAMPLE_PREFIX + messages[0]["content"]}]
        for task, messages in plan["prompts"].items()
    }
    if sha256(canonical(prompts)) != EXAMPLE_PROMPTS_SHA256:
        raise ValueError("The worked-example prompts disagree with the frozen digest")
    return prompts


def check_t4(runtime):
    devices = runtime["devices"]
    if not devices or devices[0]["compute"] != [7, 5] or not devices[0]["name"].endswith(" T4"):
        raise ValueError("The reference requires a Tesla T4 at CUDA index zero")
    if runtime["transformers"] != T4_SETTINGS["transformers"]:
        raise ValueError("The T4 reference requires the frozen Transformers version")


def reference_backend(snapshot, model_id="reference"):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

    use_t4 = model_id in T4_MODELS
    settings = T4_MODELS[model_id] if use_t4 else SETTINGS["reference"]
    hashes = T4_HASHES if use_t4 else REFERENCE_HASHES
    for name, digest in hashes.items():
        if file_sha256(snapshot / name) != digest:
            raise ValueError(f"Reference asset hash differs: {name}")
    if use_t4:
        torch.cuda.set_device(0)
    else:
        torch.set_num_threads(settings["threads"])
    tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True)
    model, info = AutoModelForCausalLM.from_pretrained(
        snapshot,
        local_files_only=True,
        use_safetensors=True,
        dtype=getattr(torch, settings["dtype"]),
        attn_implementation="eager",
        output_loading_info=True,
    )
    if any(
        info.get(key)
        for key in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs")
    ):
        raise ValueError("The reference model reported a weight loading discrepancy")
    model.to(settings["device"]).eval()
    if use_t4:
        model.generation_config = GenerationConfig(
            eos_token_id=settings["eos_ids"],
            pad_token_id=settings["pad_id"],
            use_cache=True,
        )
    eos = model.generation_config.eos_token_id
    eos_ids = {eos} if isinstance(eos, int) else set(eos)

    def generate(messages, seed):
        start = perf_counter()
        prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        tokens = tokenizer(prompt, add_special_tokens=False, return_tensors="pt")
        prompt_ids = tokens.input_ids[0].tolist()
        if len(prompt_ids) + MAX_NEW > MAX_CONTEXT:
            raise ValueError("Reference context cap exceeded")
        measurements = {}
        if use_t4:
            tokens = tokens.to(settings["device"])
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
            begin, end = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        with torch.inference_mode(), torch.random.fork_rng(devices=[0] if use_t4 else []):
            if use_t4:
                torch.cuda.manual_seed(seed)
                begin.record()
            else:
                torch.random.default_generator.manual_seed(seed)
            output = model.generate(**tokens, max_new_tokens=MAX_NEW, **settings["sampling"])[0]
        if use_t4:
            end.record()
            torch.cuda.synchronize()
            measurements = {
                "cuda_ms": float(begin.elapsed_time(end)),
                "peak_allocated_bytes": torch.cuda.max_memory_allocated(),
                "peak_reserved_bytes": torch.cuda.max_memory_reserved(),
            }
        output = output.tolist()
        if output[: len(prompt_ids)] != prompt_ids:
            raise ValueError("Reference generation altered its prompt")
        raw = output[len(prompt_ids) :]
        stop = next((i for i, token in enumerate(raw) if token in eos_ids), None)
        return {
            "rendered_prompt": prompt,
            "prompt_ids": prompt_ids,
            "raw_token_ids": raw,
            "response": tokenizer.decode(raw[:stop], skip_special_tokens=True),
            "raw_response": tokenizer.decode(raw, skip_special_tokens=False),
            "eos_index": stop,
            "wall_seconds": perf_counter() - start,
            **measurements,
        }

    return generate


def execute(tasks, plan, model, snapshot, out):
    source = source_identity()
    if not source["commit"] or source["dirty"]:
        raise ValueError("Run from the committed calibration source")
    prompts = prompts_for(plan, model)
    start = monotonic()
    runtime = runtime_identity(probe_gpu=True)
    gpu = model != "reference"
    if gpu and not hasattr(signal, "setitimer"):
        raise ValueError("GPU calibration requires the POSIX wall-clock watchdog")
    if model == "sigma":
        check_hardware(runtime)
        config = sigma_config()
        arm = config.arms[0]
        backend = load_backend(snapshot)

        def generate(messages, seed):
            record = backend._generate(messages, seed, config, arm).record()
            return Generation.parse(record, config, arm).record()

        identity = backend.identity
    elif model in T4_MODELS:
        check_t4(runtime)
        generate = reference_backend(snapshot, model)
        identity = {**T4_MODELS[model], "asset_hashes": T4_HASHES}
    else:
        generate = reference_backend(snapshot)
        identity = SETTINGS[model]
    seed_key = "reference" if model in T4_MODELS else model
    out.mkdir(parents=True, exist_ok=False)
    write_json(
        out / "receipt.json",
        {
            "model": model,
            "runtime": runtime,
            "source": source,
            "started_utc": utc_now(),
            "plan_sha256": sha256(canonical(plan)),
            "runner_sha256": file_sha256(Path(__file__)),
            "preparation_wall_seconds": monotonic() - start,
            "backend_identity": identity,
            "prompt_sha256": sha256(canonical(prompts)),
        },
    )
    deadline = monotonic() + INFERENCE_SECONDS - 30
    if gpu:
        # Atomic draw files remain available for regrading after a hard stop.
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        signal.setitimer(signal.ITIMER_REAL, INFERENCE_SECONDS)
    for slot in plan["slots"]:
        if monotonic() >= deadline:
            break
        task = tasks[slot["task_id"]]
        seed = slot["seeds"][seed_key]
        draw = generate(prompts[task.task_id], seed)
        verdict, mode = grade(task, draw["response"])
        write_json(
            out / "draws" / f"{slot['slot_id']}.json",
            {
                "slot": slot,
                "seed": seed,
                "generation": draw,
                "verdict": verdict,
                "mode": mode,
            },
        )
    if gpu:
        signal.setitimer(signal.ITIMER_REAL, 0)
    result = regrade(tasks, plan, out)
    write_json(out / "regrade.json", result)
    print(canonical(result).decode())
    return 0 if result["complete"] else 3


def regrade(tasks, plan, out):
    receipt = read_json(out / "receipt.json")
    model = receipt["model"]
    if model not in (*SETTINGS, *T4_MODELS) or receipt["plan_sha256"] != sha256(canonical(plan)):
        raise ValueError("The receipt differs from the frozen model or plan")
    seed_key = "reference" if model in T4_MODELS else model
    if model in T4_MODELS:
        check_t4(receipt["runtime"])
        if receipt["backend_identity"] != {**T4_MODELS[model], "asset_hashes": T4_HASHES}:
            raise ValueError("T4 reference identity differs from the frozen runtime")
    if model == T4_EXAMPLE_REFERENCE:
        if receipt.get("prompt_sha256") != sha256(canonical(prompts_for(plan, model))):
            raise ValueError("The receipt does not identify the frozen worked-example prompts")
    by_slot = {slot["slot_id"]: slot for slot in plan["slots"]}
    draws = {}
    elapsed = []
    verdicts = {tier: Counter() for tier in ("easy", "intermediate")}
    variants = {case: Counter() for case in VARIANTS}
    for path in (out / "draws").glob("*.json"):
        record = read_json(path)
        slot = by_slot.get(path.stem)
        if slot is None or slot != record["slot"] or slot["seeds"][seed_key] != record["seed"]:
            raise ValueError("Unexpected or altered slot")
        task = tasks[slot["task_id"]]
        verdict, mode = grade(task, record["generation"]["response"])
        if [verdict, list(mode) if mode is not None else None] != [
            record["verdict"],
            record["mode"],
        ]:
            raise ValueError("Stored and independently computed coloring verdicts differ")
        draws[slot["family_id"], slot["variant"], slot["draw"]] = mode
        verdicts[slot["difficulty"]][verdict] += 1
        variants[slot["variant"]][verdict] += 1
        elapsed.append(record["generation"]["wall_seconds"])
    gates = {"easy": 9, "intermediate": 4}
    recoveries, opportunity_families = Counter(), set()
    for family, cert in plan["certificates"].items():
        invalidated = {tuple(mode) for mode in cert["invalidated_modes"]}
        for draw in range(2):
            if draws.get((family, "base", draw)) in invalidated:
                recoveries["opportunities"] += 1
                opportunity_families.add(family)
                for case in ("switch", "sham"):
                    key = (family, case, draw)
                    recoveries[f"{case}_observed"] += key in draws
                    recoveries[f"{case}_passes"] += draws.get(key) is not None
    complete = len(draws) == len(by_slot)
    diversity = []
    for (family, variant), pair in {
        (family, variant): [draws.get((family, variant, draw)) for draw in range(2)]
        for family in plan["certificates"]
        for variant in VARIANTS
        if all((family, variant, draw) in draws for draw in range(2))
    }.items():
        counts = Counter(str(mode) for mode in pair if mode is not None)
        diversity.append({"family": family, "variant": variant, **mode_metrics(2, counts)})
    return {
        "model": model,
        "planned": len(by_slot),
        "regraded": len(draws),
        "complete": complete,
        "verdicts_by_difficulty": verdicts,
        "verdicts_by_variant": variants,
        "recovery": dict(recoveries),
        "opportunity_families": sorted(opportunity_families),
        "competence_gate": complete
        and all(verdicts[tier]["pass"] >= n for tier, n in gates.items()),
        "recovery_support_gate": complete
        and recoveries["opportunities"] >= 4
        and len(opportunity_families) >= 3,
        "mean_wall_seconds": mean(elapsed) if elapsed else None,
        "median_wall_seconds": median(elapsed) if elapsed else None,
        "mode_metrics_by_complete_task": diversity,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run", "verify", "baseline"))
    parser.add_argument("--model", choices=(*SETTINGS, *T4_MODELS))
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    tasks, plan = build_plan()
    frozen = HERE / "freeze.json"
    if args.action == "freeze":
        write_json(frozen, plan)
        return 0
    if canonical(read_json(frozen)) != canonical(plan):
        raise ValueError("Inputs or code disagree with the frozen plan")
    if args.action == "baseline":
        print(canonical(uniform_baseline(tasks, plan)).decode())
        return 0
    if args.out is None:
        parser.error("--out is required for run and verify")
    if args.action == "verify":
        print(canonical(regrade(tasks, plan, args.out)).decode())
        return 0
    if args.model is None or args.snapshot is None:
        parser.error("run requires --model and --snapshot")
    return execute(tasks, plan, args.model, args.snapshot, args.out)


if __name__ == "__main__":
    raise SystemExit(main())
