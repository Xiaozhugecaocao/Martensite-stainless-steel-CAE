# Phase 00 handoff

**Repository preparation · Research planning only**

The next maintainer should begin with the [Research Card](../../research/RESEARCH_CARD.md), [draft contract](../../research/RESEARCH_CONTRACT.md) and [roadmap](../../research/RESEARCH_ROADMAP.md). Review the [proposed task](../../research/TASK_CARDS.md) and [model definition record](../../models/SANITY_MODEL_SPEC.md) before proposing work. The [repository guide](../../README.md) describes the file layout and the [decision log](../../research/DECISION_LOG.md) records the basis for the current scope.

## Phase 00 publication

The maintainer authorised publication of the research drafts and workspace configuration on the existing public `main` branch. Before initialisation, the remote held one commit containing only the README. A mixed reset aligned local `main` with that commit and preserved the working files. Local checksums for the originals matched before and after the reset.

The public workspace contains documentation, configuration and empty directory markers. Partner originals under `Raw/` and solver work under `Runs/` stay local. Check the complete outgoing history and file trees when preparing future publications.

## Research handoff

The original 3D model is historical context. The next scope discussion should settle the macroscopic quantities of interest, reference state, activation checks, fixture equivalence and shareable verification evidence. Model details and acceptance criteria remain for the user to confirm. No new model, scientific run, result or receipt exists for this phase.

Main, CAE, Results and Independent Validation are proposed research roles. Persistent thread bindings and cross-thread delivery were outside this repository phase. No research task was dispatched. The [AbqJobPilot link](../../.abqjobpilot/link.json) is unbound. Execution connectivity and solver readiness were not tested.

After the user selects the next phase, Main can resume from this file and check the card's digests. Future research decisions belong in `docs/research-runs/` as append-only records.
