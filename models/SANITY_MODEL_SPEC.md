# Sanity Model Specification

**M1-PRE-DTPI-V4 · UNVERIFIED · Editable CAE built and reopened for review**

The purpose of this stage is to inspect a two-dimensional, spatially local deposition grid and two simplified restraint arrangements before defining thermal preprocessing. It does not establish the accuracy of temperature, stress, transformation or distortion predictions. The complete local build instructions are in [Handoff v4](sanity/pre_dtpi/HANDOFF_V4.md).

| Definition item | Current design |
| --- | --- |
| Units and coordinates | mm, N, s, tonne, degrees Celsius. Global X is travel; Y is height. |
| Substrate | 252 by 8 mm in-plane, with a candidate 76 mm out-of-plane section thickness. |
| Wall | x=23.5 to 228.5 mm, y=8 to 56 mm; 20 layers, each 2.4 mm high; candidate section thickness 7 mm. |
| Activation block | 2.5 by 2.4 mm, exactly one four-node quadrilateral per block. 82 blocks per layer, 1,640 total. |
| Activation element sets | Each model's Part has `Set-drop-LL-BB` and a legacy name for each wall cell (for example, `Set-drop-02-01` and `ACT_L02_B01`). Layers ascend from the substrate. In every layer the spatial index increases from left to right. The [run_005 mapping](../verification/pre-dtpi/run_005/set_mapping.csv) gives actual labels and centres. |
| Base mesh | 86 columns by 4 rows, 344 always-present elements. |
| Complete model | Each of the three single-model CAEs contains 1,984 elements, 2,095 unique nodes and 83 shared base/wall nodes. |
| Connectivity | One continuous native planar part. Shared nodes at all adjoining blocks and the base/wall interface. |
| Thermal model | DC2D4; no temperatures, heat flux, convection or radiation assigned at this stage. |
| Mechanical models | CPS4. BC-01: left lower corner U1/U2, right lower corner U2. BC-02: U2 on both 10 mm bottom end strips, plus U1 at the left lower corner. Middle bottom remains free. |
| Steps and execution | Initial only. No removal, reactivation, DTPI, analysis steps, jobs, datacheck or solver. |
| Materials | Reuse reviewed local data and record gaps; no new constitutive implementation. Candidate width equivalence remains unverified. |
| Build acceptance | Reopen the actual CAE; read back counts, connectivity, sets, sections, element types, BCs and scope limits; deliver real Abaqus screenshots. |

The earlier 10.25 mm grid remains a paused historical local model. The old 400-block/500-element cap does not apply to this revision: locality requires more blocks. The implementation ceiling is 2,000 elements per model, with no silent refinement. The 5 mm alternative is not selected for this build. Main chose 2.5 mm after the maintainer's instruction to proceed following [run_002](../docs/research-runs/RUN-002.md); this is not a claim that the maintainer explicitly prescribed that number.

## Evidence and pending decisions

[RUN-008](../docs/research-runs/RUN-008.md) completed static engineering inspection of all three single-model CAEs. The thermal Part now has one named surface per bottom, end and shoulder edge of the substrate, numbering 98 in total. They cover 315 mm of exterior. The 82 substrate-side surfaces under the wall cover the other 205 mm of its perimeter. The [readiness report](../verification/pre-dtpi/run_008/ENGINEERING_READINESS.md) links the material, section, assembly, restraint and region audits. All models stop at Initial for maintainer review.

The three editable models are archived separately according to [AGENTS.md](../AGENTS.md). In [run_006](../docs/research-runs/RUN-006.md), the thermal Part acquired one owner-specific `Surf-drop-top-LL-BB` for each `Set-drop-LL-BB`. The [surface map](../verification/pre-dtpi/run_006/top_surface_mapping.csv) identifies its upper neighbour across the shared edge. Layer 20 has no upper neighbour.

The [RUN-007 mapping](../verification/pre-dtpi/run_007/exposure_mapping.csv) adds 82 substrate-owned top segments under the wall and one left and one right end for each of the 20 wall layers. Layer 00 is a surface index on the existing substrate. Its top is initially a candidate for environmental exchange until the same-column first-layer cell activates. Each named end becomes a candidate when its owner activates, subject to future contact or coverage. The original exposed substrate top outside the wall projection remains represented by `S_BASE_TOP_LEFT` and `S_BASE_TOP_RIGHT`.

A future exposure rule can enable environmental exchange on an active owner's top while the upper neighbour is absent or inactive. For example, after 01-09 activates its top is a candidate. When 02-09 activates, retire environmental exchange on 01-09's top, preserve conduction across their shared nodes, and use 02-09's top as a candidate until 03-09 activates. This stage stores surface definitions and adjacency only. Thermal boundary values and activation history await the maintainer's decision.

The [independent design check](../verification/pre-dtpi/v4/design-check.json) was used as the analytical reference. In [run_004](../docs/research-runs/RUN-004.md), Abaqus/CAE 2024 rebuilt the three models. The [database audit](../verification/pre-dtpi/run_004/model_audit.json) records the mesh, interface, sections, material table counts, Initial steps and restraints. The run log links the actual GUI views and the spatial activation manifest.

Deposition temperature, stress-free reference state, heat-source implementation, activation timing, convection/radiation, thermal equivalence, convergence and physical acceptance criteria remain open. Historical source parameters and excerpts remain restricted local evidence; the original DFLUX is not imported into this model. See [run_003](../docs/research-runs/RUN-003.md) for the preparation record and [Research Card](../research/RESEARCH_CARD.md) for the current state.
