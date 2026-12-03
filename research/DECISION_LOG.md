# Decision Log

| Phase | Basis | Decision | Consequence |
| --- | --- | --- | --- |
| 00 | Repository initialisation instructions | Preserve partner originals locally and pause publication if Raw appears in commit history or if the repository is public. | Main must resolve both publication conditions with the user before pushing. |
| 00 | Repository initialisation instructions | Retain the original 3D model as historical context. Give priority to an independent, physically simplified macroscopic reconstruction. | The candidate model and all scientific acceptance criteria remain open in the draft contract. |
| 00 | VeriCAE Research 0.5.6, Workspace Format v1 | Use the template's lowercase directory names and canonical handoff path. Keep local solver runs in `Runs/` and reviewed narrative records in `docs/research-runs/`. | The project has one location for each type of record. |
| 00 | Maintainer's Phase 00 publication decision | Reset local `main` to the verified remote tip with a mixed reset, retain the working files and publish the reviewed workspace on the existing public `main` by fast-forward. | The publication hold was resolved for the Phase 00 files. Partner originals and solver working files stay local. |
| After 00 | Maintainer's [project instructions](../AGENTS.md) | Keep a numbered VeriCAE log for every independent research objective and publish the reviewed record on the existing public `main` after each run. | Standing push authorisation covers all run outcomes and the associated shareable source, evidence and small results. |
| 01A · [run_002](../docs/research-runs/RUN-002.md) | The maintainer paused the v3 grid and requested a read-only historical source audit. | Audit succeeded. Distinguish Gaussian axis lengths from the displaced lobe switch when discussing activation length. | Preserve run_001 and its local CAE. Decisions on 5 mm and 2.5 mm remain open. |

For each research run, append a row with the Run ID, outcome, decision and a link to its record in `docs/research-runs/`. Also use this table for confirmed changes to scope or repository policy.
