# ALMARC

**Experimental — Early Pilot**

**Adaptive Layer for Media Agents, Research & Creation**

An AI-agnostic framework for creative media planning, production, and quality control.

A communications team may know its audience and message before it has a storyboard, a motion designer or a working video toolchain. ALMARC helps an AI agent turn that brief into creative choices, coordinate production tools, show a preview and carry a revision through to delivery. The user decides the direction, approves installations and reviews the result. A renderer handles one stage of that process.

## What is ALMARC?

ALMARC is a framework that helps the AI you already use become a media production partner. It is not a standalone video editor, and you do not need to learn a new interface. Its skill teaches the AI how to work; its toolkit provides production utilities; its rendering backends create the video.

## Which AI should I use?

Start with the AI you already have. You do not need to use a particular model or install a new app just to try ALMARC.

| Where you use AI | Recommendation | What to expect |
|---|---|---|
| Codex, Claude Code, Antigravity, or Gemini CLI | Recommended for a first full production test | Agents with files and command access can prepare the toolkit and try rendering if the required tools are available. |
| ChatGPT or Claude in a browser/cloud workspace with code execution | Worth trying, especially if you prefer working in the browser | The agent can potentially set up and render in its own cloud environment; available tools, permissions, and limits vary. |
| Gemini in a browser or another chat-only AI | Useful for research, scripts, creative direction and storyboards | It may prepare a production handoff; rendering depends on whether the session actually has the required execution tools. |

A browser is not automatically limited to chat, and a coding agent does not automatically have every rendering tool. Ask the AI to check its own environment first. For video rendering ALMARC needs a usable Python and FFmpeg/FFprobe environment; Remotion is optional and has additional requirements.

The framework supports three practical paths: **creative planning only**, **cloud production where tools permit**, and **full production in an execution-capable workspace**. These are usage paths, not certified platform compatibility. The early pilot has not yet established end-to-end compatibility across all of the named AI products or cloud environments.

## Start with one message

Paste this into your AI agent. You can add your audience or creative brief in the same message, in any language.

> Gunakan https://github.com/allamaja/almarc untuk membantuku membuat video. Baca panduan agennya dan gunakan alat di lingkungan AI ini dulu. Tanyakan ide dan audiensku, lalu buat preview kreatif pertama. Jika unduh repo gagal, minta aku unggah ZIP ke sesi ini bila didukung. Jangan meminta instalasi di komputerku atau tes teknis panjang kecuali aku memilihnya. Minta izin sebelum memasang alat tambahan. Jika tidak bisa render, bantu konsep atau serah terima.

The agent handles setup in the current workspace. A cloud download failure is not a reason to install a toolchain on the user’s laptop. Reuse existing tools and try a creative preview rather than a full backend audit. You choose the audience, story and revisions. An agent with file and command access should follow the [first-run instructions](skills/almarc/SKILL.md), fetch or reuse the repository, check local tools, and show a preview. A read-only agent can prepare a [production handoff](mof-dev/skill/modul/tanpa-eksekusi.md).

### Optional native discovery

For repeated use, a project may register the small skill in [skills/almarc](skills/almarc/SKILL.md). Its frontmatter name matches its directory as required by the [Agent Skills specification](https://agentskills.io/specification). The entry retrieves the full toolkit into the working project when needed. The production modules stay with their Python runtime in the same checkout.

Codex uses a project skill under .agents/skills/almarc and Claude Code supports .claude/skills/almarc. With permission to use the optional Skills CLI, run the following from the target project to select the skill and agent explicitly (replace codex with claude-code for that target):

```sh
npx skills add allamaja/almarc --skill almarc --agent codex
```

Reading the repository directly needs neither Node nor registration. Project registration writes files locally. Ask before downloading the CLI, installing runtimes or registering a skill outside the project. Other agents can follow the first-run instructions directly; host discovery and execution vary. See [Codex skills](https://developers.openai.com/codex/skills/), [Claude Code skills](https://code.claude.com/docs/en/skills) and the [Skills CLI](https://github.com/vercel-labs/skills).

### Manual fallback

If the agent cannot fetch the repository, [download the ZIP](https://github.com/allamaja/almarc/archive/refs/heads/main.zip) and upload it to the current AI session if file upload and execution are supported. Ask the agent to extract and reuse it there. If that path is not available, continue with planning/handoff or explicitly choose a local coding agent: extract to a short path and open the project there. Git and permanent skill registration are not required for a ZIP checkout. Use the same prompt. See the [Indonesian guide](PETUNJUK-REKAN.md) and [pilot worksheet](LEMBAR-CATATAN-PILOT.md).

## How the pieces fit

The **skill** guides the conversation about audience, purpose, narrative, brand, assets and approvals. The **Python toolkit** validates timelines, checks masters, mixes audio, packages projects and verifies recovery. **Interchangeable rendering backends** turn a project and brand profile into pictures. FFmpeg supports footage and photos. The optional Remotion backend supports photo compositions with camera drift and text fades. Both use the shared delivery path. See the [backend contract](mof-dev/docs/backend-contract.md) and [toolkit guide](mof-dev/README.md).

You can compare visual directions, produce portrait or landscape output, mix VO with ambience, effects and optional music, preview a frame range and recover a project for another editor. Brand choices and approval of the final piece stay with the user. For a first experiment, try the same message with a documentary direction and a poster direction. Ask which shot best communicates the action.

If a shot calls for a different production method, consult the relevant entry in the [production capability registry](mof-dev/docs/production-capabilities.md).

## Environment and evidence

The toolkit specifies Python 3.9+. Video production needs FFmpeg and FFprobe on PATH. Remotion also requires Node and separate packages; check the terms for the versions you install. Third-party tools, browsers, fonts and media are supplied separately. See the [component notice](mof-dev/NOTICE.md).

Sprint 11 was audited on Windows 10, Python 3.12.10, FFmpeg 9.1, Node 24.15.0 and Remotion 4.0.548. With Remotion available, 76 tests passed. In the clean extraction, 74 passed and two Remotion tests skipped. Both backends passed the tested contract. Each reproduced its own revised master after recovery. The Remotion output differed visually from the historical reference; its decoded audio matched.

One user reported that Gemini Task ran the toolkit in a Linux cloud environment with Python and FFmpeg. They preferred a custom 2D animation to the built-in placeholder preview. This is one production observation. Broader Linux coverage and macOS remain unverified. Earlier agent trials and one independent technical handoff cover limited environments. Read-only agents, artistic quality and usability for beginners still need systematic evaluation. Remotion currently accepts photos at integer frame rates. Review captions, audio and pacing on the intended device. Human-annotated accuracy for Indonesian word alignment is unmeasured. This pilot carries no production-readiness claim.

## Share feedback

Open **Issues → New issue** and choose a bug, environment, production experience, feature request or creative limitation report. Record time to first preview, where you needed help, what you revised and whether the result served its audience. Fictional examples and short redacted descriptions are sufficient. Keep credentials, local account paths, confidential briefs, identifying details and private media out of public issues.

MOF (Media Operating Framework) is the architectural name retained in the toolkit. Commands still use the Python module mof. See the [pilot baseline and decisions](BASELINE.md), [contribution guide](CONTRIBUTING.md) and [MIT license for original project materials](LICENSE).
