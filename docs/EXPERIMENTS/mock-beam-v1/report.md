# CPU fixture results

Completed 2026-12-08 on Python 3.12.10, Windows. Source commit `fc50c96698a388350c650f9bac8d3df9f096d5d4`, clean at freeze. Protocol SHA-256 `0a9192b6f234645f9a61a08f2c5f9cb4d743739982b9fc4810703e65f84cacc0`. Run digest `b7f631e856711812d7046e4c1be63ed2c69a084f0b2631abc50cdc0a0d52f549`.

The installed CLI wrote two draws and verified their partial archive. Resume added the remaining 62 and the final archive verified and regraded all 64 with zero mismatches. In 32 draws per arm, the balanced fixture passed 21 and the concentrated fixture passed 13. Correct distinct pair probability was 14.58% and 0.00%, respectively. These counts check the synthetic fixture logic.

| Artifact | Value |
| --- | --- |
| Local verified ZIP | `exports/mock-beam-v1.zip` |
| ZIP SHA-256 | `287d915dcd0fff969d5a3d01f4a035b93dc94050e29bf588f12a623b6bf22e1b` |
| Schedule SHA-256 | `be683e5404818ea6818345e916a791eec835dbd4209749af0b80b1b604d6da81` |
| Full analysis | `exports/mock-beam-v1/summary.json` and `report.md` |

The preview audit checked 40 tasks in 20 new families, including 32 development tasks. The fixture and development splits were disjoint and their normalized physical family keys had zero overlap with the 400 legacy held-out tasks. All 12 development switch pairs went from two feasible materials to one. All four sham pairs retained four. The development sample is a preview before G3.

Tests in the clean environment passed 21/21. Statement coverage across the CPU path was 85% with the optional Sigma and GPU/environment provenance modules excluded. The tests cover exact scalar parity, malformed outputs, incomplete-panel refusal, budget stopping, recorded interruption, runtime drift, and invalid ZIPs. [Reproduction commands](../../REPRODUCIBILITY.md)
