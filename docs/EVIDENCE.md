# Evidence inventory

Paths below are relative to the Sigma repository. Raw ZIPs and logs live in the local workspace. A checkout contains the reports and hashes. Use the identified local archives to reproduce verdicts.

| Artifact | Workspace path | SHA-256 |
| --- | --- | --- |
| Legacy held-out archive | `../.kaggle-stage/full-output/verifier_rl_HELDOUT_RESULTS.zip` | `fa6424a895007a12038455020df6f61e244ec1c1d02fb48ed086708876e2b4d1` |
| G2 portable source | `runs/sigma-g2-portable/sigma-g2-frozen-source.zip` | `d063d050897b7556ab9c915000e0783e6154d4bac67136e795edc19fdce33536` |
| G2 full evidence | `runs/verifier-rl-sigma-g2-20261209-142559/sigma_smoke.zip` | `393d1600a71d7a827d534e33371229f6532f3c366c5d433ab2e3ae7c28b3e520` |
| G2 partial evidence | `runs/verifier-rl-sigma-g2-20261209-142559/sigma_smoke_partial.zip` | `eee81e79b076a8651de3d0d7480ed90aa63b0fae61f8e8f85b378b33b7bd9910` |
| G2.5 frozen plan | `runs/sigma-g25-frozen-plan.zip` | `34edc6450e012a7d54ec321c1f02709e429ac16cceaf09ea9bd6a67e364cc2aa` |
| G2.5 portable execution bundle | `runs/sigma-g25-portable.zip` | `1e849c84dbecfa37cc8bee45a6bf084d0e8e2d82916537e47e11aaf800d5d7fe` |
| G2.5 partial evidence, 56/64 draws | `runs/verifier-rl-sigma-g25-20261210-052640/sigma-g25-results.zip` | `ed18a353dfba08485d32aa79be83334372a99086523a1885c6e4519a3de623dd` |
| Coloring calibration freeze | `docs/EXPERIMENTS/sigma-coloring-calibration-v1/freeze.json` | `24134f9c3089d5eb66e629e4ec0a88d222ac9b8ca8fafcf2a1aeefe63444e98c` |
| Committed EOS audit receipt | `runs/sigma-coloring-eos-audit-v1.json` | `33b22391ab7d7bfafc5fe0706df8cdcd99056a3a73c66ede66e8a482de89c65c` |
| Coloring reference partial evidence, 28/36 draws | `runs/coloring-calibration-reference-v1.zip` | `fbb67840f60bba4ec1174e87b297a6d2ba499ec899f637cee2bb764614451840` |
| Coloring T4 FP16 failure receipt, 0/36 draws | `runs/coloring-kaggle-t4-v1-returned/coloring-t4-results.zip` | `68e5e2eee0fa271ababc8bc8da412f418ebbf0453b29260060e389c47ffaf2c9` |
| Coloring T4 FP32 reference, original prompts, 36/36 draws | `runs/coloring-kaggle-t4-fp32-returned/coloring-t4-results.zip` | `b415b5bc705e4618354981042944d601fcb728ab71dbaaa5d2ab74c5d3ed80c3` |
| Coloring T4 FP32 reference, worked example, 36/36 draws | `runs/coloring-kaggle-t4-example-returned/coloring-t4-results.zip` | `a8886ff57a4a84d6cdbb4139f1579bfaa67dc490fe0d3ba8a610f9b20a71545f` |

From a repository shell with the package installed, verify the smoke archive, calibration plan and returned calibration archive.

```sh
crl verify --archive runs/verifier-rl-sigma-g2-20261209-142559/sigma_smoke.zip
crl verify --archive runs/sigma-g25-frozen-plan.zip
crl verify --archive runs/verifier-rl-sigma-g25-20261210-052640/sigma-g25-results.zip
```

Expect 16/16 for the smoke, 0/64 for the frozen plan and 56/64 for the calibration archive. The archive verifier checks hashes and independently regrades the original response text. Use the [legacy regrade procedure](../legacy/README.md) for the earlier archive. The [input registry](INPUTS.json) records model and legacy provenance.

For the coloring reference, the local archive checks verified all 33 manifest entries. A separate pass reproduced each rendered prompt, prompt ID sequence and raw and scored decode with the pinned tokenizer. `calibrate.py verify --out runs/coloring-calibration-reference-v1` independently regrades saved response text and validates the schedule and seeds. [Coloring reproduction guide](REPRODUCIBILITY.md#three-coloring-calibration)

The T4 return archives contain provider receipts, runtime identity, raw generations, and manifest hashes. Local verification checked 3 entries in the aborted FP16 archive and 40 in each FP32 archive. The local `kaggle.log`, `states.jsonl`, and `independent-verification.json` files retain provider status and regrade evidence. A separate pinned-tokenizer replay matched all 72 rendered prompts and decodes from the two completed FP32 runs. [T4 results](EXPERIMENTS/sigma-coloring-calibration-v1/report.md#qwen25-15b-on-t4-original-prompts)
