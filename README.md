# claude-cartoon-shorts-studio

A **100% free, open-source Claude Code skill** for building viral 3D cartoon Shorts (**flat expressive 2D characters inside painted 3D Three.js worlds**) from a blank folder to a finished 1080p MP4 — with **automatic free neural voiceover (`edge-tts`)**, **millisecond word-level timestamps**, **procedural SFX (`-14 LUFS`)**, and **automated headless-Chrome visual QA**.

No Blender. No After Effects. No paid AI video generator. **No manual voiceover recording required.**

---

## Why This Kit Is Different
| Feature | Manual / Older Kits | `claude-cartoon-shorts-studio` |
|---|---|---|
| **Voiceover** | Record your own voice manually | **Automatic free neural TTS (`edge-tts`)** — 6 curated voices, zero API keys |
| **Word-Level Sync** | Run Whisper separately | **Native millisecond `WordBoundary` `timings.json`** generated in ~3s |
| **Sound Effects & Mix** | Hunt & cut SFX manually | **Procedural SFX + `-14 LUFS` FFmpeg master** synced to beat timestamps |
| **Visual QA** | Manual scrubbing | **Automated headless-Chrome beat QA** (`qa/pass1` vs `qa/pass2` PASS/FAIL checks) |
| **3D Engine** | Heavy video-editor timelines | **Deterministic Three.js WebGL `DirectorTimeline`** (`1080×1920`, `1920×1080`, or `1080×1080`) |

---

## Requirements (All Free)
- **Claude Code** CLI (`claude`)
- **Node.js 18+** & `npm`
- **Python 3.10+** with **`edge-tts`** (`pip3 install edge-tts`)
- **FFmpeg** on your `PATH`
- **Google Chrome** or **Chromium**

---

## Install & Run in 3 Steps

### Step 1 — Install the Skill in Claude Code
Clone this repo into your Claude Code skills folder:

**macOS / Linux:**
```bash
mkdir -p ~/.claude/skills
git clone https://github.com/zapieditor/claude-cartoon-shorts-studio.git ~/.claude/skills/claude-cartoon-shorts-studio
```

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
git clone https://github.com/zapieditor/claude-cartoon-shorts-studio.git "$HOME\.claude\skills\claude-cartoon-shorts-studio"
```

### Step 2 — Create a Working Project Folder & Install Dependencies (Once)
```bash
cp -R ~/.claude/skills/claude-cartoon-shorts-studio ~/my-cartoon-shorts
cd ~/my-cartoon-shorts
npm install
pip3 install edge-tts
```

### Step 3 — Launch Claude Code & Generate Your First Short
```bash
claude
```
Then simply type:
> **`Use the claude-cartoon-shorts-studio skill to build a viral 9:16 3D cartoon Short from scratch.`**

Claude will:
1. Check your environment (`Node`, `Python`, `edge-tts`, `FFmpeg`, `Chrome`).
2. Pitch **5 viral 45–60s topic ideas** (or accept your custom script) and confirm aspect ratio (`9:16`, `16:9`, or `1:1`) + voice (`christopher`, `andrew`, `guy`, `jenny`, `aria`, `brian`).
3. Generate the **free `edge-tts` neural voiceover + millisecond `timings.json`** automatically.
4. Synthesize and mix **procedural SFX to `-14 LUFS`**.
5. Build the **modular Three.js 3D world + expressive 2D character rig + word-by-word captions**.
6. Run **automated headless-Chrome visual QA** (`PASS / FAIL` checks + beat screenshots), fix any glitches, render the final **1080p H.264/AAC MP4**, and open it automatically!

---

## Folder Structure
```text
claude-cartoon-shorts-studio/
├── SKILL.md                      # Master staged Claude Code skill instructions
├── references/
│   ├── script_formula.md         # Viral hook-and-payoff script & word-locked beat rules
│   ├── character_and_acting.md   # 2D card rig in 3D space, 3-beat gestures, idle motion
│   ├── camera_and_lighting.md    # Continuous 3D camera grammar, painted lighting, safe zones
│   └── qa_rules.md               # Numbered pass/fail QA checklist (every note becomes a rule)
├── scripts/
│   ├── generate_voice.py         # Free edge-tts neural voiceover + WordBoundary timings.json
│   ├── mix_audio.py              # Procedural SFX (whoosh/pop/impact/bed) + -14 LUFS master
│   ├── qa_check.mjs              # Headless-Chrome WebGL beat capture & PASS/FAIL checker
│   └── render_short.mjs          # Deterministic 30fps WebGL -> FFmpeg 1080p MP4 renderer
├── package.json
├── LICENSE                       # MIT License
└── README.md
```

---

## License
MIT License — free to use, modify, and build unlimited Shorts.
