---
schema_version: 1
project_name: Martensite-stainless-steel-CAE
revision: 2
phase: PLANNING
main_writer: Martensite-stainless-steel-CAE Main
model:
  path: models/SANITY_MODEL_SPEC.md
  version: M0-DRAFT
  qualification: UNVERIFIED
references:
  - path: AGENTS.md
    sha256: 'e556d855fd5893735b0b59bf7315939c7cf931e55e5005bafdcd0c1978662626'
  - path: README.md
    sha256: '331da4c662c97ae2e16932658c7d64430f90316e16c7d0ba2fefa20483077b9a'
  - path: research/RESEARCH_CONTRACT.md
    sha256: '90353d66fac23d23ab908034d7f47035f48e792de4e4c1b146995ba508769810'
  - path: research/RESEARCH_ROADMAP.md
    sha256: '78aedfcffd24e3e97df1dc6ed4fdb9aaa5f50013e109fae74ddc5a69a85210dd'
  - path: research/DECISION_LOG.md
    sha256: '8b041fd5976aae303f07697eb681c06795faa188947e9515dbc860d4522af80b'
  - path: research/TASK_CARDS.md
    sha256: '75464b48abfe2e57f265931da67548321195bcce1b08f4ca695ea1d00202d018'
  - path: models/SANITY_MODEL_SPEC.md
    sha256: 'e3c80afccb6af05c87c2ce54ba36d2ceaad096c21d9b9db1d1759dcd47633ab8'
  - path: docs/initiation/HANDOFF.md
    sha256: '0f5db10c2515950f7553d52c4f1486ed203546e10e26bcae7c05bf836628ebe3'
  - path: .abqjobpilot/link.json
    sha256: 'f83701780871b75120b9d11c58051e8faf3791410417d1663c9ce31f25a4c892'
receipts: []
---

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## ⚛️ CAE Agent · Research Workspace

**Martensite-stainless-steel-CAE** · Draft 02 · Planning

### ❶ Research Contract

> Which deposition, thermal and restraint effects must a simplified macroscopic WAAM model reproduce before it can support a study of martensitic transformation?

The [draft contract](RESEARCH_CONTRACT.md) identifies the decisions required to select a baseline and assess its intended use. The user has yet to confirm any specific model or scientific acceptance criterion.

### ❷ Research Assumptions

- **Given.** An existing three-dimensional model is available locally as historical reference. Partner originals stay in their local directory.
- **Proposed.** Start from physical assumptions, simplify the fixture to preserve the relevant mechanical and thermal effects and check deposition, element activation, temperature histories and the stress-free reference state first.
- **Open.** The geometry, material data, unit system, fixture release, activation definition, reference observations and tolerances require agreement.

### ❸ Model Evolution

| Version | Definition | Qualification |
| --- | --- | --- |
| M0-DRAFT | [Specification record](../models/SANITY_MODEL_SPEC.md) listing open decisions for a minimal case. No analysis input exists for this record. | UNVERIFIED |

### ❹ Research Subagent

| Main Agent | CAE Subagent |
| --- | --- |
| Maintains the contract, card and decisions after scope confirmation. | Would prepare model definitions and check inputs for an assigned task. |

| Results Subagent | Independent Validation |
| --- | --- |
| Would relate reviewed outputs to agreed observation points and units. | Would check the comparison evidence and limits of any qualification. |

These are proposed responsibilities. Persistent research roles and task dispatch remain unverified.

### ❺ Research Roadmap

1. Confirm the [contract](RESEARCH_CONTRACT.md), candidate comparison case and acceptance criteria.
2. Reconstruct and verify the macroscopic deposition, thermal and reference-state response.
3. Investigate solid-state transformation, then develop temperature- and phase-dependent CPFEM and distinguish transformation-induced plasticity from dilatation.
4. Consider multiscale integration once the transferable quantities and their verification are defined.

The [roadmap](RESEARCH_ROADMAP.md) lists the evidence needed at each decision.

### ❻ Next Action

> Await the user's instruction to review the draft contract and select the first comparison case and observations.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The [Phase 00 handoff](../docs/initiation/HANDOFF.md) records the Git and research status. The [Task Cards](TASK_CARDS.md) contain one proposal for review.
