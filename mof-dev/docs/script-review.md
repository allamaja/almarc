# Review an Indonesian script against word evidence

Use this only when the brief calls for checking dialogue. From mof-dev:

```sh
python -B -m mof align-id timeline.json --words words.json --cek-naskah
python -B -m mof align-id timeline.json --audio work-copy.wav --model PATH_TO_LOCAL_CT2_MODEL --cek-naskah
```

Put the approved expected words in each shot's vo or line, on the source recording's clock. A whole-project locked_text alone does not supply per-shot expectations. For saved evidence, use the existing [timeline](../examples/alignment/timeline.json) and [word file](../examples/alignment/words.json) formats. recording_id must agree. Keep the provenance of a supplied word list with the project: it may contain ASR, manual notes or synthetic observations. Direct audio mode uses local faster-whisper, CPU int8, Indonesian, word timestamps and an existing CTranslate2 model. No download, upload or media modification is required. If neither evidence source is available, the review is not_tested.

Read script_review before drawing conclusions. It compares the expected and observed token sequences per shot using the same normalization and ordered matches as alignment. Counts and estimated timestamps in words serve timing, not proof that the words were spoken.

- **consistent_with_evidence** means the normalized sequences agree. ASR can produce plausible words in noise. Human approval is a separate decision.
- **needs_review** identifies different_wording, expected_without_match or extra_evidence. Inspect the expected token indices (one-based), the observed wording and times when present. For an unmatched phrase, listen_from / listen_until are a context window bounded by neighboring observations or the shot edges. They do not locate the missing speech. With repeated words, which occurrence was unmatched can be ambiguous.
- **no_expected_text**, **no_word_evidence** and words listed under **outside_shots** require checking the input or boundaries. With no usable words, listen across the shot. An empty ASR result cannot establish that a shot is silent.
- Punctuation and case use the existing tokenizer and key; currency, numbers and project-declared pronunciations use align-id expansions. Unknown spellings remain visible. Add an alias only when its equivalence for this project is established. Preserve the original script and evidence.

Start with the flagged shot. Confirm recording identity and listen around the relevant context if authorized and possible. Record the reviewer's decision separately: heard as scripted, accepted equivalent, genuinely missing, or still uncertain. Do not automatically replace dialogue, edit locked VO or certify completeness. No ASR or comparison runs on the normal preview path.

## P1 validation on Windows

Baseline 6380171, Windows 10, Python 3.12.10, FFmpeg 9.1, faster-whisper 1.2.1 with an already cached faster-whisper-small model on CPU int8. No installs or downloads. The optional comparison reuses align-id's existing sequence matching and takes its evidence before interpolation.

Deterministic word-evidence tests distinguished an undeclared alternative spelling (aktifitas/aktivitas) from a declared equivalent, retained both expected occurrences of tim, flagged one unmatched occurrence when only one was supplied, grouped the unmatched phrase di ruang, and reported the extra observation desis. Empty evidence, missing per-shot text and a word crossing a shot boundary have separate review signals. On the existing alignment example, removing the new review field yielded exactly the original alignment output.

For an actual offline ASR exercise, Windows TTS spoke “Rani. Rani. Radio. Studio.” The expected text intentionally included “di” before “studio”. The available desktop voice was English (US). The timeline covered the full clip in one shot. The clean, noisy and noise-only WAVs were processed with the audio command above; noise was seeded pink noise (1729, amplitude 0.22). No human word annotations or listening test.

| Audio | Evidence and review outcome | CLI seconds |
|---|---|---:|
| Synthetic speech | Both names recognized as Ronnie. Expected di unmatched; listen around 3.06–5.20 s. | 17.43 |
| Same speech plus noise | Both names recognized as Ronny. Expected di unmatched; listen around 3.02–5.24 s. | 19.59 |
| Noise only | ASR returned Terima at 5.10–6.50 s. Flagged differing wording. | 19.22 |

Each duration includes model loading and decoding in a new process; other regression work ran concurrently. The first sandboxed attempt to enumerate TTS voices was unavailable; the existing local Windows speech interface supplied the synthetic fixture. The saved-word and no-evidence CLI routes also ran. All three live ASR trials needed human review. This is a functional test of routing uncertain evidence, not an accuracy benchmark for Indonesian speakers. No threshold or release decision changed.

Full regression command: python -B -m unittest discover -s tests. 82 discovered in 122.778 s, 80 passed and two optional Remotion tests skipped.

### Fast path

Three alternated baseline/candidate trials per brief, identical Windows machine, sources and creative recipes, fresh output names. Successful fixture setup (including baseline archive) took 0.968 s. Median seconds below separate the environment report, ready-to-first-MP4, and total through FFprobe.

| Brief (no review requested) | Setup before / after | Ready to preview before / after | Total before / after |
|---|---:|---:|---:|
| Four-second paper animation, no supplied assets | 0.416 / 0.607 | 0.496 / 0.518 | 1.020 / 1.186 |
| Five-second imported footage with source audio | 0.415 / 0.462 | 1.007 / 1.006 | 1.483 / 1.517 |

All 12 scripted runs produced the preview on the first render, without questions, help or revisions. SHA-256 matched per brief across runs. No ASR or transcript comparison occurred in these paths. These small timing differences do not establish an end-to-end speed improvement or slowdown. User time and token usage were not measured.
