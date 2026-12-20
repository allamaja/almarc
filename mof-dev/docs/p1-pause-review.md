# Pause review on a working copy

Baseline: c2ffdf8932220858ae6c4302524aa1a88f60d375. Added one opt-in flag to the existing measurement command. With no flag, ukur keeps its prior metadata fields and does not decode audio. Neither the production prompt nor the backend contract changes.

From mof-dev, run `python -B -m mof ukur work-copy.mp4 --jeda 0.25`. The JSON lists intervals below the existing QC detector threshold (-50 dB for at least 0.5 s) and at most one proposed source range. Margin is seconds of quiet to retain at each detected outer edge. The range uses seconds from the start of the source, before frame snapping. Interior pauses stay in the range. No media or project file is written. The range is advisory; listen and inspect the frame content at each edge before approving a change to dialogue or locked VO. Soft speech, breath and intended room tone can satisfy the detector.

## Source-offset audit

The FFmpeg adapter trims the frame interval of the current shot starting at the beginning of its footage. Preview frame offsets select a timeline range. The Remotion adapter currently accepts photos. Neither adapter consumes a source in-point; the proposal is not inserted into project.json. Previously approved custom editing or an editor handoff can use it after human review.

## Functional check

Generated a 5 s, 360×640, 24 fps MP4 with ALAC audio and 440 Hz tones in [1,2] and [2.75,3.75] seconds. Measurement on a working copy found quiet intervals [0,1.000021], [2,2.750021] and [3.75,5]. With 0.25 s margin the proposed range was [0.750021,4]. It retained both signals and the 0.75 s interior pause. The baseline could expose the same events with a separate FFmpeg run but required interpreting the log and applying margins manually. Source and copy SHA-256 matched before and after. This is evidence of boundary arithmetic on synthetic audio, not dialogue accuracy or time saved by a human editor.

Regression coverage includes opt-in output shape, edge and internal pauses, fully quiet and active inputs, invalid margins, missing/multiple audio streams and ambiguous stream timing. A full-duration uncut preview remained the deliverable for every trial.

## Matched timing

One Windows 10 machine, Python 3.12.10, FFmpeg/FFprobe 9.1. Three fresh output folders per arm per brief; baseline/candidate order alternated. Identical recipes, fonts, settings, and inputs. Archive extraction plus synthetic fixture setup took 1.454 s on the successful run. One preliminary fixture-generation attempt failed on FFmpeg expression quoting and was corrected before measuring either arm.

Median seconds. Setup is the environment report. Ready-to-preview starts immediately afterwards and ends when the MP4 is written. Total includes setup and stream/frame verification.

| Task | Setup before / after | Ready-to-preview before / after | Total before / after |
|---|---:|---:|---:|
| Paper animation without supplied assets, no scan | 0.940 / 0.766 | 1.080 / 0.750 | 2.094 / 1.607 |
| Imported footage, metadata only, full preview | 0.822 / 0.707 | 1.812 / 1.672 | 2.689 / 2.498 |
| Requested pause review and full preview | 0.833 / 0.676 | 2.385 / 1.824 | 3.333 / 2.598 |

Simple: run the existing 96-frame procedural paper animation, then FFprobe. Edit: ukur, FFmpeg overlay with original audio copied, then FFprobe. Review: baseline used ukur plus explicit FFmpeg silencedetect, candidate used ukur --jeda 0.25; both followed the same edit render. Baseline manual interpretation time is excluded. Each of the 18 scripted renders completed on its first attempt with no additional questions, help or rework. Hashes matched per brief across all six outputs. No user interaction, normal-speed listening, or token usage was measured. The small sample does not establish a general speed advantage. The simple path runs no new operation; in the candidate the requested scan added 0.152 s to median ready-to-preview versus metadata-only editing.

Full suite: python -B -m unittest discover -s tests, 80 discovered in 158.140 s; 78 passed, two optional Remotion tests skipped in the clean checkout.
