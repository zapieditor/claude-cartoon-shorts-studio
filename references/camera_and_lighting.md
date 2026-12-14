# Camera Grammar, Lighting & Safe Zones

## 1. Continuous 3D Camera Motion
- The camera should be moving on **75%+ of all frames** (gentle push-ins, tracking pans, orbit reveals, or quick whip zooms on punchlines).
- Inside the same set, **move the camera** to the next subject instead of hard-cutting.
- Keep roll (`Dutch tilt`) subtle (`≤ 15°`) and reserve it strictly for shock/chaos beats.

## 2. Painted 3D Lighting
- Warm directional key light casting soft contact shadows + cool hemisphere/sky fill light + gentle atmospheric distance fog.
- Use `THREE.ACESFilmicToneMapping` with balanced exposure (`1.0–1.15`).
- Night scenes must be **deep vibrant moonlight blue** with warm practical lanterns/headlights — never pitch black.

## 3. Aspect-Aware Caption Safe Zones (`9:16` `1080×1920`)
- Keep burned-in word-by-word captions centered horizontally in the **lower-middle safe band** (`y = 68%–78%` of frame height) with at least `120px` right margin (clears YouTube Shorts / Reels like/comment buttons) and `340px` bottom margin (clears channel title & description overlay).
