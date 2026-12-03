# Research Run Logging and GitHub Synchronisation

These instructions apply throughout this repository to Codex and all VeriCAE research roles. Main maintains the research logs, [Research Card](research/RESEARCH_CARD.md) and [Decision Log](research/DECISION_LOG.md) under VeriCAE Research 0.5.6, Workspace Format v1.

## Archive models and job working directories

Keep each active Abaqus Model in its own local `models/<ModelName>/<ModelName>.cae`. Preserve signed historical multi-model CAEs at their recorded paths. Read back each separated database to verify model identity, mesh, named regions and boundary conditions.

Give every job a separate local directory `models/<ModelName>/INP/<JobName>/`. Write the job's INP there and set its AbqJobPilot `work_dir` to that directory's resolved absolute path. Store its ODB, STA, MSG, DAT, LOG, restart files and required input dependencies together there. For a restart, retain the parent job's files and supply the files needed by the child in its own working directory. Reserve directories as needed before creating any Abaqus Job.

Keep these model databases and job working directories local. Publish reviewed source and selected small evidence under the existing repository rules. Historical Run evidence stays at its recorded location.

## Open a run

Open one Markdown log in `docs/research-runs/` when work on an independent scientific objective begins, including analytical work that may never reach a solver. Routine repository maintenance does not consume a Run ID.

Main alone allocates IDs across sessions. Check the existing logs on current `origin/main` and any open local logs. Start at 001 and increment the highest issued number by one, retaining at least three digits. Use the same number for the project Run ID and VeriCAE filename. For example, `run_001` belongs in `docs/research-runs/RUN-001.md`. Put the ID in the Markdown record and keep that one file for the objective. Resume open work under its existing ID. Keep any actual solver job or execution receipt ID separate.

## Record the research

Use the existing VeriCAE Conduct Markdown record. Main records the following as the run progresses.

| Part of the record | What to capture |
| --- | --- |
| Question and inputs | Scientific objective, hypothesis, model version, input revisions and SHA-256 digests of the shareable inputs actually used. |
| Changes and execution | What changed from the baseline and why, who did the work, the actual steps and whether any execution was real, simulated or never started. |
| Observations and results | What was observed or calculated, with units, locations and time intervals where applicable. Identify actual outputs and their SHA-256 digests. |
| Verification and limitations | Link to evidence, state the comparison method and criterion, report agreement or discrepancy, and identify missing checks or restricted evidence. |
| Outcome and decision | State whether the attempt succeeded, failed, was rejected or was aborted. Record the failure, rejection or stop reason where applicable, the scientific decision, unfinished tasks and the next step. |

If a calculation did not run, record why and which results or evidence are unavailable. Preserve every outcome. Never delete, overwrite or renumber a completed log. For a correction, use the next numbered record, identify it as a correction, link the original and state what changed, why and on what evidence.

## Close and publish each run

1. Finalise the log for every outcome. Update the Research Card and Decision Log with the Run ID, outcome, decision and a relative link to the log. Update relevant evidence links and recalculate the Card's affected SHA-256 references from the actual files.
2. Review the material for the public repository. Include the log, relevant independently developed model source, shareable verification evidence and selected small results. Keep partner originals and unauthorised sensitive derivatives, credentials, local configuration and large solver databases out of Git. `Raw/` and `Runs/` remain local at every directory depth and in every letter case.
3. A small Abaqus `.sta`, `.msg`, `.dat` or `.log` file, or a relevant excerpt, may be published directly in `verification/abaqus-evidence/` after content review. Link each published file from its run log. Check headers and echoed input for private paths, identifiers, model data and credentials. For an excerpt, identify the source job and selected step, increment or line range using shareable details. Keep the original solver working files in the corresponding local Job directory.
4. Stage the reviewed files by explicit path. Inspect their staged contents and the complete outgoing commit trees for restricted material. Commit with the Run ID and push normally to the existing public `origin/main`. The maintainer's standing authorisation covers each reviewed run without further push confirmation. Use a fast-forward push and verify the new commit on GitHub. If synchronisation fails, retain the local record and commit, resolve the issue and retry without force-pushing or replacing published history.
