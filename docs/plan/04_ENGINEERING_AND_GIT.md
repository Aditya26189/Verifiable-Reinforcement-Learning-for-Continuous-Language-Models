# 04 — Production-quality engineering, security and Git discipline

## 1. Engineering standard

Production quality means dependable research software with explicit inputs/outputs, reproducible execution, validated failure paths and maintainable code. It does not mean Kubernetes, microservices, frontend dashboards or unnecessary architectural ceremony. Keep scope narrow. Use small functions, type hints at boundaries, docstrings for scientific semantics, explicit units, no magic constants, actionable exceptions, structured logging, deterministic fixtures, validated config, optional dependencies. Separate pure computation from IO and model adapters. Avoid mutable globals and implicit device/dtype conversions. Do not optimize prematurely; profile the actual bottleneck and prove numerical/behavioral parity before replacing a correct implementation. For significant changes use before/after tests and benchmarks. Remove dead code and unused scaffolding. Clearly label experimental code, stable APIs and unsupported paths. No TODO-as-success; track TODOs as issues/backlog with owners or triggers.

## 2. Testing matrix and CI

Every feature includes tests. CI on clean CPU checkout must run with no network, secrets or GPU model download after dependency setup. Pin tool versions. Use `pytest`, `ruff check`, `ruff format --check`, and type checker for typed core where configured. Default coverage target >=85% of core pure Python logic, not artificial line coverage of optional GPU paths. Never suppress a failing test to reach target. Integration tests may use fixture artifacts and mock backend. Mark actual GPU tests `gpu`, actual network tests `network`, and long experiments `slow`; report skipped counts and reason. No CI claim until observed run or local equivalent, distinguish local vs hosted. Add dependency/license/security scan as appropriate without uploading code to third-party scanners absent authorization.

| Test group | Required cases |
|---|---|
| Oracle/parser | passing fixtures, malformed JSON, duplicate keys, multiple answer blocks, wrong material, nonfinite and fractional dimensions, aspect/slenderness bounds, SI conversion, margin edge, mass/deflection/stress violations, grid solver scalar parity |
| Data/splits | stable IDs/hash, no family or canonical-spec overlap, missing fields, duplicates, generator determinism, reference viability, prompt excludes labels |
| Stats | known pass@k e.g. n=4,c=2,k=2 =>5/6; k=1 =>1/2; invalid k rejected; all pass/fail; conditional modes counts [2,1] =>2/3 finite-sample diversity; c<2 undefined; U for n=4,c=3 counts[2,1] =>1/3; paired bootstrap deterministic and degenerate cases, simulated coverage for simultaneous intervals |
| Scheduling/artifacts | stable keys/seeds, incomplete panel refusal, duplicate and corrupted records rejected, atomic write failure, retry only infra, different model/config hash rejected, archive roundtrip, zip traversal/size limits |
| Backend | request validation, native capability flags, explicit unsupported exception, deterministic mock, context cap, special tokens, no hidden fallback, per-backend settings preserved |
| GPU smoke | official model output, real dtype/device, finite values, cap/EOS, reproducible seed where supported, AR capability, actual memory/time, no-grad vs train gradient path |
| Objective (conditional) | Gaussian density vs torch distribution, degenerate sigma rejection, old=current ratio, correct clipping for negative A, masks, detach, analytic/finite-difference toy gradient, zero group variance, finite loss, actual intended parameter updates, checkpoint/resume |
| CLI/e2e | install, help, dry-run no download/mutation, mock schedule/infer/evaluate/report/export/verify, partial resume, failure exit codes, budget stop, invalid config, real smoke marked only when run |

Test generated code only inside safe sandbox, not main runner. Use fixtures small enough for CPU CI. For reproducibility compare outputs exactly where deterministic; use justified numerical tolerances for GPU; don't claim cross-hardware bit identity. Record expected/actual. Keep test output or hash in experiment docs. CI workflows should trigger on pull request/push, use minimal permissions, no auto-deploy, no expensive GPU on default. Do not store secrets in logs, screenshots, configs, notebook outputs or history.

## 3. Git workflow (mandatory)

Commit every coherent set of changes (source + tests + docs) once verified. Do not wait until end of project. Use a branch such as `research/continuous-rlvr`; if existing user changes, preserve them via separate worktree or exact path staging. Inspect before and after each commit. No blanket `git add -A` in a dirty repo. No destructive commands, rewrites, forced pushes or automatic merges of unrelated user work. Local commit authorized; remote push/publish only if explicitly authorized. Do not change global user identity. Never falsely claim a commit if blocked. If commits unavailable because identity/access missing, leave staged/diff state intact, document exact blocker and prepare command.

Suggested sequence (adapt, don't create meaningless empty commits):

```text
chore(repo): initialize research package and execution charter
docs(research): record upstream capability and competing-work audit
feat(data): recover and validate beam oracle with provenance
feat(eval): implement deterministic schedule and pass-at-k metrics
feat(artifacts): add atomic records and validated resume/export
feat(backends): integrate pinned Sigma native inference adapter
test(gpu): document real smoke results and capability checks
docs(protocol): freeze paired development diagnostic v1
feat(analysis): report correct-mode coverage and paired uncertainty
docs(experiment): archive diagnostic gate decision
feat(training): implement validated toy trajectory objective
fix(...): describe specific regression and associated test
docs(release): publish local reproducibility and handoff notes
```

Before committing:

1. Inspect `git status --short`, `git diff --check`, `git diff`, and `git diff --cached`.
2. Run relevant tests/lint; if feature partially blocked, mark explicitly with stable supported slice and no misleading claim. Do not commit known broken main path without isolated experimental branch and ADR.
3. Update README, status, changelog and relevant ADR/experiment index. Stage only owned explicit paths. Check staged secrets/large files/license concerns.
4. Commit with meaningful subject and body including motivation, testing (actual commands/outcomes), deviations and references to ADR/run IDs when relevant. Use `git rev-parse HEAD` to record real SHA. Avoid impossible self-referential commit hash in committed status: status records last verified code commit or update after commit in a later documentation commit.
5. Confirm status, record remaining user changes untouched. Tag frozen protocol `protocol/<name>-v1` and release only locally if appropriate; tag actual commits, no rewriting tags.

Track large binary data via external artifact manifests (size, hash, storage location, license/access), not Git. `.gitignore` caches, venvs, HF models, raw archives, checkpoints, run outputs, traces, notebook transient output, logs with possible sensitive data, `.env`, secrets, credentials, local paths. Keep compact fixture data and derived anonymized summaries tracked where licensed. No automatic git-lfs uploads. Do not commit third-party code/weights without license review. If accidentally staged secret, unstage and report, do not publish or attempt destructive history cleanup unilaterally.

## 4. Security and reliability

- Treat remote code, uploaded notebooks, ZIPs and generated outputs as untrusted. Read source without executing arbitrary embedded shell commands. Review `trust_remote_code` snapshot, pin revision, hash code, isolate dependencies. Do not fetch from unofficial mirrors just because source unavailable. Use safetensors when possible; pickle only for trusted local checkpoints. Verify all downloaded models/assets against known hashes when available, never alter expected hashes.
- No credentials in source or notebook. Use platform secret store/environment when user has authorized, but never print values. Use minimal permissions. Do not upload private archives to public Hugging Face, GitHub, W&B or cloud logs. Tracking default offline local; explicit opt-in for external services.
- Atomic artifact writes, deterministic key uniqueness, manifest integrity, graceful shutdown and disk quota checks. Budget watchdog, timeouts, memory monitoring, failure classification. Log actual errors (redacted), no silent `except: pass`. Backoff/retry only safe transient failures; bound attempts. No changing verifier or dropping tasks to make results look better.
- Dependency changes are local env only, no system-wide package removal/driver modifications without authorization. Pin and document verified setup; no hardcoded local machine paths. Support relative paths and environment overrides with explicit validation. Document cross-platform constraints (GPU path Linux if upstream requires).

## 5. Reproducibility and release criteria

A release candidate must have clean install instructions, dependency lock, license/third-party notices, exact model IDs/revisions, dataset manifests, protocol hashes, validated result archive, tests with known status, example mock run, real GPU command (if tested), and known limitations. Re-run analysis from exported raw records without model/GPU. If releasing a public artifact later, review raw prompts/completions, licenses, model derivatives, personal data, authorship and approval. Provide reproduction matrix (CPU mock, GPU native inference, optional training) with measured requirements, not unsupported guarantees. Distinguish research code from deployed software; no engineering safety certification. Research report contains method, related work, negative results, uncertainty, compute, deviations, AI assistance. No generated citations or guessed DOI. Human review before submission/publication.
