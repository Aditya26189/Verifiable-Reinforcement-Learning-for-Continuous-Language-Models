# Verifier-RL evidence

The original project is in the parent directory. [Input inventory](../docs/INPUTS.json) gives SHA-256 fingerprints for the frozen notebook, source oracle, legacy ZIPs and the three exact checkpoint members. The reconstructed SFT, v4_s4 and v4_s5 adapter hashes match the charter. Their original artifacts remain where they were found.

Independent exact regrading recovered **2,400 scheduled responses for 400 tasks and three policies with zero stored-versus-exact verdict mismatches**. In the 80-task Ti-infeasible subgroup, the reconstructed SFT passed 8/160, v4_s4 passed 7/160, and v4_s5 passed 0/160. v4_s5 selected Ti in 156/160 responses. Rebuilding both primary contrasts from exact grades reproduced the estimates and split-stratified 95% percentile intervals to numerical precision. v4_s5 minus reconstructed SFT was −5.000 pp [−8.750, −1.875], and v4_s5 minus v4_s4 was −4.375 pp [−8.125, −1.250]. These comparisons condition on the recorded models and tasks, with no matched historical SFT for v4_s4. [Legacy report](../../verifier_study/RESEARCH_NOTE.md)

Run from the parent directory to reproduce the exact regrade.

```powershell
python -m verifier_study.heldout_sensitivity .kaggle-stage/full-output/verifier_rl_HELDOUT_RESULTS.zip
```

The old confirmation notebook is a separate frozen experiment. The project watcher checks that job and regrades if it completes. There is no need to repeat the 2,400-generation held-out run. Legacy test prompts, completions and checkpoints are excluded from the Sigma task generator.
