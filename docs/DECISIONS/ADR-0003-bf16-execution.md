# ADR-0003 — Use one native-BF16 allocation for the smoke

Accepted 2026-12-08.

The official checkpoint targets BF16 CUDA. The prior Kaggle T4 image proved useful for Qwen and its compute capability fails the native BF16 check. L4 or another supported architecture would preserve the documented precision. An FP16 or quantization fallback would require a different numerical study and a new freeze.

Stage one bounded private smoke for the existing project account. Honor the existing job slot and check the device before dependency setup or weight fetch. The local supervisor returned a blocked receipt and the staged notebook compiled with verified bundled sources. Time, parity and loaded memory await an actual device. Revisit once the pending job is terminal and the account's compatible free accelerator is available. [Smoke status](../EXPERIMENTS/sigma-instruct-smoke-v1/report.md)
