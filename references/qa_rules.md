# Automated Visual QA Pass/Fail Rules

1. **Zero Runtime / WebGL Errors:** `0` console errors, `0` uncaught page exceptions, `0` missing textures.
2. **No Blown-Out White Frames:** Fewer than `35%` of pixels may exceed near-white luminance (`RGB > 245`).
3. **No Pitch-Black Dead Frames:** Mean frame brightness must stay above `18/255` (except intentional 0.15s beat flashes).
4. **Grounded Characters:** Feet must sit on the ground plane — never floating or sunk into the floor.
5. **Visual Variety Every 2.5s:** Consecutive beat screenshots must look clearly distinct (camera framing, pose, or prop change).
6. **Caption Safe-Zone Clearance:** Zero text clipping at edges and zero overlap with Shorts UI bottom/right margins.
7. **Deterministic Seeking:** `window.setTime(t)` must render identical frames whether seeking forward or backward.
8. **Permanent Rule Loop:** Any flaw caught by the user or reviewer is appended to `shorts/<slug>/RULES.md` and re-checked in `qa/pass2/`.
