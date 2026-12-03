# Research Contract

**Draft 01 · Awaiting user confirmation**

## Research question

Can a simplified macroscopic WAAM model reproduce the sequence of material addition and the thermal and mechanical histories needed to investigate phase transformation in martensitic stainless steel? The first decision is which observations would establish that the reconstruction is fit for this purpose.

## Proposed scope

| Topic | Working position | Decision still needed |
| --- | --- | --- |
| Development baseline | Reconstruct a simplified model from physical assumptions. Use the historical 3D model only for context. | Select the geometry, deposition sequence and smallest representative case. |
| Deposition and activation | Compare intended material addition with the timing, location and amount of active material. | Agree on the representation, initial state of new material and observable used for the comparison. |
| Temperature history | Examine heating, cooling and reheating at defined material locations. | Select points, events, units, reference evidence and comparison interval. |
| Stress-free reference state | Define when newly active material can begin to accumulate stress. | Agree on reference temperature or state, constraint history, and a check that separates activation effects from restrained cooling. |
| Fixture | Retain the restraint and heat transfer that matter for the agreed observations through a physically equivalent simplification. | Identify constrained directions, relevant interfaces, release timing and evidence for equivalence. |

Solid-state phase transformation, temperature- and phase-dependent CPFEM, transformation-induced plasticity, transformation dilatation and possible scale transfer are candidates for later work. Their inclusion and sequencing require separate scope decisions.

## Decisions required for acceptance

Before development, the user and project Main should agree on the quantities of interest, units, reference data that may be used, comparison procedure, numerical tolerances and limits of applicability. The verification criteria for each research stage remain open. No baseline design or scientific acceptance threshold has been approved.

Phase 00 authorised repository organisation and draft documents only. Subsequent authorisation is recorded below and in the [Decision Log](DECISION_LOG.md); it does not retroactively change the Phase 00 record.

## Current development scope — 2026-12-03

The maintainer authorised construction of a simplified two-dimensional model for visual review, ending before DTPI and leaving heat-loss conditions undecided. After pausing the 10.25 mm grid, the maintainer requested a static heat-source audit and then instructed Main to proceed. Main selected the 2.5 mm activation-block candidate for the next build; the detailed definition and its increased element count are recorded in [Handoff v4](../models/sanity/pre_dtpi/HANDOFF_V4.md).

This authorises geometry, mesh, named regions, existing material/section assignments, the two specified mechanical restraint variants, model saving/reopening and structural readback checks. It does not authorise temperature assignment, heat-loss or heat-source loads, DTPI execution, solver submission or claims of physical accuracy. The scientific acceptance criteria above remain open. The build may proceed within this limited scope without reopening those later research decisions.
