# 03 — Execution runbook, milestones and resource controls

## 1. Budget and available execution

Initial flagship budget ceiling is **10 cumulative GPU-hours for preflight, smoke and inference-only diagnosis combined**, not a target spend. Money budget defaults to $0 unless the owner already explicitly authorized paid compute. Count GPU-hours across devices (2 GPUs for 1h = 2 GPU-hours); track GPU allocated wall time including failed runs/warmup/download on GPU session, not just successful kernels. Keep legacy and flagship costs separate but within actual overall authorized resources. Never convert the cap into permission to rent paid hardware. All thresholds below are initial decisions, not externally verified guarantees. Report measured throughput before estimating a publication budget. If no supported GPU, execute CPU work and prepare portable GPU handoff. Do not simulate GPU metrics.

Use local GPU if supported; if on Kaggle/Colab, verify quota, hardware, storage and internet access from actual environment. T4 lacks native BF16; don't assume previous workflow applies. Prefer authorized Ampere+ (e.g. A100/L4/RTX 30/40 series) with sufficient memory after measured smoke. Nominal 3B BF16 weights ~6 GB before extras; actual parameter count, caches, activation/optimizer memory and peak allocated/reserved measured, no promise that 16/24 GB suffices. Avoid 8B and multi-GPU initially. No unattended jobs or external paid actions without scope. Stop before session expiry; checkpoint export and resume verify. GPU budget enforced in runner, not merely docs. Estimate future cost as observed seconds/group × planned groups × seeds + eval/checkpoint margin, with range; separately disclose billed rate if known, no fabricated pricing.

## 2. Work order and deliverables

| Phase | Actions | Exit evidence | Budget rule |
|---|---|---|---|
| P0 | Inventory, branch, docs, source audit, dependency resolution, legacy triage | G0, ADR, source register, input hashes | CPU, free network only |
| P1 | Build strict data/verifiers, metrics, schedule, fake backend, CI and artifact export | G1, known-answer tests, mock end-to-end | CPU |
| P2 | Official model smoke, AR capability check, context/seed/timing/VRAM | G2, real raw outputs or blocker | target <=1 GPU-hour; part of 10 |
| P3 | Freeze paired dev schedule, bounded native diagnostic, analyze | G3 report, all settings, failure categories | remaining of 10; reserve export time |
| P4 | Derive one candidate objective, toy tests, budget projection, tiny real update if authorized | G4 evidence and frozen pilot | CPU first; actual training beyond initial budget requires prior authorization |
| P5 | Matched pilot, no-update control, independent evaluation | G5 report, stop/proceed decision | separate authorized training budget |
| P6 | Replicate, generalize, ablate, fresh literature, mentor review, manuscript/artifact | G6, human-verifiable evidence | explicit campaign budget, never assumed |

No phase deadlines are promises. Aim to complete P0/P1 in first sessions, P2/P3 as resources permit, not an arbitrary 14-day forced success. Read source and test in parallel only if it doesn't risk uncontrolled repo edits or overspend. Stop at a gate even if report's original six-month roadmap advocated bigger experiments. Document any autonomous adjustment.

### P0 detailed checklist

- `git status --short`, `git branch --show-current`, `git log -5 --oneline`, inspect instructions, untracked files, ignore rules; identify owner changes. No auto-stash/pop without need, no reset. If working tree dirty, choose separate worktree/branch or stage exact owned paths. Never stage unknown files. If repo identity missing for commits, use permitted existing identity; don't impersonate owner, record explicit commit blocker rather than changing global identity. Local repo-specific configuration only when appropriate and documented.
- Inventory actual available inputs by name, size/hash, content type, archive entries. Legacy files visible in handoff may not exist in current agent runtime. `eval.ipynb` and SFT eval ZIP historically supplied, not guaranteed available here. Inspect notebooks as untrusted source, extract embedded blobs by parsing/literal-safe data not executing arbitrary cells. Preserve raw inputs read-only. Record missing v2 held-out notebook and v4_s4/s5 adapters if absent. Do not make up missing files.
- Resolve official HF model revision and download only required files to cache with sufficient space. Inspect source first. Save `docs/LITERATURE/sigma-capabilities.md` with source file/function/line references, license, actual repo ID, revision, sampler APIs, AR status and open questions. Check upstream changes before each later experiment; pin old run regardless of newer model. Read current papers and official repositories from source register; if network blocked mark unverified. Search direct competitors and follow-ups dated since report, including older diffusion RL foundations. Create novelty matrix of hypotheses vs closest prior claims, what remains uncertain.
- Write environment lock, installation docs; CPU tests without GPU. Initial commit after scaffolding, then separate meaningful feature commits.

### P1 detailed checklist

- Build toy fixtures first: passing beam and deflection-failing design; strict parser failures, impossible Ti case, multi-feasible cases. Independent numerical validation and split audit. Reuse legacy data only with provenance. Build second domain if cheap; if too broad, finish one family and record limitation.
- Implement schedules, schema, verifier interface, mock, metric tests and manifest roundtrip; mock smoke includes one known pass and one known fail, repeatability and invalid record rejection. Run tests, lint, type checks where practical. No network needed for CI.
- `crl ...` commands in README work on a clean checkout with tiny fixture data. Test partial export, interrupt, resume and final report. Attach actual command output or summarized log hash to experiment record.

### P2 detailed checklist

- Resolve hardware, precision and package compatibility. Pin source snapshot. Confirm no hidden secret in environment logs. Load official model, run official prompt then two task fixtures with seeds. Log output exactly, compare actual tokens and format; even invalid task answer is a real result. Determine batch size from memory, NFE and forward calls; warmup, sync, measure multiple samples. If supported AR-only path, perform smoke from same checkpoint and inspect native logits; if not, record. Distill variant separate if cheap and useful. Don't evaluate hundreds before memory/time known.
- Use smoke throughput to select complete diagnostic panel within cap (see protocol). Estimate upper bound from slow samples, leave overhead reserve. Write schedule and freeze commit; no outcome-based changes after this. If real smoke failure, isolate model/runtime vs task prompt, keep original errors, safe retry at most two evidence-based fixes; switch compatible authorized runtime or mark blocked. No downgrade to random quantized model as if equivalent.

### P3 detailed checklist

- Evaluate dev calibration separately; select defaults under documented rule. Complete fixed diagnostic panel for all arms, record failures and exact config. Check progress and budget at every batch, export every 25–50 records or configurable interval. Preserve outputs in persistent allowed path, not only volatile GPU disk. Regrade final results. Analyze by task, feasible mode and domain. Create tables/figures with denominators, CIs and actual compute. Review parser, geometry, truncation and unsupported-mode caveats. Summarize most informative anomaly, alternative explanations and falsification options; decision record `ADR-...-gate-g3.md`.
- If no useful signal or no budget, do not start a new training matrix. Stop, propose narrower toy mechanistic test, or pivot after documented review. If compelling but uncertain, plan more paired dev draws under remaining authorized budget only. No arbitrary pass@1 threshold from external report as substitute for uncertainty.

### P4/P5 detailed checklist (conditional)

- Select one hypothesis and one technical intervention; derivation and tests before actual training. Prefer efficient validated regression/critic if SDE replay too expensive or mathematically incompatible. Write one-page experimental design specifying baseline, matched starting checkpoint, seeds, objective, data, max budget, stop conditions, eval split. Record exact prior art. At most tiny pilot first (e.g. one-update and 5–20 steps for sanity, then predeclared 50–100-step ceiling only if authorized and supported by measured throughput); these are not scientific confirmation. Tune on development only. Track reward and strict correctness separately. Before actual run, budget gate must pass; code guard prevents unauthorized run. Compare frozen policy/no-update and simple baseline under matched budgets; independent tasks, not disjoint training windows. Analyze per seed and uncertainty. No expansion automatically after positive result.

### P6 planned rather than promised

- Research-grade campaign needs independent matched training seeds (start planning 3–5 or power-informed count, not automatic), second task family, fair compute matched baseline, one-factor ablations, untouched held-out results, primary endpoint predeclared, robust artifact and independent mentor critique. Literature refresh monthly or at each major gate by actual search; do not claim background monitoring. Plan publication based on actual venue deadlines checked from official sources, no guaranteed conference/PhD outcome. Document limitations and all unsuccessful arms.

## 3. Legacy track (parallel only when affordable)

Read 27 November handoff as last known state, not proof of current files or execution. Original archived 8 raw runs/64k completions, Stage A exploratory; strict v4 full acceptance matches oracle in verified logs, partial credit. Seed-5 fixed validation 400/policy: SFT replica 42 correct, v0_s5 55, v4_s5 60; both RL policies 394/400 Ti choices; selected Ti-infeasible subset 5/44 SFT vs 0/44 both RL. Not causal, not independent tasks. Verify against actual raw artifacts before citing as independently audited. Historical Stage B frozen panel: SFT_RECONSTRUCTED_SEED5, v4_s4, v4_s5 on 200 ID+200 OOD tasks, two draws each =2400 total, Ti-infeasible 80 tasks. Latest handoff blocker missing v4_s4; checkpoint ZIP reportedly supplied but actual availability check. Expected weights hashes below; also verify config and source hashes from v2 notebook, never modify them to load wrong model.

```
SFT_RECONSTRUCTED_SEED5 39f57c9be7a370843c2d057bb6a9e5ef4cf538f4aa396a9f49e62b07cb22b633
v4_s4 91c9b4894a0ae503fbf907843b2e937ece6fb7fa2321c4233c155c5981e42514
v4_s5 1776552a035188dee43bd2f63b719c436c7df374fff66749df20468343713e62
```

Expected names: `verifier_rl_HELDOUT_ID_OOD_Kaggle_v2.ipynb`, `v4_s4_checkpoint_only.zip`, `run rest.zip`, `sft_recovery_submission.zip`, `verifier_rl_SFT_seed5_EVAL_ONLY_RESULTS.zip` (may have suffix). `eval.ipynb` is SFT evaluation not held-out. Locate by content/hash not filename. If final held-out ZIP exists, verify protocol/2400 unique slots, regrade raw outputs and reproduce task-paired intervals; no new inference if complete. If not, use original v2 notebook intact and correct adapters, one-generation smoke `MAX_NEW_RECORDS=1`, then `0` or positive chunks and exact resume ZIP; no mix v1/v2. Only if owner-authorized compute and assets. If unavailable, close legacy as incomplete diagnostic with exact missing dependencies, not a fake completed result. Do not run Stage C legacy GRPO by default. Keep legacy test panels out of new method selection and any replay. If write technical note, say prior results reported vs currently verified, no fabricated novelty.

## 4. Portable execution and handoff

Provide thin notebook or script for GPU environment: mount/locate assets, install pinned dependencies, preflight, smoke, resume, export. Notebook calls package CLI; it does not duplicate verifier or trainer. No hidden environment magic, no automatic paid provisioning. Include exact upload/attach list, hardware check and output paths. Generate a `NEXT_ACTION.md` or update status with copyable commands and expected success markers. When platform unavailable, mark `NOT_RUN` for real tests and show CPU-tested pieces. No promise to run later in background. At every session end commit code/docs and list `git status`, commit IDs, actual tests, known blockers, decisions and next executable command.
