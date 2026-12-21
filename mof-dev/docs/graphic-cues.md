# Editable graphics cues from narration

Use this when a graphic needs to enter or leave with a spoken word. From mof-dev:

```sh
python -B -m mof align-id examples/alignment/timeline.json --words examples/alignment/words.json --shot a --find hak --cue-grafis cues-v1.json
```

Use a new output path. Omit the shot/find pair to export all expected tokens as candidate triggers; keep only the ones your design needs. The example exports both occurrences of “hak” in shot a as separate entries. For an authorized local recording, replace --words FILE with --audio FILE --model LOCAL_MODEL_DIRECTORY. Without evidence the available timing is estimated. Reuse saved word evidence when it already exists. The standard align-id output and preview path are unchanged unless cue export is requested.

Each entry refers to a recording (top-level recording_id), shot and one-based word_index. The trigger is the expected narration word. Edit graphic to your chosen label or asset reference; set start and end to the desired display interval in seconds from the recording start. Treat end as exclusive. Keep start < end and check the interval against the delivery timeline. An editor or custom renderer can read these fields; compose does not automatically apply cue sheets.

Keep timing_evidence with the entry even when creative timing changes:

| Timing status | Meaning |
|---|---|
| estimated | Interpolation inside the shot; check against the recording. |
| asr_indicated | Anchor from recognized word evidence. For an imported word list, its provenance is supplied by the editor. Synthetic fixtures exercise the format only. |
| human_confirmed | Every observation backing the anchor explicitly had source set to manual and a nonblank reviewed_by. This records the supplied attestation for narration timing. |
| needs_review | Incomplete manual attestation or a mixed manual/ASR anchor. |
| unresolved | No positive timing interval could be allocated. Editable display times are null; omit from render until resolved. |

For example, an editor who actually checked a word may supply an evidence row like `{"text":"hak","start":0.51,"end":0.72,"source":"manual","reviewed_by":"editor-id"}`. Never generate reviewer attestations on behalf of a human. Legacy manual rows without a reviewer remain usable for alignment. Confirming a word's timing does not approve the graphic, its wording or a later visual offset.

New entries have cue_review set to null. When a person checks the edited preview, they can record who reviewed it and the start/end and graphic they approved in that field. Clear or renew that approval when changing the cue. Keep the original timeline, evidence and previous cue sheet, and use a fresh filename for regeneration.

## P1 validation

Starting main: 28c9601. Windows 10, Python 3.12.10, FFmpeg 9.1, cached faster-whisper-small, CPU int8. Running align-id with --audio, --model and --cue-grafis on the previous seven-second timeline and synthetic English-voice narration produced five cues: radio and studio from ASR, two Rani occurrences and di estimated. No human timing was claimed.

For one custom-render check, retained the radio entry, changed its graphic to RADIO and its display interval to [3.25,4.25). The ASR interval [3.06,3.76] remained in timing_evidence. A local FFmpeg test consumer read the JSON and rendered a lossless 360×640 video with narration at 24 fps. Decoded pixel comparison against the blank background found graphic pixels on frames 78 through 101 inclusive out of 168. This verifies cue timing in that renderer. No human listening or artistic assessment was performed.

Synthetic regression cases exercised reviewer-attested manual timing, manual timing without attribution, mixed anchors for a multiword expansion, estimates, unresolvable zero-duration gaps, repeated-word selection and refusal to overwrite edited data. The hypothetical reviewer in tests is fixture data.

Three alternating baseline/candidate trials each for an asset-free animation and imported-footage edit, with the same FFmpeg recipes and assets. Median seconds for environment setup, ready-to-preview and total through FFprobe: animation 0.406/0.399, 0.499/0.499, 0.956/0.945 (before/after); footage 0.392/0.382, 1.014/0.995, 1.439/1.440. All twelve previews succeeded on the first render, with identical hashes per brief and zero additional questions. Neither simple path performed alignment or cue export. This small scripted check does not measure user time or token savings.

Final regression on Windows with FFmpeg 9.1: python -B -m unittest discover -s tests ran 85 tests in 543.079 s. 83 passed and two optional Remotion tests were skipped because the adapter dependencies were absent.
