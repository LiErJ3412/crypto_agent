# TODO

## Phase 2

- add more challenge categories and benchmark cases
- expand classifier signals and confidence calibration further with failure-driven tuning
- expand template-to-script generation beyond the current supported baseline templates
- replace the mock backend with a real LLM-assisted classification and planning interface
- normalize the top domestic corpus candidates into benchmark-ready challenge folders
- mine the domestic solver-reference queue into reusable attack templates

## Phase 3

- add a repair loop that patches failing scripts within a bounded retry budget
- add timeout and resource isolation policies per challenge
- support Sage execution when a template requires lattice tooling

## Phase 4

- track first-pass vs retry-pass solve rates
- classify failure causes automatically
- generate per-category benchmark reports
