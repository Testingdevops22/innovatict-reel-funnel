# Code build (Remotion or HyperFrames)

The reference style is flat vector motion graphics: everything that moves is a layer with simple easing. Rebuild it in code so a new reel = a new `beats.json`.

## Setup
- **Remotion** (React): `npx create-video@latest explainer-reel` → blank template. Free for individuals and small teams; companies above Remotion's size limit need a licence. Render: `npx remotion render Reel out/final.mp4`.
- **HyperFrames** (HTML/CSS, Apache-2.0, Node 22+): `claude plugin marketplace add heygen-com/hyperframes` then `claude plugin install hyperframes@hyperframes`, and follow its skill.

Composition: 1080×1920, 30 fps, duration = last beat end × 30. Load `beats.json`, `style.json`, `words.json` as static data.

## Components (build once)
| Component | Look | Motion |
|---|---|---|
| `Background` | cream `bg` + diamond tile pattern at 6% | static |
| `TitleCard` | 2 lines top-third, ink + accent, ExtraBold 110–130 px | visible 0–0.5 s, then slides up 40 px and fades as beat 1 starts |
| `Scene` | the beat's still or character cut-outs on a world plate | slow push-in 1.00→1.06 per beat; on "scale" beats zoom out 1.2→1.0 |
| `Character` | transparent PNG cut-out | bob 4 px at 2 Hz while talking; squash 0.95/1.05 on entry |
| `ConceptPill` | yellow `label` pill, navy text, 8 px navy outline | spring scale 0.6→1 (stiffness 200, damping 14) on the word that names it; holds to beat end |
| `MoneyPill` | green `money` pill, white text | pops at beat start + 0.3 s with ding |
| `RunningTotal` | navy box top-right "Total ₹…" | number counts up over 0.6 s when it changes |
| `Counter` | huge navy numerals, suffix | interpolate from→to over 1.2 s, ease-out, tick SFX every 0.1 s |
| `BlueprintTablet` | dark tablet frame, `diagram` blue screen, 2 px white grid | persists across rungs; each `diagram_add` box draws its outline (stroke-dashoffset) over 0.5 s, then the arrow, then the label fades in |
| `LevelHud` | navy badge top-left "LEVEL n" + progress bar | bar fills to n/4 on level change |
| `Captions` | from `words.json`, 2–4 words, banner or stroke style | pop scale 0.85→1 in 90 ms per chunk; keyword red |
| `EndCard` | brand card (InnovaticT logo, handle), cartoon hand presses Follow → Following ✓ | press at 0.4 s, colour swap with pop SFX |

## Timing rules (from the reference)
- New visual state every 2.5–4.5 s. If a beat is longer than 6 s, split it into two visual states (e.g. problem image, then fix image).
- The tech term pill lands on the exact word, never before.
- Scene changes: 6-frame whip pan or 8-frame scale-wipe; never fade to black.
- Keep diagram and captions in separate vertical zones: diagram 300–1000 px, scene 900–1500 px, captions above the 380 px bottom safe zone.

## Default SFX map
| Event | SFX |
|---|---|
| ConceptPill pop | soft pop |
| MoneyPill | cash register ding |
| Counter | fast ticks, end on a small chime |
| Diagram line draw | marker squeak |
| Scene change | short whoosh |
| Level up | 3-note chime |
| Error / problem moment | cartoon buzz or "boing" |
| Follow press | click + pop |

## Checking without full renders
Render stills first (`npx remotion still Reel --frame=N`) at each beat's label frame, look at them, then render the video once.
