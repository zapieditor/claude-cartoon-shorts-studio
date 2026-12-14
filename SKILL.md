---
name: claude-cartoon-shorts-studio
description: Build viral 45–60s 3D cartoon Shorts (flat expressive 2D characters inside painted 3D Three.js worlds) from a blank folder to a finished 1080p MP4 with automatic free edge-tts neural voiceover, millisecond word-level timestamps, procedural SFX (-14 LUFS), word-by-word captions, and automated headless-Chrome visual QA. Use whenever the user asks to create a cartoon Short, 3D stickman animation, Rick's Clips–style video, or invokes claude-cartoon-shorts-studio.
---

# Claude Cartoon Shorts Studio (Three.js + Free `edge-tts` + Auto QA)

Build complete, broadcast-ready **3D cartoon Shorts** (flat ink-outlined 2D expressive characters inside richly lit 3D Three.js worlds) completely in code — with **automatic free neural voiceover (`edge-tts`)**, **word-locked gags & captions (`timings.json`)**, **procedural SFX (`-14 LUFS`)**, and **automated headless-Chrome visual QA**.

## Core Working Rules
1. **Work in the user's project directory**, creating each Short inside `shorts/<slug>/` (never edit files inside `~/.claude/skills/`).
2. **Never ask the user to record their own voice** unless they explicitly offer a custom audio file — always generate the free neural voiceover + millisecond `WordBoundary` `timings.json` automatically via `scripts/generate_voice.py` (`edge-tts`).
3. **Every visual gag is tied to a spoken word** in `timings.json`, never a hardcoded guess — if the script or voice changes, every cut, pose, camera whip, and caption re-syncs automatically.
4. **Never say "done" without running `scripts/qa_check.mjs`** and visually inspecting the captured beat screenshots (`qa/pass1/` → fix issues → `qa/pass2/`).
5. **Every user note becomes a permanent numbered rule** in `shorts/<slug>/RULES.md` and is verified before final render.

---

## Staged Production Pipeline

### Stage 0 — Environment & Dependency Audit
Verify all 5 free local runtimes before building anything:
- `node -v` (v18+) & `npm -v`
- `python3 --version`
- `python3 -c "import edge_tts; print('edge-tts OK')"` (if missing, run `pip3 install --user edge-tts`)
- `ffmpeg -version`
- System Google Chrome / Chromium binary

Print a concise 5-line **Readiness Checklist** (`✅ Ready` / `❌ Missing`).

---

### Stage 1 — Aspect Ratio, Voice & Topic Pitch (STOP & Wait for Approval)
Before writing any scene code, ask the user to confirm:
1. **Aspect Ratio:**
   - **Vertical `9:16` (`1080×1920`)** *(Default — YouTube Shorts / Reels / TikTok)*
   - **Horizontal `16:9` (`1920×1080`)** *(YouTube widescreen)*
   - **Square `1:1` (`1080×1080`)** *(Instagram / LinkedIn / X)*
2. **Free Neural Voice (`edge-tts`):**
   - `christopher` *(Default — crisp viral storyteller)*, `andrew`, `guy`, `jenny`, `aria`, or `brian`
3. **Topic or Custom Script:**
   - Pitch **5 viral 45–60s topic ideas** following `references/script_formula.md` (weird real engineering, hidden loopholes, or counterintuitive physics). For each idea give: **Title**, **1-Line Cold-Open Hook**, and **Visual Payoff**.
   - Invite the user to **pick 1–5 OR paste their own custom script**.

**STOP and wait for the user's reply.**

---

### Stage 2 — Word-Locked Script, Free `edge-tts` Voiceover & Procedural SFX
Once confirmed:
1. Write a tight **120–160 word (45–60s)** script in `shorts/<slug>/script.txt` broken into **2–4s visual beats** (`shorts/<slug>/production_sheet.md`), tying every visual gag to a specific spoken word.
2. Generate the **free neural voiceover + millisecond `WordBoundary` timestamps**:
   ```bash
   python3 scripts/generate_voice.py \
     --text shorts/<slug>/script.txt \
     --voice christopher \
     --rate "+6%" \
     --out-audio shorts/<slug>/audio/voice_raw.mp3 \
     --out-json shorts/<slug>/audio/timings.json
   ```
3. Build a concise beat-synced SFX cue list (`shorts/<slug>/audio/sfx_cues.json`) and render the **`-14 LUFS` mastered audio track**:
   ```bash
   python3 scripts/mix_audio.py \
     --voice shorts/<slug>/audio/voice_raw.mp3 \
     --cues shorts/<slug>/audio/sfx_cues.json \
     --out shorts/<slug>/audio/master_audio.m4a
   ```

---

### Stage 3 — Modular Three.js 3D World + 2D Card Character Rig Build
Follow `references/character_and_acting.md` and `references/camera_and_lighting.md` to build `shorts/<slug>/index.html` + `shorts/<slug>/main.js` (Vite + Three.js):
- **2D Ink-Outlined Card Characters in 3D Space:** Face always oriented toward camera; sliding 3/4 turn features; thick crisp ink outlines; 3-beat gestures (**anticipation → strike → settle**); continuous breathing/blinking/swaying (**never freeze >12 frames**).
- **Painted 3D World & Real Lighting:** Directional warm key light + cool sky fill + grounded contact shadows + atmospheric fog + ACES Filmic tone mapping. Never flat black night — use deep rich moonlight blue.
- **Continuous Camera Grammar:** Camera moves on 75%+ of frames (slow push-ins, whip zooms, Dutch tilts on shock beats, orbit reveals), never jarring teleport cuts inside the same set.
- **Deterministic `window.setTime(t)` API:** Drives the entire `DirectorTimeline` deterministically from `timings.json` (verified for forward and reverse seeking), including crisp **word-by-word safe-zone captions** (staying clear of Shorts right-side buttons & bottom description overlay).

---

### Stage 4 — Automated Headless-Chrome Visual QA (Before vs. After)
Run the automated QA harness at exact target resolution (`1080×1920`, `1920×1080`, or `1080×1080`):
```bash
node scripts/qa_check.mjs \
  --url http://localhost:5173/shorts/<slug>/index.html \
  --timings shorts/<slug>/audio/timings.json \
  --width 1080 --height 1920 \
  --out shorts/<slug>/qa/pass1
```
- Verify **0 console/WebGL errors**, **white-blowout < 35%**, grounded characters (no floating feet or limb clipping), readable expressions, and safe-zone caption clearance.
- Visually inspect every captured beat PNG in `qa/pass1/`.
- Fix every issue found, log permanent rules in `shorts/<slug>/RULES.md`, and re-run into `shorts/<slug>/qa/pass2/` until every single check reports **PASS**.

---

### Stage 5 — Final 1080p MP4 Render & Auto-Open
Render the deterministic **30fps H.264 + AAC (`-14 LUFS`, `-movflags +faststart`)** MP4:
```bash
node scripts/render_short.mjs \
  --url http://localhost:5173/shorts/<slug>/index.html \
  --audio shorts/<slug>/audio/master_audio.m4a \
  --width 1080 --height 1920 --fps 30 \
  --out shorts/<slug>/out/<slug>_final.mp4
```
- Verify streams with `ffprobe` (`exact resolution`, `30fps`, `v:0 == a:0`).
- Automatically open/reveal the finished MP4 on the user's machine and summarize what passed QA.
