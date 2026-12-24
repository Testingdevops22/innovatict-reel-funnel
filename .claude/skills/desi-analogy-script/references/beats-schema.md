# beats.json schema

Shared by desi-analogy-script (writes it), flat-explainer-visuals (adds `scene`/`image`) and explainer-reel-assembly (reads timing and captions).

```json
{
  "title": ["Entra ID", "asal mein kya hai?"],
  "brand": "InnovaticT",
  "world": "Society gate",
  "fps": 30,
  "caption_style": "banner",
  "beats": [
    {
      "id": "b01",
      "role": "hook",
      "start": 0.0,
      "end": 4.0,
      "line": "Tum ek badi society ke secretary ho.",
      "highlight": ["secretary"],
      "label": null,
      "numbers": null,
      "diagram_add": null,
      "scene": "Wide shot of a society gate, protagonist with a register",
      "sfx": ["whoosh"],
      "image": null
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `role` | hook, rung, payoff, cta |
| `start`/`end` | seconds; estimates until the voiceover is made, then replaced by real timings |
| `line` | exact spoken text |
| `highlight` | words to colour red in captions (usually 1) |
| `label` | concept pill text, e.g. "Conditional Access" |
| `numbers` | `{"pill": "₹12,000", "total": "₹41,110", "counter": {"from": 50, "to": 500000, "suffix": " users"}}` |
| `diagram_add` | box/arrow added to the evolving diagram, e.g. `{"box": "MFA", "after": "Login"}` |
| `scene` | one-line visual description for flat-explainer-visuals |
| `sfx` | pop, ding, flip, scribble, whoosh, tick, levelup, buzz |
| `image` | path to the scene still, filled in by flat-explainer-visuals |

`caption_style`: `banner` (white banner, red keyword) or `stroke` (white + yellow keyword, black outline).
