# Martensitic stainless steel in wire arc additive manufacturing

This project investigates how successive deposits in wire arc additive manufacturing (WAAM) heat, cool and mechanically constrain a martensitic stainless steel build. The proposed work connects the thermal and mechanical history of deposition to solid-state phase transformation and, eventually, to deformation at the grain scale.

## Research status and objectives

Phase 00 establishes the research workspace. The contract and roadmap are drafts awaiting user confirmation. The existing three-dimensional model serves as a historical reference. The proposed development baseline is an independently reconstructed, simplified macroscopic model. No new model, solver run or verification result has been produced in this phase.

1. Reconstruct and verify a simplified macroscopic WAAM finite element model. First examine deposited material, element activation, temperature histories and the stress-free reference state. Represent the fixture through the physical effects relevant to the selected observations.
2. Investigate how deposition and solid-state phase transformation affect the macroscopic response.
3. Develop a temperature- and phase-transformation-dependent crystal plasticity finite element model (CPFEM).
4. Distinguish transformation-induced plasticity from transformation dilatation and examine their contributions.
5. Assess whether transferring macroscopic histories to the grain-scale model would answer a defined research question.

## Repository structure

The workspace uses VeriCAE Research 0.5.6 and Workspace Format v1. VeriCAE organises the research card, proposed tasks, model specifications, evidence references and handoff. Start with the [Research Card](research/RESEARCH_CARD.md), [draft contract](research/RESEARCH_CONTRACT.md) and [roadmap](research/RESEARCH_ROADMAP.md).

| Path | Purpose |
| --- | --- |
| `research/` | Research Card, draft contract, roadmap, task cards and decision log |
| `models/` | Planning specification and future `sanity/`, `macro/`, `micro/` and `multiscale/` work |
| `experiments/` | Numerical experiment plans and comparison designs |
| `scripts/`, `subroutines/` | Independently developed automation and Fortran sources |
| `verification/`, `results/` | Benchmark methods, verification evidence and selected small results after review |
| `literature/` | Bibliographic references, DOI records and reading notes |
| `reports/` | Phase reports |
| `docs/initiation/`, `docs/research-runs/` | Phase handoff and future append-only research decision records |
| `.abqjobpilot/link.json` | Workspace binding record, initially unbound |
| `Raw/`, `Runs/` | Local-only partner originals and solver working files |

## Reproducibility and verification

For each future comparison, record the model revision, assumptions, unit system, material sources, boundary conditions and activation sequence. Specify where and when each quantity is sampled, its reference state, the comparison method and the agreed acceptance criterion. Keep relevant solver and subroutine versions with the evidence. The Research Card records SHA-256 digests for its referenced documents.

Each independent scientific objective has one VeriCAE log in `docs/research-runs/`. Its project ID and filename share a sequential number, for example `run_001` and `RUN-001.md`. The log records the hypothesis, model and changes, steps actually taken, results, verification evidence, reasons for failure or termination, decision and next step. Successful, failed, rejected and aborted attempts remain part of the record. Corrections go in a new numbered entry that links to the original.

At the end of every run, Main updates the Research Card, Decision Log and evidence references, then commits and pushes the reviewed log, model source, verification evidence and small results to the public `main` branch. Small Abaqus `.sta`, `.msg`, `.dat` and `.log` files or excerpts can be published directly in `verification/abaqus-evidence/` after review. Partner originals in `Raw/`, solver working files in `Runs/`, large databases, credentials and unauthorised sensitive material stay local. The [project instructions](AGENTS.md) give the recording and publication procedure. The [Phase 00 handoff](docs/initiation/HANDOFF.md) records the initial repository scope.
