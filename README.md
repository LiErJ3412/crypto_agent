# CTF Crypto Agent Baseline

This repository is a minimal runnable baseline for a CTF crypto solving agent.
It follows the guidance in `agent.md`:

- start with a tool-augmented baseline, not finetuning
- keep data and logs structured
- make single-challenge execution work before benchmark scale-out

## What is implemented

- challenge and benchmark schemas
- 8 sample crypto challenges
- signal extraction from prompts and attachments
- configurable classifier backend with a rule-based baseline and mock-LLM fallback
- template retriever with per-template scoring and rationale
- planner that turns classifier output into a structured run plan
- template-to-solver generation for supported attack patterns when no checked-in solver exists
- executor that runs each challenge's `solve.py`, captures logs, and extracts a flag
- challenge inspection script for debugging classification and planning
- scripts for single runs, benchmark runs, and summary reports

## Quick Start

```bash
python scripts/inspect_challenge.py --challenge challenges/rsa_common_modulus
python scripts/run_single.py --challenge challenges/rsa_common_modulus
python scripts/run_benchmark.py --benchmark data/benchmark/sample_benchmark.json
python scripts/summarize_results.py
```

Each run writes a structured JSON log into `outputs/runs/`.
Benchmark runs also write a report into `outputs/reports/`.
Generated solver scripts are emitted into `outputs/generated_solvers/`.

`inspect_challenge.py` lets you see the normalized signals, category ranking, retrieved templates, and plan without executing a solver.

## Next Steps

See `TODO.md` for the Phase 2+ roadmap.
