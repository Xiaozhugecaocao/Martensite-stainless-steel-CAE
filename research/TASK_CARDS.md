# Task Cards

**Model review · v4 CAE built and reopened**

| Proposed task | Inputs | Expected outcome and acceptance | Permitted changes and status |
| --- | --- | --- | --- |
| P01 · Review the macroscopic reconstruction scope | [Draft contract](RESEARCH_CONTRACT.md), [roadmap](RESEARCH_ROADMAP.md), [specification](../models/SANITY_MODEL_SPEC.md) | A user decision on the representative case, observables, fixture assumptions, comparison evidence and acceptance criteria. Record remaining unknowns. | Discussion only until the user authorises the next phase. Proposed, unassigned. |

Main maintains the [Research Card](RESEARCH_CARD.md) and records actual assignments, allowed artifact paths and acceptance criteria before dispatch. The proposed task has no dispatch, reply, solver run or receipt. Persistent research-role thread bindings have not been verified in this phase.

## T001 · Phase 01A model and readback

Main executes the v3 handoff in single-writer mode. Inputs are the Phase 00 specification at revision 55a8121, the maintainer's local v3 handoff and approved local reference material. Build one native 20 by 20 wall, 24 by 4 substrate and three mesh-identical models. Review only Initial, geometric regions, material provenance and the two distinct support schemes. Require exact object counts, shared connectivity, complete section assignments, expanded constrained degrees of freedom and authentic CAE images.

Permitted outputs are independent source in `scripts/` and `models/sanity/pre_dtpi/`, reviewed evidence under `verification/pre-dtpi/`, the review report, project records and a local database under `Runs/pre_dtpi/`. No temperature field, heat exchange, heat source, activation, job, solver, datacheck, queue or restart. Review shareable files before publication. Status: open. [Run record](../docs/research-runs/RUN-001.md).

## T002 · Inspect the historical moving heat source

Main performed the maintainer's read-only source audit. Inspect dimensions, exponent denominators, layer and direction branches, centre trajectory and switching plane. Cross-check the step periods and evaluate both travel directions. Deliver the detailed table locally and a reviewed run record. The scope excludes model edits and solver activity. Completed with the offset and evidence limitations documented in [run_002](../docs/research-runs/RUN-002.md).

## T003 · Select the revised activation grid and prepare the build handoff

Main selected 2.5 by 2.4 mm activation blocks after the maintainer's instruction to proceed. Prepare [Handoff v4](../models/sanity/pre_dtpi/HANDOFF_V4.md), an independent topology check and a labelled design preview. Preserve the distinction between design checks and actual CAE evidence. The completed preparation is recorded in [run_003](../docs/research-runs/RUN-003.md). No solver or local CAE execution occurred in this preparation session.

## T004 · Rebuild and inspect the actual local v4 CAE

**Completed by Main in [run_004](../docs/research-runs/RUN-004.md).** Main used the local v3 source after a verified backup and fast-forward integration of the v4 handoff. A separate CAE kernel reopened the v4 database, inspected all three models and expanded both mechanical BCs to individual nodal degrees of freedom. Abaqus/CAE GUI supplied the review images. Only Initial exists. The open T001 entry above is preserved as historical text. Work on v3 stopped at the maintainer's direction in run_002.

## T005 · Name individual V4 wall elements

Main will add coordinate-based Part element sets to a local copy of the verified run_004 database, preserve legacy names, and deliver a reopened audit, mapping and GUI selection evidence. Acceptance requires 1,640 singletons in each model, bijective wall coverage, no substrate members, identical left-to-right spatial indexing across all layers and models, and an idempotent second execution. Scope ends at Initial. [Run record](../docs/research-runs/RUN-005.md).

Completed by Main. The reopened [set audit](../verification/pre-dtpi/run_005/set_audit.json) verified all 4,920 memberships, Part-to-instance inheritance and agreement with the original sets. Reapplying the builder created zero new sets in all three models. Three individual selections were demonstrated in the CAE model tree.

## T006 · Archive and verify the thermal block-top surfaces

Main owns the three new model directories, job-folder policy, CAE scripts and reviewed run evidence. Use a copy of the accepted three-model input. Require a one-model CAE per directory, exact retained mesh, all Set-drop and ACT sets and original BCs. Validate all 1,640 thermal top edges with their owner and neighbour, demonstrate native GUI selection, and keep this stage free of jobs, thermal conditions and activation steps. [Run record](../docs/research-runs/RUN-006.md).

Completed by Main. Three [reopened archives](../verification/pre-dtpi/run_006/archive_audit.json) matched the accepted mesh, sets and BCs. The [surface audit](../verification/pre-dtpi/run_006/surface_audit.json) confirmed 1,558 shared interfaces and 82 top-layer edges with no upper neighbour. The run record includes three native GUI selections and the future exposure rule.

## T007 · Name the exposed substrate and wall end edges

Main owns [run_007](../docs/research-runs/RUN-007.md). Back up the signed thermal CAE before modification. Add 82 substrate top, 20 left and 20 right element surfaces and verify all 122 after saving and reopening. Require unchanged existing regions, mesh, materials and Initial state, an exposure mapping, an idempotence check and three actual GUI selections. The mechanical models and thermal physics are outside the editing scope.

Completed by Main. Native readback found 1,792 surfaces and matched all original memberships to the backup. All 82 substrate interfaces had the correct opposite wall owner and all 40 wall ends had one owner. A repeat build created zero surfaces. The [run record](../docs/research-runs/RUN-007.md) links the mapping and three GUI selections.

## T008 · Complete static engineering definitions

Main owns [run_008](../docs/research-runs/RUN-008.md). Add only the substrate's 98 remaining exterior segment names in the thermal model. Back up, save, close and reopen all three native databases. Audit edge ownership, existing regions, mesh, material data and units, section assignments, dependent assembly, supports and Initial-only state against the accepted baseline. Deliver native GUI views, reports, a machine-readable audit and the outstanding material physics list. Solver execution and thermal or activation conditions are outside this task.

Completed by Main. The [engineering readiness report](../verification/pre-dtpi/run_008/ENGINEERING_READINESS.md) records 98 singly owned exterior segments, six material objects matched to the signed reference, exact region inheritance and both support patterns. The three reopened archives await human review.
