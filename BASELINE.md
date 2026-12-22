# Experimental pilot baseline

ALMARC opens with the Sprint 11 toolkit. The public name changes while the MOF package, CLI and backend contract 0.1 remain compatible. One adapter test now checks fictional names for accidental brand coupling. The original project materials carry the MIT license. The product code and synthetic fixtures match the audited candidate.

The README records the Windows audit and known limitations. The next milestone is a first external production report with time to preview, a one-shot revision and the user's assessment. Use those observations to prioritize fixes.
Public candidate verification on Windows with FFmpeg 9.1: 76 tests discovered in 105.171 seconds, 74 passed and two optional Remotion tests skipped because its dependencies were absent in the public checkout.

Agent-first onboarding check (Windows): project-scoped Skills CLI copy into Codex and Claude Code locations, clean public clone, local Python/FFmpeg discovery, two-shot project validation and a 720x1280, 30-frame preview verified with FFprobe. Native host invocation and non-Windows setup were not exercised.

## Creative preview pilot

A participant reported running ALMARC in Gemini Task on Linux cloud with Python and FFmpeg, without Remotion. They preferred the agent's custom 2D animation to the starter's static preview. This was one user's comparison in one environment.

In a separate Windows workflow check, the brief asked volunteers to put paper in the paper bin. With no supplied assets, Python drew a folded sheet and a matching bin icon; FFmpeg encoded a silent 4-second portrait preview (360 x 640, 24 fps). ALMARC QC found 96 expected frames, no black frames and holds at the opening and end. Inspection of three frames showed the sheet approaching and disappearing behind the rim. The end pose could be shortened; normal-speed pacing and audience comprehension still need human review. This check covered a custom preview and QC. Project packaging and recovery were not exercised. All 23 skill tests passed with FFmpeg available.

## Early user production pilot — 2026-12-20

**Evidence level: observational, not a controlled benchmark.** Three early users shared five outputs within roughly two hours of one another. Two reported using Claude, including one who worked from a phone; the third user's AI environment was not confirmed. The repository revision, exact model versions, execution environments and rendering paths were not recorded.

A separate review inspected nine sampled still frames from each shared video and read its media metadata using FFprobe. All five were portrait videos at 30 fps. The following descriptions are anonymized; original media, private conversations, personal names and organizational details are not published.

| Use case | Duration | Shared file dimensions | Audio stream | Observable result |
|---|---:|---|---|---|
| Framework promotion | 12 s | 1080 × 1920 | Present | Typographic motion-graphics sequence explaining a workflow |
| Service advertisement | 30 s | 1080 × 1920 | Present | Product imagery, structured sales messages and call to action |
| Seasonal greeting | 15 s | 720 × 1280 | Absent | Illustrated scenes and greeting typography |
| Accounting explainer | 25 s | 1080 × 1920 | Absent | Visual comparison of two accounting concepts using timelines and icons |
| Editing supplied phone footage | 22.6 s | 478 × 850 | Present | Live-action footage with captions and a designed closing card |

The dimensions describe the shared copies, not necessarily the original renders. Audio stream presence does not establish audio quality, provenance or synchronization. Still-frame inspection does not establish normal-speed pacing, motion quality or audience comprehension. The media were not rerendered, and ALMARC QC, asset permissions, factual claims, project recovery, or backend conformance were not independently verified for these outputs.

### User-reported experience

- One user reported completing the service advertisement from a short brief in approximately 12 minutes, including researching images. This is a self-reported total production time, not an instrumented time to first preview.
- One user reported that the AI offered to add music after a silent preview, but did not pursue that step. Another reported difficulty adding sound.
- The phone-footage example was reported as an edit of supplied footage, rather than generated video.
- Users reported satisfaction with results from simple prompts, and colleagues expressed interest in learning the workflow together.

### Implications and next pilot priorities (proposed)

- **Preserve simple entry:** allow a brief in everyday language and let the agent choose a production method, subject to approvals. Do not turn the capability registry into a mandatory technical questionnaire.
- **Audio guidance:** clarify whether the user wants silence, existing audio, narration, music or sound effects; suggest the lowest-friction available and authorized path, including user recordings or approved speech synthesis when actually available. Respect locked narration, asset rights and installation approvals. Distinguish intentional silence from failed audio production. Verify by listening when possible, not just by detecting a stream.
- **Capability-aware production:** use the existing [production capability registry](mof-dev/docs/production-capabilities.md) and record actual environment, method, setup/preview times and fallback attempts. No token savings are established by this pilot.
- **Research and supplied media:** retain source/rights records, verify marketing and educational claims before release, and support editing existing footage as well as asset-free creative previews. Obtain permission before sharing identifiable media or examples publicly.
- **Measure adoption and reproducibility:** capture the exact commit, agent/model (if known), mobile/browser/local or cloud context, first preview time, requested revision, audio intent and outcome, and whether help was needed. Compare matched briefs with and without ALMARC in the same environment before attributing quality or efficiency gains to the framework.

These cases indicate diverse early usage and interest, not certified platform compatibility, a causal improvement over unaided agents, advertising effectiveness, or production readiness. Treat proposed priorities as candidates for small, evidence-led changes; preserve the existing audited baseline and agent-first onboarding.

[Imported-footage P0 check](mof-dev/docs/p0-footage-check.md) records the synthetic silent and keep-source briefs, overlay review, matched production timings and limits of the comparison.

[Optional pause review](mof-dev/docs/p1-pause-review.md) records source-range suggestions, the source-offset audit, and matched full-preview timings.

[Opt-in script completeness review](mof-dev/docs/script-review.md) includes saved word evidence, offline ASR on synthetic speech and noise, and human-review limits.

[Editable narration cues](mof-dev/docs/graphic-cues.md) separates source timing evidence from display timing and records a frame-verified custom-render check.


## Beginner onboarding checkpoint — 2026-12-22

**Evidence level: observational.** A new participant using ChatGPT in a browser reported about 90 minutes and four conversations of setup. Two shared conversations were reviewed. The assistant reported Python and FFmpeg/FFprobe available in its cloud runtime but could not download the repo; it redirected the participant to Windows setup instead of attempting ZIP upload into the cloud session. The participant already had an extracted ZIP when asked to install Git. Local CLI help, FFprobe metadata and a direct FFmpeg drawtext test with an explicit installed font produced output. The reported backend conformance C1 failed with a Fontconfig configuration error; no creative preview was confirmed. Not all four conversations or actual machine state were independently inspected. No private links, logs, paths or identifiers are included.

**Decision:** preserve the simple agent-first entry, prefer the agent's current environment, offer ZIP upload before switching to local setup, reuse existing downloads and tools, and attempt a brief-specific creative preview instead of a toolkit audit. For beginner troubleshooting, stop the manual loop after two unsuccessful rounds or roughly five minutes without setup progress; this is a decision checkpoint, not a rendering deadline. Local manual setup is opt-in. Preserve project validation, QC, approval boundaries and known failures. Do not require a handoff package during discussion alone.

**Implementation:** entry skills, production and setup modules, user instructions and `doctor`/`lingkungan` advice updated; no renderer, schema, conformance threshold or installation behavior changed. The existing explicit font mapping is documented in the [toolkit guide](mof-dev/README.md#bila-ffmpeg-gagal-menampilkan-teks-fontconfig). Windows FFmpeg 9.1 Fontconfig failure remains open for independent reproduction. Next pilot: test a browser session with blocked GitHub downloads, an existing local ZIP, and a chat-only session. Record manual commands, actual execution environment, time to preview and fallback choice; these onboarding outcomes are not yet measured.

**Verification (Linux, Python 3.12.16, FFmpeg/FFprobe 7.1.6):** 27 skill tests passed (4.046 s), including two new doctor-advice tests; the full suite ran 87 tests in 120.660 s: 83 passed, two Remotion tests skipped (dependencies not installed), one failure and one error. FFmpeg conformance passed. The audio recovery delta (2.38 dB, required <1 dB) and mixed-media preview frame/duration mismatch both reproduced on the unchanged parent commit 10dfe8a in the same environment (2 tests, 25.356 s); no thresholds were changed. The existing explicit font mapping rendered a synthetic 720x1280, 10-frame preview with Carlito TTF under a process-local missing FONTCONFIG_FILE setting; one decoded frame showed legible text. The un-mapped preview also rendered, so this did not reproduce the Windows failure or establish that mapping fixes it. No live beginner-agent retest or Windows retest yet.

## Creative knowledge integration — 2026-12-22

**Sources studied (read, not installed or run):** [Muse Video](https://github.com/LuoJiangYong/muse-video-skill) (MIT) and [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) (its Markdown guides are CC BY-NC 4.0). Adopted as knowledge only; no text, demo, asset or code was copied, and neither project is a dependency.

**Adopted from Muse Video:** idea-to-brief development for discussion-only users, the six crew roles as optional viewpoints (not agents or rounds), comparing story structures only for complex or exploratory briefs, and a lightweight cross-tool handoff (brief, shot list, per-shot prompts, continuity notes) that separates universal direction from platform detail. **Not adopted:** the mandatory eight-phase pipeline, review gates, a new project format.

**Adopted from Lemo-Opuscar:** directing heuristics (one message, opening and ending, signature moment, scale and motion variety, pacing, text legibility, sound) written as contextual advice, and a small style library of six inspirations. **Not adopted:** the 99 styles, heavy installs, Claude dependence, absolute rules (several camera moves, deliberate silences, a fixed arc), mandatory treatment, style frames or storyboard. Legibility figures are rough starting estimates from English and Mandarin guidance; they are not validated for Indonesian readers and are not a QC criterion.

**Implementation:** `skill/modul/arahan-sutradara.md` and `skill/modul/gaya.md` (on demand), one table row in `SKILL.md`, a short brief-development paragraph in `mulai-diskusi.md`. The standard production path (`produksi-video.md`, `hak-dan-etika.md`) does not load them. No renderer, CLI, schema, dependency or threshold changed; a test now checks that the production path never requires the creative modules and a new reading scenario (S6) stays under the existing 12,000-byte budget. Three lines of `SKILL.md` were shortened to stay within the S3 budget.

**Reading path (bytes, deterministic):** one-sentence request (S2) 11,795 → 11,833; discussion (S1) 5,674 → 6,270; footage/VO (S3) 11,957 → 11,995. Creative help adds `arahan-sutradara` (2,991) and optionally `gaya` (2,176) only when needed. Question limits are unchanged. These are file sizes, not model token measurements, and no model-run comparison of the same brief before and after has been performed, so no speed or token savings are claimed.

**Verification (Windows 10, Python 3.12.10, FFmpeg 9.1, Remotion not installed):** baseline commit b070a16: 87 tests, OK, two Remotion tests skipped. Integrated branch: 87 tests, OK, same two skipped. The Linux baseline's audio-recovery failure and mixed-media preview error did not reproduce on this Windows machine; whether they still occur on Linux was not re-tested. No thresholds were changed.

**Not yet verified:** agent behaviour with the new modules across different AI products, effect on questions asked and time to preview, any Indonesian reader's response to the caption estimates. **Next candidates (not started):** a read-time check, rhythm and script-alignment checks, a compact pilot comparing the same briefs before and after on at least three agents.

## Run-first rule for simple requests — 2026-12-22

**Finding (simulation, first turn only):** on the merged integration (3208e90) an agent given "Make a 15-second ad with animation and music" read four skill files and waited with 2–3 questions, as did the parent commit. The "ask purpose and audience" step in `mulai-diskusi.md` applied to every open request, and a request for a real-world fact brief (a foundation profile with a donation account number) skipped `mulai-diskusi.md` entirely because the skill table routes "make a video" to the production modules.

**Change:** `mulai-diskusi.md` gains a short "run first when the request is already enough" rule: state the assumption in one sentence, label placeholders ("Produk Contoh") instead of inventing facts, build the preview, and ask only when a real-world fact, a person or child in user material, or locked VO/footage is involved (one question). The same rule is condensed into step 2 of `produksi-video.md`, where "make a video" requests actually land; there, a user who says they do not know or care about purpose and audience counts as having answered. Discussion requests and "do not produce yet" are unchanged. No threshold, dependency or tool changed; all reading scenarios stay under 12,000 bytes (S2 11,988, S6 under the limit by a few bytes).

**Result (n=1 per cell, Claude subagents reading the skill, no rendering; behaviour in real sessions may differ):**

| Brief | Before | After |
|---|---|---|
| 15-second ad, animation and music | waits, 2 questions | proceeds, 0 questions, "Produk Contoh", assumptions stated |
| "Something cool, just for fun, I don't know the audience" | proceeds, 0 questions | proceeds, 0 questions |
| Foundation profile with real program and bank account | waits, 3 questions, never read `mulai-diskusi` | waits, 1 question for the facts that must not be invented, audience stated as an assumption |
| Discussion: "develop my book-donation idea, do not produce" | asks 2 questions | stays in discussion, asks 2 questions |

**Limits:** one sample per cell, one model family, first turn only, agents knew they were simulating. The fact-brief case still waits instead of building a placeholder preview; that is a deliberate choice, not a measured optimum. No time-to-preview, render quality or token measurement was made, and no savings are claimed.

## Production variants (brand, partner) — 2026-12-22

**Question (issue 1, P2):** can one timeline be reused for another brand without carrying anything over? **Method:** two synthetic projects from `mof baru --intake` (brand-kebun, voice mode; brand-literasi, silent mode), same two shots; rendered project A with brand A, project A with brand B, project B with brand B, and project B with brand A (FFmpeg backend, Windows 10, FFmpeg 9.1, 720x1280, 10 fps).

**Observed:** (1) The picture follows the brand profile and direction only: frame 5 of "project A + brand B" is byte-identical to "project B + brand B" and differs from "project A + brand A". (2) A brand profile that lacks a required asset role is refused with an error, not filled from another brand. (3) Captions and audio stems live in `project.json`, not in the profile, so they travel with the project folder: rendering brand B's project with brand A's voice-mode profile produced an audio stream from B's `vo.wav`, and the render report does not name the stems used. (4) Container metadata carries no brand name, so output files cannot be audited for brand from the file alone.

**Change:** `modul/ganti-brand.md` gains a short section on reusing a timeline (copy `project.json`, replace captions and stems, never point at another brand's folder) and one more leak-checklist line. `tests/test_varian.py` (two tests, skipped without FFmpeg) locks in observations 1 and 2. No CLI, schema, report format or dependency changed.

**Test infrastructure fix:** the reading-budget and module-size tests measured bytes on disk, so a Windows checkout with `core.autocrlf` (CRLF) exceeded the 12,000-byte budget (S6: 12,011 on disk vs 11,897 as committed) although the content was within it. They now measure LF-normalised content. No threshold changed.

**Not done, candidates:** an additive `audio_sources` field in the compose report, and a read-only leak check comparing a render's inputs against the previous brand's tokens. Neither is implemented; both touch the report contract or add CLI surface, which needs a decision. Language variants (captions and VO in another language) need a separate `project.json` today and were not tested beyond that reading of the code. Only synthetic assets and the FFmpeg backend were used; the Remotion backend was not exercised.

## Displayed-facts register (documentation only) — 2026-12-22

**Gap (issue 1, P2):** the footage module says precise facts come from approved sources and a still is checked, but nothing records, per fact, its source, where and when it appears, and which human confirmed it. **Constraint found in code:** `mof paket` copies an explicit file list (project, profile, assets, audio, `rights.json`) and `mof pulih` rejects archive files outside the manifest, so a register cannot be placed inside the package; it is delivered next to it. Overlay boxes carry no text, so text can come only from captions, cue labels or text baked into asset images; only the first two can be matched from files, the third needs eyes or OCR (not added).

**Change (no code):** `docs/fakta-tampil.md` defines a plain table (`fakta.md`: fact exactly as shown, source, shot and seconds, text kind, status `dikonfirmasi-manusia` / `belum-dikonfirmasi` / `tidak-diuji`, reviewer). Agents never write the confirmed status or a reviewer name; revisions reset affected rows; the document states that it proves match-to-record, not truth. `bahan-dan-vo.md` gains one pointer sentence (replacing the "recheck after revision" sentence, now covered by the document); the register applies only when precise facts appear.

**Check (n=1 each, Claude subagents, first turns, no render):** a foundation brief where the user states they are the chair and that the account number is correct: the agent wrote the register from the user's wording, marked every row `belum-dikonfirmasi` with the reviewer empty, recorded the chat statement as a source rather than a confirmation, said that the register does not prove the number is correct, kept the register out of the package, and flagged a timing inconsistency in the brief. A community video with one generic call-to-action sentence: no register suggested. Limits: one sample per case, one model family, user claims in chat were not tested beyond this case, and no automated check exists, so compliance depends on the agent. **Not built:** the read-only extractor of numbers/URLs from captions (needs a decision: extra CLI surface) and OCR.

## Per-shot crop focus now wins over the direction default — 2026-12-22

**Finding:** with `--brand` and `--direction`, the direction's `camera.focus` overrode `shots[].focus`; every preset and the `mof baru` default direction set `camera.focus`, so the documented per-shot focus never took effect on the default path (a landscape photo or clip cropped to 9:16 could lose an off-centre subject while the author believed it was placed). Reproduced on the FFmpeg backend with a synthetic photo (left half red, right half blue): shot focus left and right both rendered the same purple centre crop under the default direction, and pure red and pure blue with `camera` removed from the direction. The old tests covered only the no-direction mode. The backend contract's own rule (C9: never ignore a declared feature silently) points the same way.

**Change:** one shared `composition.shot_focus(style, shot, layout)` replaces the duplicated expression in the FFmpeg and Remotion backends. Order: the shot's focus for that orientation, else the direction's `camera.focus`, else [0.5, 0.5]; out-of-range values are refused wherever they come from. `docs/catatan-pengembangan.md` states the order; `bahan-dan-vo.md` says it in one clause (6,131 bytes of 6,144). `tests/test_focus.py`: five tests without media, and one FFmpeg render test that locks the red/blue result under the default direction.

**Behaviour change, stated plainly:** a project that sets a shot focus different from its direction's `camera.focus` now renders with the shot focus; before, the shot value had no effect. Projects without a shot focus, and the documented example ([0.5, 0.5]), render as before. No CLI option, schema or report field changed.

**Verification:** Windows 10, Python 3.12.10, FFmpeg 9.1; see the pull request for the suite result. **Not verified:** the Remotion render itself (Node and Remotion not installed here; its Python side shares the same function and is covered by the unit tests, but no Remotion frame was rendered); real projects that might rely on the old behaviour were not looked for.

## Safe-zone guidance for captions: tested, not added — 2026-12-22

**Question (issue 1, P2):** would one sentence in the QC step (check that captions do not cover faces or hands, or sit in the bottom and right areas that app buttons usually cover) change what an agent reports? **What already exists:** `qc-master --sheet` produces an inspection sheet with the start, middle and end of every shot, and caption fitting already keeps captions inside the canvas; neither mentions platform overlays. Presets place captions at 79% (documentary) and 84% (field notes) of the height.

**Test (n=1 per cell, Claude subagents, first-turn review with the inspection result described in words; no real frames):** the same review scenario run on the current skill and on a control copy without the sentence. In a scenario that itself mentioned "Instagram Reels" and a caption "above faces and hands", both versions reported both issues. In a neutral scenario (9:16 for social media, people in the photos, caption at about 79%) both versions again reported both issues and neither called the video ready to publish; the control said its zone-safe point came from its own judgment, not from a module, and suggested an unfounded "60 to 65 percent". A no-people video for an event screen: the agent saw the check as irrelevant and skipped it, with no extra checklist.

**Decision:** the sentence was not added. It showed no measurable effect for this model family, and it would have used the last bytes of `produksi-video.md` (6,138 of 6,144). It may still help weaker or different models; that was not tested. No exact safe-area percentages are recorded because they differ between apps and change over time; check the target app. Caption position presets were not changed. Face and hand detection was not added (extra packages, uncertain results; the inspection sheet already gives a human or a vision-capable agent the frames).

**Limits:** one sample per cell, one model family, no real images, the first scenario leaked the answer, and no weaker model was tried. Reopen if another model misses either issue on a neutral scenario.

## Simple code-made audio recipe — 2026-12-22

**Gap:** ALMARC mixes the stems it is given (ducking under the voice, about −15 LUFS, QC), and `mof baru` makes only a placeholder tone as VO, so a user with no music or effects had no ready path. `shots[].sfx[].at` is validated (offset inside the shot) but nothing renders it; the mixer takes one finished `sfx` stem.

**Change (no CLI, schema or dependency):** `docs/audio-sederhana.md` documents three FFmpeg-only effects (click, whoosh, ding), placing them at video times with `adelay` and `amix` into one `sfx` stem, a standard-library Python script (`examples/audio/musik-latar.py`: chord pad, bass, kick, hat; `--detik` cuts it to the video length with a fade) and how to wire the stems in (`audio_mode` must be `mix`; stems may not be longer than the video; log them in `rights.json` as code-made). One pointer sentence in step 4 of `produksi-video.md`. `tests/test_audio_resep.py` runs the documented FFmpeg commands exactly as written in the document, the script (exact length, deterministic, refuses to overwrite, rejects out-of-range values) and a `compose` with voice, music and effects (stems vo/music/sfx, music ducked, about −15 LUFS).

**Verification:** end to end on Windows 10, Python 3.12.10, FFmpeg 9.1 with the placeholder VO: music and effects mixed, -15.12 LUFS reported by the final pass, QC no errors (a freeze warning on still images, as expected). The sound itself was never listened to by the author of the change; the sample files were sent to the owner to judge. Not tested: Linux, macOS, cloud sandboxes, real voice recordings.

**Behaviour check (n=1 per cell, Claude subagents, plan and reply only):** with the recipe the agent found it through the pointer and followed it; without it (control) the agent improvised a plan with hand-written stems. Both set `audio_mode` to `mix`, kept stems within the video length, logged code-made stems in `rights.json` and said the sound was not heard. So the recipe did not change those behaviours for this model family; what it adds is a tested, deterministic set of commands and a ready script instead of improvisation (the control's music plan was a description to be coded). Sound quality, taste and the effect on weaker models were not assessed.

**Deliberately not included:** Lemo-Opuscar's sample libraries, plucked-string models and TTS (large downloads, extra packages), a new `mof` command to render `sfx[]` events, and any claim that code-made music replaces licensed or generated music.
