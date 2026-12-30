# Itch.io devlog 24, 30 December 2026

**Status:** draft only. Not posted. The live itch.io devlog index lists 4 posts; the label and file name 24 follow the requested task number, not the itch post count. Dave posts from the mizeandmagic account on https://mizeandmagic.itch.io/resonance-free-demo.
**Job:** devlog for the v55 build that is live on itch.io: what changed for players in the browser demo. Plain English, short paragraphs, no hype and no claims about value, grade or money, and no dates.

## Title (paste into the Title field)

```text
a higher title screen and a quiet music bed
```

## Body (paste into the Body field)

```text
the browser demo on this page has a new build. here is what changed.

on a phone, the display settings used to sit in a bar under the header, and that bar pushed the title screen down. the three switches now sit behind one small chip in the header that says display. tap the chip to open it and you see reduce motion, sound and high contrast. tap it again, press escape or tap outside the box to close it. with the bar gone, the title screen starts 121 pixels higher. on a 390 x 844 phone, the title, the play button and how to play all fit on the first screen.

the demo also has a quiet music bed under its six short sounds. it is one short loop made in code, with soft chords and a bell note in each bar. it starts only after your first tap or key press. the sound switch in the display chip now mutes the music and the card sounds together. turn sound off and both stay quiet, and your choice is remembered the next time you open the page. on a computer, the display bar stays as it was.

play the demo: https://beli7393.github.io/resonance-play/play.html

no signup.
```

## Word count

- Body: 204 words. Title: 9 words. Title and body together: 213 words.
- 0 em dashes and 0 en dashes in the title and body. No price, value, grade or money words, no dates and no full game promise. Plain words, short paragraphs.

## Where the facts come from

- Live build v55 (`play.html`, 389,572 B, SHA-256 `054b3d6e629da08f2001c5c02acd2be0f9fb9a20e593810d9292d99253552025`; `sw.js` cache `resonance-offline-v55`; demo ZIP `dist/resonance-demo-v55.zip`, 629,652 B, SHA-256 `be6deba101a09249cd604d50d0a8f4cb8f1132feada0f7735f07225482a6ad98`).
- Display chip: at 640 px wide or less the 121 px Display bar is replaced by one `Display` chip in the header, 76 x 44 px at 390x844 and 360x640 and 44 x 44 px icon only at 320x700. It opens the same three switches (Reduce motion, Sound, High contrast) in a panel under the header. A second tap, Escape or a tap outside closes it. At 390x844 the hero top moves from 186 to 65 px (121 px higher) and the hero runs 65-844; the title, `Play free demo` and `First game` / `How to play` all fit on the first screen.
- Music bed: one quiet 8 s loop made in code (four 2 s bars: C, A minor, F, G; a three-note soft pad and one bell note per bar), gain 0.11 under the 0.7 master, no audio file and no download. It starts only after the first tap or key press. The Sound switch mutes the six cues and the music together, and an off choice is kept in local save across reloads. Desktop 768 and 1280 keeps the 45 px bar; framed 640x360 is unchanged.
- Source notes: `HOSTING.md` entry "Phone Display chip, quiet music bed and itch demo ZIP v55, cache v55 (30 December 2026)", the `README.md` entry of the same date and the top note in `docs/launch/itch-page.md`.

## Posting notes

- Do not post from the workspace. Title and body above are ready to paste into the itch.io devlog editor from the mizeandmagic account.
- Not posted, so there is no post link yet. After posting, add the URL to `docs/launch/itch-page.md` (devlog table) and `HOSTING.md`.
- No image is attached to this draft.
