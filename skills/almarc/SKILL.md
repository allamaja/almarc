---
name: almarc
description: Set up ALMARC in the current project and guide creative media planning, video previews, revisions, and production handoff. Use when a user shares the ALMARC URL or asks to produce media with ALMARC.
license: MIT
---

# First run

Handle setup in the user's active workspace. The user directs the creative work.

1. Look for an existing ALMARC checkout in this project (including the current directory and its almarc subdirectory). A usable toolkit contains mof-dev/mof/__main__.py, mof-dev/skill/SKILL.md and mof-dev/skill/modul/. Do not assume the installed skill directory contains its source repository. Reuse existing files without pulling over local changes.
2. When setup was requested and no toolkit is present, run `git clone --depth 1 https://github.com/allamaja/almarc.git almarc` from the workspace. Choose a fresh short directory if that name is occupied. If Git is unavailable, fetch https://github.com/allamaja/almarc/archive/refs/heads/main.zip and extract into a new workspace directory. Locate mof-dev under the extracted root. Ask where to work only if the host provides no workspace. Do not request a second confirmation for this project download.
3. Read mof-dev/skill/SKILL.md from the checkout. Its module paths are relative to mof-dev/skill; toolkit commands run with mof-dev as the working directory. Check an available Python interpreter (python, python3 or py -3; minimum 3.9). Run `python -B -m mof lingkungan` and `python -B -m mof doctor --task video` using that interpreter. Inspect the reported backend and missing tools before promising a render. Use the installed tools. Explain any additional runtime download, destination, purpose and applicable terms and ask before installing it. Keep optional tooling project-scoped where possible. Reading this skill requires no permanent installation.
4. Use the brief or ask for the message and audience. Follow the appropriate production module. Keep generated projects and outputs in a fresh sibling workspace directory outside the checkout. With a backend available, validate the project and show a representative creative preview using supplied or original assets and a suitable production method, then invite one creative revision.
5. Without execution, use the repository reader to open mof-dev/skill/SKILL.md and its modul/tanpa-eksekusi.md. Prepare a brief, shot plan and editor handoff. If the repository is inaccessible, explain that limitation and ask for the skill text or offer general creative consultation. Offer a manual ZIP only when the agent cannot fetch files and the user wants to continue locally.
