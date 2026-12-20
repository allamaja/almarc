# ALMARC

**Experimental — Early Pilot**

**Adaptive Layer for Media Agents, Research & Creation**

An AI-agnostic framework for creative media planning, production, and quality control.

A communications team may know its audience and message before it has a storyboard, a motion designer or a working video toolchain. ALMARC helps an AI agent turn that brief into creative choices, coordinate production tools, show a preview and carry a revision through to delivery. The user decides the direction, approves installations and reviews the result. A renderer handles one stage of that process.

## Try a ten-second video

1. [Download the pilot ZIP](https://github.com/allamaja/almarc/archive/refs/heads/main.zip), extract it to a short local path and open the **mof-dev** folder in your AI agent. Git knowledge is optional.
2. Give the agent the prompt below. Use fictional material for your first run.
3. Watch the preview on your target device. Ask for one change, such as a shorter caption on the second shot. Keep the revised output under a new name.

> Read skill/SKILL.md and follow the modules needed for this task. Help me make a ten-second vertical video for volunteers explaining where to put used paper. Use synthetic examples. Offer two story angles and let me choose one. Check which tools are available, ask before installing anything, then show me a preview. Keep project files outside mof-dev.

| Your environment | How to start |
|---|---|
| Agent can read files and run commands | Open mof-dev. Ask it to run python -B -m mof lingkungan and explain what it can render locally. |
| Agent can only read the repository | Open the [skill](mof-dev/skill/SKILL.md) and ask for a brief, shot plan and [handoff for an editor](mof-dev/skill/modul/tanpa-eksekusi.md). Rendering needs an execution environment. |
| Tools are missing | Ask which step needs each tool, what will be downloaded and which alternatives work now. Approve installations individually. |

For an Indonesian walkthrough, open [Petunjuk rekan](PETUNJUK-REKAN.md) and the [pilot worksheet](LEMBAR-CATATAN-PILOT.md). The production skill and much of the CLI guidance are currently in Indonesian.

## How the pieces fit

The **skill** guides the conversation about audience, purpose, narrative, brand, assets and approvals. The **Python toolkit** validates timelines, checks masters, mixes audio, packages projects and verifies recovery. **Interchangeable rendering backends** turn a project and brand profile into pictures. FFmpeg supports footage and photos. The optional Remotion backend supports photo compositions with camera drift and text fades. Both use the shared delivery path. See the [backend contract](mof-dev/docs/backend-contract.md) and [toolkit guide](mof-dev/README.md).

You can compare visual directions, produce portrait or landscape output, mix VO with ambience, effects and optional music, preview a frame range and recover a project for another editor. Brand choices and approval of the final piece stay with the user. For a first experiment, try the same message with a documentary direction and a poster direction. Ask which shot best communicates the action.

## Environment and evidence

The toolkit specifies Python 3.9+. Video production needs FFmpeg and FFprobe on PATH. Remotion also requires Node and separate packages; check the terms for the versions you install. Third-party tools, browsers, fonts and media are supplied separately. See the [component notice](mof-dev/NOTICE.md).

Sprint 11 was audited on Windows 10, Python 3.12.10, FFmpeg 9.1, Node 24.15.0 and Remotion 4.0.548. With Remotion available, 76 tests passed. In the clean extraction, 74 passed and two Remotion tests skipped. Both backends passed the tested contract. Each reproduced its own revised master after recovery. The Remotion output differed visually from the historical reference; its decoded audio matched.

Linux and macOS have yet to be validated. Earlier agent trials and one independent technical handoff cover limited environments. Read-only agents, artistic quality and usability for beginners still need systematic evaluation. Remotion currently accepts photos at integer frame rates. Review captions, audio and pacing on the intended device. Human-annotated accuracy for Indonesian word alignment is unmeasured. This pilot carries no production-readiness claim.

## Share feedback

Open **Issues → New issue** and choose a bug, environment, production experience, feature request or creative limitation report. Record time to first preview, where you needed help, what you revised and whether the result served its audience. Fictional examples and short redacted descriptions are sufficient. Keep credentials, local account paths, confidential briefs, identifying details and private media out of public issues.

MOF (Media Operating Framework) is the architectural name retained in the toolkit. Commands still use the Python module mof. See the [pilot baseline and decisions](BASELINE.md), [contribution guide](CONTRIBUTING.md) and [MIT license for original project materials](LICENSE).
