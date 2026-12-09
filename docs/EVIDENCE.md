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

From a repository shell with the package installed, verify the full G2 archive and the G2.5 plan.

```sh
crl verify --archive runs/verifier-rl-sigma-g2-20261209-142559/sigma_smoke.zip
crl verify --archive runs/sigma-g25-frozen-plan.zip
```

Expect 16/16 and 0/64 completed draws, respectively. The archive verifier checks hashes and independently regrades the original response text. Use the [legacy regrade procedure](../legacy/README.md) for the earlier archive. The [input registry](INPUTS.json) records model and legacy provenance.
