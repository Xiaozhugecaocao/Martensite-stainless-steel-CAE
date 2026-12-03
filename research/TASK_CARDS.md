# Task Cards

**Model preparation · v4 design handoff ready; local CAE rebuild pending**

| Proposed task | Inputs | Expected outcome and acceptance | Permitted changes and status |
| --- | --- | --- | --- |
| P01 · Review the macroscopic reconstruction scope | [Draft contract](RESEARCH_CONTRACT.md), [roadmap](RESEARCH_ROADMAP.md), [specification](../models/SANITY_MODEL_SPEC.md) | A user decision on the representative case, observables, fixture assumptions, comparison evidence and acceptance criteria. Record remaining unknowns. | Discussion only until the user authorises the next phase. Proposed, unassigned. |

Main maintains the [Research Card](RESEARCH_CARD.md) and records actual assignments, allowed artifact paths and acceptance criteria before dispatch. The proposed task has no dispatch, reply, solver run or receipt. Persistent research-role thread bindings have not been verified in this phase.

## T002 · Inspect the historical moving heat source

Main performed the maintainer's read-only source audit. Inspect dimensions, exponent denominators, layer and direction branches, centre trajectory and switching plane. Cross-check the step periods and evaluate both travel directions. Deliver the detailed table locally and a reviewed run record. The scope excludes model edits and solver activity. Completed with the offset and evidence limitations documented in [run_002](../docs/research-runs/RUN-002.md).

## T003 · Select the revised activation grid and prepare the build handoff

Main selected 2.5 by 2.4 mm activation blocks after the maintainer's instruction to proceed. Prepare [Handoff v4](../models/sanity/pre_dtpi/HANDOFF_V4.md), an independent topology check and a labelled design preview. Preserve the distinction between design checks and actual CAE evidence. The completed preparation is recorded in [run_003](../docs/research-runs/RUN-003.md). No solver or local CAE execution occurred in this preparation session.

## T004 · Rebuild and inspect the actual local v4 CAE

**Prepared for local Codex; execution and direct dispatch not verified.** Continue existing local source rather than overwrite uncommitted work. Check remote and local logs before assigning the next Run ID. Build the three model variants with 1,984 elements and 2,095 nodes each, reopen the CAE, verify geometry/connectivity/sets/sections/BCs and deliver actual screenshots. Only Initial may exist. Do not define temperatures, heat sources, heat losses or DTPI steps; do not submit jobs or datacheck. Preserve prior CAEs and logs, and publish only reviewed source and small evidence under the existing standing authorisation.
