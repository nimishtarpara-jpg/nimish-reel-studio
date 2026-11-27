# Nimish Reel Studio

A local-first, open-source Instagram Reels / YouTube Shorts production studio. It is designed for modest Windows PCs and renders with Pillow + FFmpeg instead of requiring a GPU video-generation model.

> **Current status: starter MVP.** It can render branded vertical motion-graphic videos from a local content queue. Neural TTS, RSS topic discovery, stock-footage retrieval and social publishing are pluggable modules planned for subsequent milestones. It does not yet auto-publish or generate cinematic text-to-video scenes.

## Design goals

- No subscription, paid API, or generation credits required for local rendering.
- Windows 10/11, Python 3.11+, FFmpeg.
- 9:16 vertical MP4, navy/cyan/purple brand theme, editable typography.
- One queued topic per scheduled run; duplicate-topic guard and run log.
- Human approval before any social publishing.
- Model files are downloaded from Hugging Face only when a selected local model is configured; model licences are checked separately.
- GitHub stores code, tests, release builds and the project roadmap. Composio is an optional integration/orchestration layer, not a runtime dependency.

## Current computer profile

The initial target is a Windows laptop with an Intel i5-4200U, 8 GB RAM and Intel integrated graphics. Consequently, the default renderer is procedural motion graphics. Do not install SDXL, FLUX, Wan, LTX-Video or large local LLMs on this machine.

## Quick start (Windows PowerShell)

```powershell
cd nimish-reel-studio
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python -m reel_studio.cli doctor
python -m reel_studio.cli generate-next
```

The rendered MP4 is saved under `output/`. Start the local dashboard with:

```powershell
python -m reel_studio.web
```

Then open http://127.0.0.1:8765.

## Content queue

Edit `content/queue.json`. Add topics and scripts in advance. The daily runner processes the next item with `status: "pending"`; successful items are marked `rendered` and never reused. A script can include `voiceover_path` pointing to a local WAV/MP3 file. Without narration, the MVP renders a visual-only clip and clearly logs that narration is missing.

## Daily schedule

After testing a manual render, use:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install_daily_task.ps1
```

This creates a Windows Task Scheduler job for 8:00 AM local time. It runs `generate-next` once per day. It does **not** publish anything.

To remove it:

```powershell
Unregister-ScheduledTask -TaskName "NimishReelStudioDaily" -Confirm:$false
```

## Planned integrations

| Integration | Purpose | Local/cloud behaviour |
|---|---|---|
| GitHub | Source, issues, PRs, CI and releases | Cloud source-control service; app runs locally |
| Hugging Face Hub | Optional model metadata and one-time model downloads | Models execute locally; check each model licence |
| Composio | Optional connection/orchestration for GitHub, Hugging Face and publisher actions | Requires authenticated app connections; not required for rendering |
| Mithi TTS | Candidate local Hindi/Gujarati neural voice backend | Adapter is not enabled until the installed package's exact CLI/API is verified |
| FFmpeg | Render, mux audio, scale and encode | Fully local |
| Pexels/Pixabay | Optional stock B-roll | Free API access, internet required; observe each provider's terms and attribution |
| WoopSocial / Meta API | Optional Instagram publishing | Separate publishing integration; review and explicit approval required |

## Roadmap

1. MVP renderer + queue + duplicate guard + Windows scheduler.
2. Verified Mithi local Hindi/Gujarati TTS adapter and voice preview.
3. RSS-based topic discovery and local script drafting (with factual source links).
4. Optional free stock-footage retrieval with attribution records.
5. Review dashboard with approve/reject/edit controls.
6. Optional WoopSocial / official Meta publishing adapter; no unattended publishing until the user explicitly enables it.
7. GitHub Actions tests, Hugging Face model manifest, reproducible releases.

## Safety and publishing

The application never logs into Instagram using passwords, never scrapes private sessions, and never publishes automatically by default. It creates local MP4 files and leaves posting to an explicitly authorized official API or connected publisher after review.

## License

MIT. Third-party model weights, voices, fonts, stock media and music retain their own licences. This repository's MIT licence does not override them.
