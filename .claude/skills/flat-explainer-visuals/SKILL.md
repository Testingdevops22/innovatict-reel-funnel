---
name: flat-explainer-visuals
description: Design the flat-2D vector look for a Hinglish explainer reel: brand palette, cover/title card, consistent cartoon cast, scene stills and the evolving diagram, from a beats.json. Use for 'make the visuals/storyboard/thumbnail for this reel script'.
---

# Flat Explainer Visuals

Turns `beats.json` from `desi-analogy-script` into the picture layer: a cover, a fixed cast, one still per beat, and the overlay elements that `explainer-reel-assembly` animates. Style reverse-engineered from @bytesize_gyaan (flat vector, thick outlines, cream background), rebuilt with **InnovaticT's own** characters and brand.

## Two production routes (ask once if unclear; default A)

**A. Code-built (closest to the original, free, fully editable).** Characters and props are generated once as flat stills, then all motion, diagrams, pills, counters and captions are drawn in code (Remotion / HyperFrames) by `explainer-reel-assembly`. Rebuilding a video = changing `beats.json`.

**B. AI image → image-to-video.** Each beat's still is animated by a video model (Kling / Seedance via Higgsfield or vidIQ). Faster for rich scenes, but costs credits per clip and text inside the clip is unreliable. Keep all text in the code overlay layer either way.

## Step 1: Lock the brand style (once, reuse forever)
Save `style.json` next to the project. Default:
```json
{
  "bg": "#F6EEDF", "pattern": "faint diamond tiles, 6% opacity navy",
  "ink": "#1E2A4A", "accent": "#E2472F", "label": "#F5C342",
  "diagram": "#2E5FA8", "money": "#2E9E6B", "white": "#FFFFFF",
  "title_font": "Poppins ExtraBold", "body_font": "Poppins SemiBold",
  "outline_px": 6
}
```
Priyanshu can swap in InnovaticT colours; keep the contrast pattern (dark ink, one hot accent, one badge colour, cream base).

## Step 2: Cast sheet (consistency is everything)
Generate **one** character sheet per recurring character, then pass it as a reference image to every later scene. Prompt template (Nano Banana Pro / Higgsfield / vidIQ image):

> Flat 2D vector cartoon character sheet, [character: e.g. young Indian IT admin, short black hair, light blue shirt, lanyard ID card], front view, three-quarter view, side view, and 4 expressions (happy, shocked, tired, proud). Thick dark navy outlines (#1E2A4A), flat fills, no gradients, no shading except one flat shadow tone, simple rounded shapes, plain cream background #F6EEDF. Clean vector illustration style for an educational explainer. No text.

Keep 2–4 characters max: protagonist + 1–3 side characters for the world (guard, customer, mummy, manager). Original designs only; never recreate another creator's mascot.

## Step 3: Scene stills (one per beat)
For each beat in `beats.json`, write a prompt from `scene` and generate with the cast sheet as reference:

> Flat 2D vector explainer illustration, 9:16 vertical, [scene description], featuring [character] from the reference sheet. Cream background #F6EEDF, thick navy outlines, flat colours from palette navy #1E2A4A, red-orange #E2472F, yellow #F5C342, blue #2E5FA8, green #2E9E6B. Leave the top 25% and bottom 20% of the frame clear for titles and captions. No text, no letters, no logos.

Rules:
- **No text in generated images.** All words (labels, prices, diagram boxes, captions) are added in code so they're sharp and correct.
- Same world, same camera height: consecutive beats should feel like one place growing (more people, more stalls, bigger building).
- Generate the **wide establishing shot** first; later beats crop or extend it.
- For background-only plates, also export a transparent PNG of each character/prop (remove background) so code can move them.
- Write each file path back into `beats.json` → `image`.

Cost: ask before generating; ~10–14 images per reel. Quote the total from the image tool first.

## Step 4: Overlay elements (made in code, specified here)
Write `overlays.md` listing per beat:
- **Concept pill**: yellow rounded pill, navy bold text, pops in at the moment the term is spoken.
- **Money pill**: green pill "₹12,000" + running "Total ₹…" top-right.
- **Counter**: big navy numerals ticking from → to, with suffix.
- **Evolving diagram**: blueprint panel (blue #2E5FA8, white 2px grid, white boxes and arrows) in a tablet frame; one new box per rung, drawn with a line-draw animation.
- **Level HUD** (Levels format): "LEVEL 2" navy badge top-left + progress bar.

## Step 5: Cover / title card (frame 0 and thumbnail)
Layout 1080×1920:
- Top third: 2-line title. Line 1 navy, line 2 red-orange, ~110–130 px, ExtraBold, left-aligned or centred, max 3 + 4 words. Often ends with "?".
- Middle: the hero illustration (the world at its starting point, or its most surprising moment).
- Background: cream + faint diamond pattern.
- No face, no clutter, no channel name on the cover.
Render it as the first 0.5 s of the video **and** export `cover.png` for the Instagram cover.

## Output
`style.json`, `cast/*.png`, `scenes/bXX.png` (+ cut-outs), `cover.png`, `overlays.md`, updated `beats.json`. Send Priyanshu the cover and a contact sheet of the scenes for approval before assembly.
