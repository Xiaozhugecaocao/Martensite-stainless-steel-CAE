---
schema_version: 1
project_name: Martensite-stainless-steel-CAE
revision: 4
phase: REVIEW
main_writer: Martensite-stainless-steel-CAE Main
model:
  path: models/SANITY_MODEL_SPEC.md
  version: M1-PRE-DTPI-V4
  qualification: UNVERIFIED
references:
  - path: AGENTS.md
    sha256: 'e556d855fd5893735b0b59bf7315939c7cf931e55e5005bafdcd0c1978662626'
  - path: README.md
    sha256: '331da4c662c97ae2e16932658c7d64430f90316e16c7d0ba2fefa20483077b9a'
  - path: research/RESEARCH_CONTRACT.md
    sha256: '34ab193d906d2a15372004df07abc3e0fdfe4a6e0ef5283875aff460bf8a2570'
  - path: research/RESEARCH_ROADMAP.md
    sha256: '78aedfcffd24e3e97df1dc6ed4fdb9aaa5f50013e109fae74ddc5a69a85210dd'
  - path: research/DECISION_LOG.md
    sha256: '6beed807e302d97c2582a19bc082eef8df9289e2fc3bee74e15d4d115c905fe9'
  - path: research/TASK_CARDS.md
    sha256: '37399eece022e03aa38db22c5869220a6eacffb2e0151b50e2f498172f169ee3'
  - path: docs/research-runs/RUN-002.md
    sha256: '4bde9bfac051737bb86ef8f8b12d86cc4889b9ffdbdc4786698f418f06475419'
  - path: models/SANITY_MODEL_SPEC.md
    sha256: 'c38ef53ac8a0e190ec92e9c8caffda6b67b6f7e8aaa948abae823aaa6e4bb353'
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
receipts: []
---

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## ⚛️ CAE Agent · Research Workspace

**Martensite-stainless-steel-CAE** · Revision 04 · Model handoff prepared

### ❶ Research Contract

> Which deposition, thermal and restraint effects must a simplified macroscopic WAAM model reproduce before it can support a study of martensitic transformation?

The [contract](RESEARCH_CONTRACT.md) retains open physical acceptance criteria and records the authorised pre-DTPI build scope. After the source review and instruction to proceed, Main selected a 2.5 mm activation grid for local reconstruction. **Preparation state:** HANDOFF_READY. **Local v4 CAE state:** NOT_BUILT_HERE. No solver execution is authorised by this handoff.

### ❷ Research Assumptions

- **Given.** An existing three-dimensional model is available locally as historical reference. Partner originals stay in their local directory.
- **Selected for construction.** The complete two-dimensional geometry, mm-based units, 2.5 by 2.4 mm grid and two simplified mechanical restraint variants are defined in [Handoff v4](../models/sanity/pre_dtpi/HANDOFF_V4.md). Each activation block is one element.
- **Open.** Initial temperature, thermal boundaries, heat input, detailed activation timing, stress-free reference state, material qualification, fixture release and physical acceptance criteria remain undecided.

### ❸ Model Evolution

| Version | Definition | Qualification |
| --- | --- | --- |
| M0-DRAFT | Initial planning definition, retained in repository history. | UNVERIFIED |
| Local v3 | Paused 10.25 mm model retained locally after the maintainer rejected its activation length. | UNVERIFIED |
| M1-PRE-DTPI-V4 | [Current specification](../models/SANITY_MODEL_SPEC.md): 1,640 activation blocks, 1,984 total elements, 2,095 nodes. Design checks passed; actual CAE rebuild pending. | UNVERIFIED |

The Phase 01A model from run_001 is preserved locally. The [run_002 audit](../docs/research-runs/RUN-002.md) succeeded in tracing the longitudinal scales, direction reversal and offset of the branch switch. It produced no model revision.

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

> Local Codex should execute [Handoff v4](../models/sanity/pre_dtpi/HANDOFF_V4.md), preserve its existing work, rebuild and reopen the actual CAE, and provide real screenshots and readback checks. Keep Initial only. The [run_003 record](../docs/research-runs/RUN-003.md) covers preparation; it is not evidence of local CAE execution.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The [Phase 00 handoff](../docs/initiation/HANDOFF.md) records the initial workspace. The [Task Cards](TASK_CARDS.md) and [Decision Log](DECISION_LOG.md) record the audit scope and pause.
