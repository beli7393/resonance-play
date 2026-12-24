# Resonance story art credits (24 December 2026)

The image tool was not available when this set was made (busy, then limit reached). These five scenes are original vector illustrations built for Resonance by `live/qa/make-story-art-2026-12-24.py` from the site palette (night blues, cyan engine light, warm cabin amber), the Resonance card symbols and the existing station and Vault motifs. No text, letters, logos or price claims are drawn in any image. Existing card art (`card-crew`, `card-signal-drum`, `card-echo-chamber`, `card-phase-tuner`, `pack-*`) is unchanged and is reused in the card fans and card sheets.

All files are WebP, in `public/art/`. Each full scene is 1600 x 900 and each small copy is 800 x 450. Every file is under 250 KB.

| File | Size (bytes) | Size (px) | Art brief / prompt |
| --- | ---: | --- | --- |
| `story-deep-sky.webp` | 31,796 | 1600 x 900 | Wide scene of the Deep Sky: indigo nebula, ringed moon, a pale cyan and violet dissonance wave sweeping toward the small silhouette of First Signal, one warm amber beacon. |
| `story-deep-sky-800.webp` | 12,782 | 800 x 450 | Small copy of the Deep Sky scene for story strips and the demo board backdrop. |
| `story-first-signal.webp` | 44,270 | 1600 x 900 | Wide exterior of First Signal station: ring habitat, antenna spires, solar panels, cyan engine glow and warm amber cabin windows, with a planet limb and nebula behind. |
| `story-first-signal-800.webp` | 18,400 | 800 x 450 | Small copy of the First Signal scene for story strips, the shops hero and the demo hero card faces. |
| `story-crew.webp` | 31,318 | 1600 x 900 | Wide interior of the warm amber cabin of First Signal: three crew members in navy utility suits at a curved console, cyan holographic tuning dial, a round viewport onto the nebula, and a brass tuning key on the desk. |
| `story-crew-800.webp` | 13,390 | 800 x 450 | Small copy of the crew scene for the story strip and the play.html opening story panel. |
| `story-vault.webp` | 48,314 | 1600 x 900 | Wide interior of the Vault core: a massive circular vault door with concentric cyan and gold resonance rings, warm wall sconces, a control rail and three small crew silhouettes. |
| `story-vault-800.webp` | 20,328 | 800 x 450 | Small copy of the Vault scene for the story strip. |
| `story-line-held.webp` | 33,840 | 1600 x 900 | Wide end scene: three crew silhouettes at the warm-lit observation window of First Signal, watching the station hold a calm cyan ring as the wave breaks into violet mist. |
| `story-line-held-800.webp` | 14,458 | 800 x 450 | Small copy of the end scene for the play.html end screen image. |

## Where each image sits

- `index.html`: `story-deep-sky` (wide hero background), four story strip beats (`story-deep-sky-800`, `story-first-signal-800`, `story-crew-800`, `story-vault-800`).
- `shops.html`: `story-first-signal` (wide hero background), the same four story strip beats.
- `play.html`: `story-crew-800` (opening story panel before turn one), `story-deep-sky-800` (quiet backdrop behind the demo board), `story-line-held-800` (end screen image in the result panel), `story-first-signal-800` (low-opacity layer on the hero card faces under a white veil).
- `sw.js` demo cache `resonance-offline-v12` holds the three images the demo uses: `story-crew-800.webp`, `story-deep-sky-800.webp`, `story-line-held-800.webp`.

## Rebuild

```
python3 live/qa/make-story-art-2026-12-24.py
```

Source prompts for a future image-tool pass (same look across all five: painterly sci-fi, night blues, cyan engine light, warm cabin amber, no baked text):

1. Deep Sky: wide cinematic painterly sci-fi landscape, vast indigo nebula, ringed moon, pale cyan and violet wave sweeping across the void, small station silhouette with one warm amber beacon.
2. First Signal: wide exterior of a ring-shaped deep-space listening station, antenna spires, solar panels, cyan engine glow, warm amber cabin windows, planet limb, night-blue nebula.
3. Crew at work: warm amber cabin interior, three crew in navy utility suits at a curved console, cyan holographic tuning dial, round viewport onto the nebula, brass tuning key.
4. Vault: high chamber with a massive circular vault door, concentric cyan and gold resonance rings, warm sconces, small crew silhouettes at a control rail.
5. Line held: three crew silhouettes at a warm-lit observation window, station holding a calm cyan ring while the wave breaks into violet mist.
