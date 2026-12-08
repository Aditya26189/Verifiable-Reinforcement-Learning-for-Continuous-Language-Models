# 02 — Implementation specification

## 1. Repository design

Use an installable Python package, typed public interfaces, explicit configs, pure CPU-testable core, narrow backend boundaries. Prefer a single process and one GPU initially. Do not build a web application, distributed platform or unnecessary abstraction layer. Adapt this tree to an existing repository via an ADR:

```text
AGENTS.md
README.md
CHANGELOG.md
LICENSE                         # preserve existing; do not license third-party assets as ours
CITATION.cff                    # verified metadata only; provisional until human authorship approved
pyproject.toml
uv.lock or resolved requirements lock
.gitignore
.github/workflows/ci.yml        # if GitHub; equivalent CI if another host
configs/{smoke,diagnostic,training,legacy}/
src/continuous_rlvr/
  cli.py
  config.py
  provenance.py
  artifacts.py
  schedule.py
  backends/{base,mock,sigma,ar}.py
  data/{schemas,split,beam,countdown}.py
  verifiers/{base,beam,countdown}.py
  metrics/{accuracy,modes,bootstrap,compute}.py
  sampling/{native,transitions,replay}.py
  training/{objectives,pilot,checkpoint}.py
  analysis/{evaluate,report}.py
scripts/{preflight,fetch_models,export_run}.py
notebooks/                      # thin execution wrappers, no duplicate scientific source
legacy/README.md                # immutable source provenance, not a dumping ground
 tests/{unit,integration,gpu}/  # no leading space in actual path
 docs/{plan,DECISIONS,EXPERIMENTS,LITERATURE}/
 runs/                          # gitignored heavy data; manifests and compact summaries in docs
 inputs/                        # gitignored raw archive staging
```

Do not create empty modules just to satisfy a tree. Deliver working vertical slices. Use Python 3.11 or an upstream-compatible version after testing, PyTorch/transformers with exact resolved versions (do not assume latest works), dataclasses or Pydantic for schemas, NumPy for statistics, safetensors for adapters, pytest, Ruff, a lightweight CLI (argparse or Typer). Dependency extras: CPU/test, GPU, optional benchmarks; CPU install must not pull large CUDA wheels unnecessarily. No undocumented environment variable switches; expose config. Avoid installation-time GPU probing. No giant dependencies for simple metrics. If already using Poetry/uv/pip-tools, keep it unless a documented reason to change.

## 2. Minimal CLI contract

Implement executable equivalent commands; exact syntax may change only if README and tests reflect actual CLI. `crl` is the proposed entry point. Every mutating command gets `--run-dir` or explicit output path; default no overwrite. Every run supports `--dry-run` for planning, and explicit `--resume` with validation. GPU options must not silently run on CPU.

```bash
crl doctor --config configs/smoke/sigma.yaml --out docs/runtime_preflight.json
crl inventory --inputs inputs --out docs/INPUTS.json
crl data prepare --config configs/diagnostic/beam.yaml --out data/derived/beam-v1
crl schedule --config configs/diagnostic/sigma.yaml --out runs/diag-001
crl infer --run-dir runs/diag-001 --max-new-records 2
crl infer --run-dir runs/diag-001 --resume --max-new-records 0
crl evaluate --run-dir runs/diag-001
crl report --run-dir runs/diag-001 --out docs/EXPERIMENTS/diag-001
crl train --config configs/training/pilot.yaml --run-dir runs/pilot-001 --dry-run
crl export --run-dir runs/diag-001 --out exports/diag-001.zip
crl verify --archive exports/diag-001.zip
```

`--max-new-records 0` means no record limit, *not* unlimited compute; budget/time caps still apply. Implement dry-run to print resolved config, task/sample counts, expected context, required files, estimated memory/time if measured, and budget. No network/download on dry-run. Exit codes stable (0 success, nonzero for invalid/incomplete/blocked, documented), status JSON useful for automation. `doctor` tests GPU support, package versions, available disk, BF16 support, expected model source revision/local files, known task dependencies. It does not report GPU inference pass merely because CUDA is present. Provide `make` or `just` shortcuts only after CLI works. Every example command in docs must be smoke-tested or explicitly marked template.

## 3. Data contracts and provenance

### Task schema (versioned JSONL)

```json
{"schema_version":"1.0","task_id":"beam-v1:dev:0001","family_id":"beam-v1:f0001","domain":"beam","split":"dev","spec":{},"messages":[{"role":"user","content":"example fixture"}],"prompt_sha256":"<sha256>","spec_sha256":"<sha256>","feasible_modes":["Al6061-T6"],"generator":{"version":"<commit>","seed":123},"source":{"id":"beam-v1","revision":"<hash>"}}
```

`spec` and hashes computed from validated full task. Keep reference solutions/feasibility labels separate from prompt payload. Never render answer keys to policy inadvertently. Canonical JSON UTF-8, sorted keys, separators, no NaN, documented float/units normalization; version serialization. Stable IDs unique, split/family/spec hash disjoint checks. Validate every task before scheduling. Fixture sample above is illustrative, not real data.

### Config (YAML/JSON, validate strictly; reject unknown keys)

```yaml
schema_version: '1.0'
experiment_id: sigma-dev-v1
purpose: diagnostic
seed: 20261208
model:
  repo_id: nvidia/Nemotron-Labs-Sigma-3B-instruct
  revision: null # unresolved: must become immutable commit before real run
  backend: sigma_native
  dtype: bfloat16
  device: cuda:0
sampling:
  method: native_default
  max_new_tokens: 256
  max_context_tokens: 4096
  batch_size: 1
  samples_per_task: 8
  settings: {} # populate ONLY verified upstream argument names
budget:
  gpu_hours_cap: 10.0
  max_cost_usd: 0.0
  max_disk_gb: null # resolve from available storage and policy
  checkpoint_every_records: 25
  stop_before_session_end_seconds: 600
analysis:
  ks: [1, 2, 4, 8]
  bootstrap_seed: 20261208
  bootstrap_replicates: 10000
```

These are proposed defaults, not a runnable config until revision, native settings, task path, resource limits and IDs are resolved. Use native default sampling initially; no guess of score_temp, CFG, sampler eta, steps or block_length API. Config validates context cap, allowed k, matching backend, positive sample counts, budget and precision support. Freeze config and its canonical hash, schedule and protocol before outputs. All overrides logged and produce a new config hash and run directory unless permitted operational budget/resume fields are explicitly excluded from scientific hash and tracked in event log. Never resume a mixed scientific config.

### Schedule and record schema

Precompute immutable ordered `(arm_id, task_id, sample_index)` keys; seeds via stable SHA-256 of master seed + canonical key modulo supported RNG range. Never use Python hash() or global unseeded RNG. Each record includes:

- `schema_version`, run/experiment/arm ID, task/family/split/domain, sample index, seed, protocol/config/schedule hashes, code commit, source/verifier/model/tokenizer revisions, prompt ID/hash (rendered text or token IDs hash and complete prompt stored privately), runtime/generation fingerprints.
- `status` enum `complete`, `infra_error`, `interrupted` (model-invalid output remains complete); attempt metadata, UTC start/finish; full decoded response and token IDs where appropriate; EOS/truncation/padding/lengths; sampling parameters and optional trace reference.
- Strict verifier bool, parse result, canonical design/mode or null, feasible-mode selection bool or null, component margins and violation tags, verifier time; reward components separately named. Validate no nonfinite values in JSON; represent unavailable as null with reason.
- Per-sample/batch timing, batch ID/size, GPU allocated/reserved peaks, NFE, actual forward count where measured, generated token count; distinguish measured, derived and unavailable. Save raw response intact, not a 700-character clip.

Use atomic record writes (`tempfile` in same dir, fsync where appropriate, os.replace), unique keys, file hashes, append-only error/event logs, safe path handling. No partial overwrite of success. Resume preflight checks immutable schedule, all fingerprints and per-record schema/regrading; refuse conflicting records, duplicate keys, missing trace file or hash mismatch. Interrupted infra slots may be retried with identical key and seed; preserve failure attempt history. Never retry a finished model failure. On hardware/runtime change, create new experiment arm/version or explicitly allowed validated resume policy; do not silently pool timings. Logs capture exceptions and full traceback without secrets.

### Artifact layout

```text
runs/<run_id>/
  protocol.json config.resolved.json schedule.json tasks.jsonl
  runtime.json generation.json provenance.json budget.json events.jsonl
  records/<safe_key>.json
  traces/<safe_key>.safetensors   # optional, size capped
  checkpoints/<step>/           # training only
  analysis/{summary.csv,contrasts.csv,task_metrics.csv,mode_counts.csv,report.md,figures/}
  MANIFEST.sha256
```

Checkpoint and partial ZIP at bounded interval and on graceful exit/exception; archive manifest includes file sizes/hash and schema. Exclude credentials, caches, upstream weights and licensed data unless redistribution permitted. Validate paths against zip traversal/symlinks, decompression limits. Test archive roundtrip and interrupted resume. Preserve old output, no rewriting records when analyses change; store versioned derived reports. Independently regrade outputs on evaluation and compare stored verdict; mismatch blocks claimed final evaluation.

## 4. Backend contracts

Define narrow protocol with `capabilities()`, `load(resolved_config)`, `render(messages)`, `generate(requests)`, `close()`; capability flags for native continuous sampling, AR-only, stochastic transitions, trace replay, differentiable forward, supported dtype/device/contexts. Use explicit `UnsupportedCapabilityError`. `GenerationRequest` carries task/sample/seed, prompt, max output, sampling settings; `GenerationResult` full response, IDs, status, timing, traces. Pure mock deterministic by seed; never available via accidental fallback. Keep model-specific private API in backend module; no trainer directly imports remote modeling internals elsewhere.

For Sigma:
- Fetch exact revision snapshot, inspect every remote Python file before `trust_remote_code=True`. Record code hashes/license and dependencies. No unreviewed remote install scripts. Use local snapshot and offline mode after fetch where practical. Confirm native `generate` vs custom `diffusion_generate` entry point, return semantics, tokenizer chat template, EOS and special tokens from actual code. Wrap faithfully; first reproduce official example. For AR inspect actual forward head, logits and causal semantics; self-speculative verification is not proof of usable standalone AR. Compare a short hand-checked sequence with expected logit shapes and one-step decode. If unsupported, label unavailable. Do not use alternate checkpoints as same weights.
- Model cards describe BF16 CUDA on Ampere/Hopper/Lovelace/Blackwell, 4096 total context and continuous 16D token embeddings, PyTorch >=2.4 and transformers >=4.55. Recheck pinned revision. A T4 is Turing, not native BF16 or listed supported hardware; do not assume FP16 works. Explicit compatibility test/ADR required for any alternative precision; no claimed supported run without real output. CPU runs only fixtures and source inspection; Sigma CPU inference not supported by model card.
- Check true parameter count from loaded model, actual memory footprint, dtype of embeddings, attention masks, block padding, cache lifetime. For trace training preserve self-conditioning, prefix and conditional/unconditional branch information; test reconstructed step mean matches behavior. Never silently truncate prompt; reserve total cap for prompt+block generation, log unavoidable overshoot; if upstream cannot enforce context reliably, block arm or adjust frozen config before run.
- Inference: model.eval(), inference_mode, synchronized timing, controlled RNG and independent draws. Batch only when seeds and results remain valid; test equivalence of batching where expected. Warmup separate. Actual training: model.train() where appropriate, dropout behavior documented, do not replay with mismatched stochastic layers or no-grad path. Avoid monkeypatching upstream globally; pin and wrap/fork with diff and license.

## 5. Verifiers and dataset adapter

Verifier pure function `verify(task, completion) -> Verdict`, no network or model dependency, deterministic. Parse strict JSON with duplicate-key rejection, finite int dimensions, recognized material and exactly required keys per legacy oracle; match original behavior including whitespace and formatting quirks when doing historical regrade; separate corrected v2 verifier if bug found. SI unit tests manually derived, near-boundary tolerance tests, property tests vs independent scalar/grid solver. Freeze tolerance and semantic version. Verify task labels via complete enumeration; optimized vectorization compared to scalar fixtures. For combinatorial tasks, canonical mode only after verified valid answer; distinguish extractable selected mode before validity for necessary-mode analysis. Code generation tests execute in isolated network-disabled sandbox with timeout/resource limits, no shell access or host secrets; if no safe sandbox, do not run generated code. Strictly no Python `eval` of generated expressions. Store source/license of any external benchmark, no copyrighted content in public repo without permission.

## 6. Conditional algorithm engineering (after G3)

Do not implement a full suite on speculation. Read actual equations, reproduce toy behavior and choose smallest approach based on measured failure mode, existing work and cost. Keep baseline implementation separate from extension. A paper-inspired adaptation is not an exact reproduction unless matched.

### A. Stochastic trajectory score-function RL

For a verified sampler transition with fixed nonzero standard deviation sigma_k and mean mu_theta(s_k), conditional on complete state (prefix, self-conditioning, timestep, CFG, schedule etc.),

```
log p_theta(z_next | s_k) = -0.5 * sum_j [((z_next_j - mu_theta_j)/sigma_k)^2 + 2 log(sigma_k) + log(2*pi)]
```

Sum over all active latent coordinates (not mean if claiming density). Store behavior state/action detached, old log density and exact behavior config, replay same action under current policy. Use float32 or float64 accumulation, stable log-ratios. Validate scalar/vector Gaussian reference (torch.distributions), finite differences in float64, Monte Carlo score-function gradient vs analytic toy reward, old=current ratio exactly ~1 within tolerance, frozen reference unchanged, gradients finite. Never add artificial noise to deterministic sampler and call density native; any changed kernel is a new explicitly validated policy. If variance depends on theta, include it; if covariance or constraints differ, derive actual density. Deterministic last step or decoder may be parameter-dependent; a score-function estimate over stochastic steps alone need not include all derivative terms. Freeze parameter-dependent deterministic readout when required or state precisely what surrogate optimizes and what it omits. Decoder stochastic terms, stop policy and initial noise included if parameter-dependent. Detach sampled actions for score gradient; don't accidentally cancel via reparameterization. State replay can be invalid if policy-dependent self-conditioning or prefix cached states are reconstructed inconsistently; document conditional policy and stored data.

A trajectory score term uses sum of log probabilities; trajectory ratio product is numerically risky. Per-step clipped PPO uses `min(r*A, clip(r)*A)` with correct sign, masks, weighting and normalization; this is a surrogate, not exact trajectory importance sampling. Implement vanilla reward/advantage first; test all-zero/constant groups, one valid sample, negative advantages, clipping branches and NaN. No training through `argmax` or verifier. No unsupported `generate()` gradients. Verify with toy 2D Gaussian bandit and discrete readout, compare exact gradient if possible; check single real LoRA update changes intended tensors only and native outputs remain valid. Compare ODE deployment to SDE train separately, not assumed transferable. If native stochastic policy unsupported, do not force it.

### B. Reward-corrected regression / RAM / learned critic

RAM (2026) uses reward-adjusted regression on re-noised current endpoints in its stated KL-regularized generative framework. Read full derivation and map Sigma's actual prediction type, forward noising law, timestep weighting, clean endpoints, reference distribution and block conditioning. Do not blindly reuse image formulas or standard MSE and label RAM. Decoded text reward can be nondifferentiable; define endpoint target and how reward is attributed across blocks. Distinguish actual clean embeddings from final noisy latent and re-encoded tokens. Establish toy known-target test, no-update baseline, reward scale and reference stability. For learned critic approach, separate actor/critic splits, held-out value calibration and drift; ensure no test labels or oracle gradient through hard decoding. CEDR uses its own architecture and DiffusionNFT adaptation; compare faithful method or explicitly approximate baseline. Document missing assumptions and select alternative if incompatible. Record why method A or B was selected; no simultaneous new objective, anchor and replay confound.

### C. Optional additions only after pilot

AR anchor: define actual frozen reference distribution, context, KL direction and reduction across token positions. KL is between distributions, not between two scalars representing sequence log-likelihoods. If only sampled-token approximation available label it, test it. Shared mutable AR head is not a fixed reference; compute and memory cost measured. Freeze embeddings/decoder only after checking trainable parameter mapping, assert gradient/weight hashes; quantify drift in *unfrozen* controls, not frozen weights. MaxRL/TailRL/Re:Max: verify exact paper objective/implementation, compare with conventional binary reward and isolate one factor. Replay: historical 64k records are not all available or verified correct, not all successful; regrade, deduplicate, balance as justified, never use final panels, log raw vs filtered and retain reward info. Cross-architecture replay is ordinary transfer unless specific method conditions established. Avoid training on faulty confident explanations; use verified targets. No claim replay reproduces old RL endpoint on new architecture without evidence.

## 7. Training state and safety checks

Save initial adapter, model base revision, trainable parameter list, optimizer/scheduler state, global step, RNG states (Python/NumPy/Torch CPU/CUDA), sampler progress, dataset order, config, metrics, code hash, precision and checkpoint manifest. Use safe tensor serialization where feasible; only load trusted local optimizer state (pickle risk). Atomic step checkpoint, retain latest and best by *development* predefined metric, never test selection. Test resume equivalence on CPU toy and GPU small run within tolerance. Implement resource watchdog at loop boundaries, catch OOM with diagnostics (do not drop hard samples; change batch size only in new config or documented non-semantic batching setting after parity check). Abort on NaN, unexpected trainable weights, mismatch or budget. No hidden fallbacks, automatic hyperparameter search or distributed training. Make training script refuse without G3/G4 evidence and frozen config; use explicit `--execute` or equivalent guard for actual training.
