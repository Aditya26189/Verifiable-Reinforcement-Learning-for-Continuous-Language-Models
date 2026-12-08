# ADR-0001 — Create a dedicated Sigma repository

Accepted 2026-12-08.

The parent workspace has a working Verifier-RL evaluation pipeline, immutable archives and a Kaggle watcher. Its root has no Git history. A local Git repository in `continuous-rlvr/` scopes exact-path commits to the charter and Sigma work. A root initialization would mix both projects and increase the chance of staging private results.

The companion specifications retain their supplied bytes. The root charter adds one paragraph identifying the companion paths and the parent project. New results and model snapshots live in ignored directories. Initial Git status showed an empty branch. Revisit the layout if the researcher establishes an umbrella repository.
