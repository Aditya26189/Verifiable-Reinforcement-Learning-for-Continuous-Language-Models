# Verifier-RL evidence

The original project is in the parent directory. [Input inventory](../docs/INPUTS.json) gives SHA-256 fingerprints for the frozen notebook, source oracle, legacy ZIPs and the three exact checkpoint members. The reconstructed SFT, v4_s4 and v4_s5 adapter hashes match the charter. Their original artifacts remain where they were found.

Independent exact regrading matched all **2,400 scheduled responses**, all material selections and all strict-pass contrast intervals. The closure report gives pooled and subgroup accuracy, both primary intervals and the limits of the concentration finding. The original research note dated 6 December 2026 is in the parent workspace at `verifier_study/RESEARCH_NOTE.md`. [Closure report](CLOSURE.md)

Run from the parent directory to reproduce the exact regrade.

```powershell
python -m verifier_study.heldout_sensitivity .kaggle-stage/full-output/verifier_rl_HELDOUT_RESULTS.zip
```

The old confirmation notebook was a separate frozen experiment and returned `COMPLETE` before Sigma provisioning. The archived 2,400-generation evaluation is closed. The Sigma task generator uses fresh procedural families. [Earlier deployment record](../docs/EXPERIMENTS/sigma-instruct-smoke-v1/report.md#earlier-kaggle-attempts)
