# 06 — Initial source and artifact register

Prepared 2026-12-08. This is a **starting register, not a comprehensive novelty audit**. Initial verification here was limited to retrieved abstracts and official model cards/collection; the executing agent must inspect full papers, repository code, revisions, license and current follow-ups before treating any method as reproducible or gap as unoccupied. All links are leads or verified source entry points, not proof of claims about every detail. Record date accessed, exact revision, and relevant page/section/code line. Do not confuse report's dates with paper original posting date.

## A. Sources verified at abstract/model-card level in preparation

| Source | Original date / evidence | Why inspect |
|---|---|---|
| [Large Language Continuous Diffusion Models (Sigma)](https://arxiv.org/abs/2610.02665) | 2026-10-02 arXiv abstract | Core architecture, warm start, blockwise likelihood, guidance and pass@k; verify exact native sampling and AR support |
| [Sigma 3B instruct official card](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-3B-instruct) and [repository tree](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-3B-instruct/tree/main) | Card reports 2026-11-12 release | Instruct chat template, 16D continuous embeddings, block sampler, exact model source |
| [Sigma 3B base](https://huggingface.co/nvidia/Nemotron-Labs-Sigma-3B), [collection](https://huggingface.co/collections/nvidia/nemotron-labs-sigma) | Card/collection | Base differs from instruct; variants include few-step and speculative; CUDA BF16, supported hardware, 4096 context per card; pin revision and review NVIDIA Nemotron Open Model License |
| [Reasoning with Continuous Latent Diffusion (CEDR)](https://arxiv.org/abs/2609.35694), [code](https://github.com/chengxiang/CEDR), [weights](https://huggingface.co/xc91/CEDR) | 2026-09-28 initial arXiv date; abstract reports DiffusionNFT RL | Closest continuous reasoning post-training competitor; investigate faithful baseline or smaller fallback |
| [Backpropagating Verifier Rewards Through Continuous Flow Language Models](https://arxiv.org/abs/2610.19080) | 2026-10-13 abstract | Learned critic bridges nondifferentiable decoding; already addresses verifier RL in continuous language models |
| [Flow Matching Reinforcement Learning via SDE Inference](https://arxiv.org/abs/2611.40316) | 2026-11-30 abstract | Stochastic training vs deterministic deployment theory; verify assumptions and transfer scope |
| [Reinforce Adjoint Matching: Scaling RL Post-Training of Diffusion and Flow-Matching Models](https://arxiv.org/abs/2605.10759) | 2026-05-11 abstract | Reward-adjusted regression in image domain; investigate applicable derivation, not assume gains in text |

Model card states CPU inference unsuitable and lists Ampere, Blackwell, Hopper, Lovelace; exact hardware compatibility and precision need real smoke. Model labels (3B etc.) not substitute for measured loaded parameter count. Do not assume every distilled checkpoint shares weights or AR head. The report's claim of first online RL for Sigma is unverified; CEDR and learned critic work invalidate broad first-ever continuous language RL claims.

## B. Additional leads from supplied Frontier AI Research Arbitrage Report and earlier discussion — verify before citing

- Embedded Language Flows (ELF): https://arxiv.org/abs/2605.10938 ; reported code https://github.com/lillian039/ELF . Read actual method and decoding loss. Verify venue separately.
- ModeBench/Re:Max: https://arxiv.org/abs/2610.11064 . Check official benchmark modes, PCMD definition and replay objective.
- MaxRL: https://arxiv.org/abs/2602.02710 ; TailRL: https://arxiv.org/abs/2609.02987 ; reported code https://github.com/Zanette-Labs/TailRL . Check binary vs continuous objectives and exact advantages.
- Maximum Likelihood Replay: https://arxiv.org/abs/2611.33102 . Verify assumptions, what rollouts used, what cross-model results actually demonstrate.
- Pass@k trade-offs/statistical analyses: https://arxiv.org/abs/2610.39295 and https://arxiv.org/abs/2609.22547 . Verify exact estimands and method before reproducing.
- Discrete diffusion trace RL: https://arxiv.org/abs/2607.01170 . Distinguish masked discrete vs Gaussian continuous action space.
- Search earlier DDPO, DPOK, Flow-GRPO, DiffusionNFT, Adjoint Matching, diffusion policy optimization, reward-weighted regression, score-function/pathwise estimation, generative modeling with discrete terminal reward. Verify primary sources and follow-ups; no dates/claims supplied here.
- Backup only: ARLoop https://arxiv.org/abs/2611.05234 ; LoopRes https://arxiv.org/abs/2611.31094 ; ELGO https://arxiv.org/abs/2611.31939 ; RLD https://arxiv.org/abs/2611.37814 ; adaptive depth https://arxiv.org/abs/2607.20519 . Verify official checkpoints, adaptive-halting baselines and iso-FLOP accounting before pivot.
- Optional separate competition only: CLaS SemEval task https://clas-semeval2027.github.io/clas.semeval2027/ ; KAS https://arxiv.org/abs/2610.01062 ; clustered OT steering https://arxiv.org/abs/2610.40055 . Verify rules/deadlines from organizers, not report. No submission without authorization.

## C. User's existing research inputs

Available in this conversation at preparation (agent environment may differ): `eval.ipynb` (12 cells), `verifier_rl_SFT_seed5_EVAL_ONLY_RESULTS (1).zip`, illustrated beginner guide dated 24 November, pasted frontier report. Prior 27 November handoff content was supplied separately and reports legacy facts. The new pasted report filename may overwrite the old pasted handoff path in some environments; distinguish by content and hash. Do not require exact old path to proceed. `eval.ipynb` contains embedded recovery source/data according to previous audit; inspect actual contents safely. ZIP lists adapter, old RL evaluations, SFT evaluations, manifests, family results, summary. Availability of other archives/weights/notebooks not established here. See runbook legacy track for expected hashes and procedure. Do not treat the report as primary research evidence. The instructions deliberately lower its proposed initial 120 GPU-hour pilot to a gated 10 GPU-hour inference-only ceiling; no automatic training spend.

## D. Required search process before intervention

Build a table: candidate research claim, closest primary paper, exact overlap, difference, strength of evidence, missing assumption, strongest baseline, potential falsifier. Search current arXiv/OpenReview/official lab repositories and author pages with combinations of continuous diffusion language models, blockwise latent RL, trajectory policy gradients, verifiable reward, mode diversity, shared AR/diffusion backbone, reward regression, inference cost. Search older work and recent direct follow-ups. Date-stamp search terms and results. Read abstracts first, then full relevant papers and code; flag access failures. Reject broad novelty claims already occupied. Recheck literature before training, publication and any pivot. Do not turn research audit into endless browsing: focus on the 3–5 closest competing methods, archive a concise matrix, continue with diagnostic. A verified result of no meaningful advantage is valuable.
