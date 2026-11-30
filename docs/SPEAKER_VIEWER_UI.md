Read-only speaker analysis viewer

Status: isolated UI integration; displays only previously saved, fully verified speaker sidecars. It does not run diarization or enable a model.

## User experience

- Results page includes a bilingual View speaker labels / Ver identificación de hablantes action.
- The action stays hidden unless the desktop bridge finds at least one sidecar that passes current transcript-hash and receipt validation.
- Opening the action loads the completed transcript snapshot and re-verifies every sidecar before displaying it.
- Native read-only dialog shows original timestamp, anonymous speaker label, assignment status, candidate coverage and original transcript text.
- Mixed-speaker, overlapping, uncertain and unassigned segments remain explicit; the UI does not invent a speaker label.
- Speaker IDs are rendered as Speaker 1 / Hablante 1 in first-occurrence order. No identity recognition or automatic person names.
- Existing manual transcript editor, Ollama options, ZIP output and original source files are unchanged.

## Validation

Windows 2022 / Python 3.13 / Qt offscreen run 46334021204 succeeded: 74 tests passed, including sidecar persistence, alignment, transcript editor regression and native dialog display. Node syntax checks for ui/app.js and ui/locales.js passed.

The initial workflow attempt failed because the branch did not yet contain the sidecar test modules. Those complete modules were added; the corrected workflow includes all required paths and passed.

## Explicit boundaries

This is a viewer for a saved sidecar, not a Community-1 integration. It does not run inference, fetch model files, request credentials, add dependencies beyond the existing Qt runtime, or change the installed 1.0.2. It remains separate from Ollama. The action is hidden when no valid sidecar exists.

The ASUS CPU inference, fixed AMI DER, duration and RAM acceptance remain outstanding. No public release, installer build or automatic speaker processing is enabled.
