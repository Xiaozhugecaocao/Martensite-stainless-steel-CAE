---
schema_version: 1
project_name: Martensite-stainless-steel-CAE
revision: 7
phase: REVIEW
main_writer: Martensite-stainless-steel-CAE Main
model:
  path: models/SANITY_MODEL_SPEC.md
  version: M1-PRE-DTPI-V4
  qualification: UNVERIFIED
references:
  - path: AGENTS.md
    sha256: '948e4026dd2ed0d1af7c0fe550d8dafa2cba7e063de2351a31fc8b53094ee8f5'
  - path: README.md
    sha256: '331da4c662c97ae2e16932658c7d64430f90316e16c7d0ba2fefa20483077b9a'
  - path: research/RESEARCH_CONTRACT.md
    sha256: '34ab193d906d2a15372004df07abc3e0fdfe4a6e0ef5283875aff460bf8a2570'
  - path: research/RESEARCH_ROADMAP.md
    sha256: '78aedfcffd24e3e97df1dc6ed4fdb9aaa5f50013e109fae74ddc5a69a85210dd'
  - path: research/DECISION_LOG.md
    sha256: '8b2f896fe1c907a424b4ff80a48053e905abc9c3cba720bdd1b3b9d252ba1eac'
  - path: research/TASK_CARDS.md
    sha256: 'd0eff8b7636653da58f83b3f3e5f21cedce3cf26052ba947213050fd8b829ef7'
  - path: docs/research-runs/RUN-002.md
    sha256: '4bde9bfac051737bb86ef8f8b12d86cc4889b9ffdbdc4786698f418f06475419'
  - path: models/SANITY_MODEL_SPEC.md
    sha256: 'ef61b57e8e68c21f2c1779ff1dbd73063c8887c15daf3d59d762d7edac0aef10'
  - path: docs/initiation/HANDOFF.md
    sha256: '0f5db10c2515950f7553d52c4f1486ed203546e10e26bcae7c05bf836628ebe3'
  - path: .abqjobpilot/link.json
    sha256: 'f83701780871b75120b9d11c58051e8faf3791410417d1663c9ce31f25a4c892'
  - path: docs/research-runs/RUN-003.md
    sha256: 'ca091e2689f504d1b6df4cf2bff766bd489cc9c19f236ad376fc4871581d11dc'
  - path: models/sanity/pre_dtpi/HANDOFF_V4.md
    sha256: 'af6985fd8cbf6983d09fd24affe21c922664c4ceddaf33ac11a3349bbb4e7c45'
  - path: scripts/check_pre_dtpi_v4_design.py
    sha256: '388c916fac486ce3d71b79f0f7084e553ea1b847f88279f439a60646039687d2'
  - path: verification/pre-dtpi/v4/design-check.json
    sha256: '838a34bcae3e9f39bcd8f128f558a85235b4b1b20309b798a96af3108cf7fd88'
  - path: verification/pre-dtpi/v4/layout.svg
    sha256: '7e4877bea2c3f33a5c5e7293a234ae1471baffef52de71a1a77806849b93a029'
  - path: docs/research-runs/RUN-004.md
    sha256: 'affa0ea8f5f0475989361426440bcc18c21b55ff0ead1ef373adc4663101f89b'
  - path: verification/pre-dtpi/run_004/model_audit.json
    sha256: '7b2e8962242f4eedbacb02e917f88012b16d2bebe5e67a92fb98a8efb0d111e4'
  - path: verification/pre-dtpi/run_004/SHA256SUMS.txt
    sha256: 'a9e69b31bc8451a111a8cab6cb7728491fa9dd90346488cc4ceb911c4c409a92'
  - path: docs/research-runs/RUN-005.md
    sha256: '0e53866ef40c887ebe1b8e57cb338052c95a7a6e634651334d0f62fc135cad56'
  - path: verification/pre-dtpi/run_005/set_audit.json
    sha256: '7e0e741dfe90459bf28dece24a8993f9135a4e15220d30c1eca138efcbb4e938'
  - path: verification/pre-dtpi/run_005/SHA256SUMS.txt
    sha256: '09ae04e5adaacc84ae89f1d572448783292fcafd6ebc839bc08c1fd17b4409d1'
  - path: docs/research-runs/RUN-006.md
    sha256: '3b25434c4c582c5e06b0549bfd9328dea0ed951e56734da0d45bcbfe48ab8d28'
  - path: verification/pre-dtpi/run_006/archive_audit.json
    sha256: 'cbef7d58983f4b070498639c4c9d4417642521b8db8e38c85c95f1ae3d9af715'
  - path: verification/pre-dtpi/run_006/surface_audit.json
    sha256: 'e79c1b8a1d6e3079d3d5cf11c7268a44a336240c43250e8e881ccb585c37912d'
  - path: verification/pre-dtpi/run_006/SHA256SUMS.txt
    sha256: 'b4daa565554adee38e54aabeed0ba1572f767ee8e4fa241087f1c3afe2526856'
receipts: []
---

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## ⚛️ CAE Agent · Research Workspace

**Martensite-stainless-steel-CAE** · Revision 07 · Single-model archives and thermal upper edges verified

### ❶ Research Contract

> Which deposition, thermal and restraint effects must a simplified macroscopic WAAM model reproduce before it can support a study of martensitic transformation?

The [contract](RESEARCH_CONTRACT.md) records the authorised pre-DTPI scope. Following the maintainer's confirmation of the 2.5 mm activation grid, Main built the editable CAE, reopened it and verified the three models in [run_004](../docs/research-runs/RUN-004.md). Physical acceptance criteria remain open.

### ❷ Research Assumptions

- **Given.** An existing three-dimensional model is available locally as historical reference. Partner originals stay in their local directory.
- **Selected for construction.** The complete two-dimensional geometry, mm-based units, 2.5 by 2.4 mm grid and two simplified mechanical restraint variants are defined in [Handoff v4](../models/sanity/pre_dtpi/HANDOFF_V4.md). Each activation block is one element.
- **Open.** Initial temperature, thermal boundaries, heat input, detailed activation timing, stress-free reference state, material qualification, fixture release and physical acceptance criteria remain undecided.

### ❸ Model Evolution

| Version | Definition | Qualification |
| --- | --- | --- |
| M0-DRAFT | Initial planning definition, retained in repository history. | UNVERIFIED |
| Local v3 | Paused 10.25 mm model retained locally after the maintainer rejected its activation length. | UNVERIFIED |
| M1-PRE-DTPI-V4 | The [reopened CAE](../verification/pre-dtpi/run_004/model_audit.json) contains 1,640 one-element activation sets, 1,984 total elements and 2,095 nodes per model. | UNVERIFIED |

The Phase 01A model from run_001 is preserved locally. The [run_002 audit](../docs/research-runs/RUN-002.md) succeeded in tracing the longitudinal scales, direction reversal and offset of the branch switch. It produced no model revision.

In [run_005](../docs/research-runs/RUN-005.md), Main added and verified a second set name for each activation element at the Part level in all three models. The [1,640-row mapping](../verification/pre-dtpi/run_005/set_mapping.csv) gives the label and actual centre for every spatial position and applies to both pass directions.

In [run_006](../docs/research-runs/RUN-006.md), Main separated the three models into individual editable archives and verified all original set memberships and restraints. The [thermal top-edge map](../verification/pre-dtpi/run_006/top_surface_mapping.csv) gives the owner and covering cell of each of the 1,640 top surfaces. All 82 top-layer cells have no upper neighbour.

### ❹ Research Subagent

| Main Agent | CAE Subagent |
| --- | --- |
| Maintains the contract, card and decisions after scope confirmation. | Would prepare model definitions and check inputs for an assigned task. |

| Results Subagent | Independent Validation |
| --- | --- |
| Would relate reviewed outputs to agreed observation points and units. | Would check the comparison evidence and limits of any qualification. |

These describe research responsibilities. Temporary host subagents supported the run_003 design calculation and review; their replies were received. Persistent research-role bindings and direct local Codex dispatch remain unverified.

### ❺ Research Roadmap

1. Confirm the [contract](RESEARCH_CONTRACT.md), candidate comparison case and acceptance criteria.
2. Reconstruct and verify the macroscopic deposition, thermal and reference-state response.
3. Investigate solid-state transformation, then develop temperature- and phase-dependent CPFEM and distinguish transformation-induced plasticity from dilatation.
4. Consider multiscale integration once the transferable quantities and their verification are defined.

The [roadmap](RESEARCH_ROADMAP.md) lists the evidence needed at each decision.

### ❻ Next Action

> Await maintainer inspection of the [single-model archives and thermal surface selections](../docs/research-runs/RUN-006.md). The future top-exposure rule is recorded. All three models remain at Initial pending a separate thermal or activation decision.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The [Phase 00 handoff](../docs/initiation/HANDOFF.md) records the initial workspace. The [Task Cards](TASK_CARDS.md) and [Decision Log](DECISION_LOG.md) record the audit scope and pause.
