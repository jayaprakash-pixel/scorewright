---
name: scorewright
description: Compose and produce an original film score for a video - watch and spot the video, choose a musical identity (genre, key/mode, BPM, instruments, leitmotif), write a score.json, render real instruments (FluidSynth + GeneralUser GS samples, audio-as-code synths, sound design), mix it under the narration (ducking + speech dip, bed X LU under the voice) and deliver stems, MIDI, previews and QC. Use for "score this video", "compose music for", "background music for my short", "scorewright", "make a soundtrack", "music that fits this video", or any request for original music timed to a video.
---

# Scorewright - Claude composes, the tools render

**Rule zero:** Claude makes every creative decision in `score.json` and writes the reason (`direction`, cue `why`). The script has no default style, BPM, key or progression. Never reuse the last score as a template; start from the video.

`PY` = a Python 3.10+ with `requirements.txt` installed. `SW` = `<this folder>/scripts/scorewright.py`.
Before the first render on a machine, run `PY SW doctor`. If it says `MISSING`, follow `README.md` > Install, then stop and tell the user.

## Runbook (QUICKSTART)
| # | Step | Command / action | Done when |
|---|---|---|---|
| 0 | Check | `PY SW doctor` | prints `ready` |
| 1 | Facts | `PY SW analyze <video> <work> --words <words.json>` (or `--voice`) | `facts.json` (duration, cuts, speech regions, timed words) + `contact.jpg` |
| 2 | Watch | Read `contact.jpg` (tile i = t i*step) and the timed words; read the script/storyboard if any | You can state message, audience feeling, emotional arc |
| 3 | Spot | Spot WITHOUT music first: mark dry passages, drop-outs and "music up" passages (no speech, picture tells the story). Then write the spotting table: cue in/out, hit points (word times, reveals, turns), how each cue hands over to the next (segue / tail-out / hard out), emotion per section (dominant + secondary + intensity), level per section | Every cue start/hit is a measured time; every hand-over has a method; silence is planned |
| 4 | Direction | Choose identity with reasons: genre blend, key/mode, BPM per cue, palette, leitmotif (+ how it transforms), dynamic arc. Use `references/craft.md` | Written into `direction` |
| 5 | Score | Write `score.json` (`references/score-format.md`, example `examples/bed_demo.json`). Start each cue ON its hit point; use `s:<sec>` to place notes on words; `PY SW fit <times>` only to test one tempo inside a cue | Valid JSON |
| 6 | Render | `PY SW render score.json <out>` | stems, full, no_percussion, composition.mid, previews, SCORE_NOTES.md, qc.json, spectrogram.png |
| 7 | QC | Read `qc.json` + `spectrogram.png`; fix and re-render (new out folder per version) | all `checks` true (incl. `no_abrupt_switch`); every hit `rise_db` >= 3; no unintended silences; every `warnings` line fixed or justified in `direction`; `cue_lufs` shows the planned level curve |
| 8 | Listen | The user listens to `preview_with_voice.mp3`. Claude cannot hear: say so, report the numbers, ask what to change | User approves |
| 9 | Deliver | Hand `full_soundtrack.wav` (already X LU under the raw voice, drop in at 0 dB) or the stems to the user's editor | - |

## FIRST DECISION: bed or score
- **Explainer / narrated video (speech nearly continuous) = BED.** No melody, no leitmotif, no tune under speech. Use pulse, texture, slow harmony, sub only. Energy changes at section borders; 2-3 hits/drop-outs on real reveals; identity comes from timbre/rhythm, not a tune. A short tune only where there is NO speech (intro before the first word, last 1-2 s after the final word).
- **Film / documentary with real speech-free stretches = SCORE.** Leitmotif and melody live in those gaps.
- A melody under explanation is a second voice: the viewer must choose, and the explanation loses.

## Long-form documentary rules (research 2026-11-30, `references/craft.md` 1b-1e)
- **Silence is planned first.** Music under about 50-75 % of the film, not everywhere. Cut the music when the emotion ends and tell the next facts dry; bring it back with less.
- **One score, not many videos.** One core palette for the whole film; chapters change density, register, mode and one guest colour, never the whole instrument set. Every hand-over is a segue (overlap 1-3 s, shared instrument or held note), a tail-out into planned silence, or an intended `hard_out` on a sync point. Use a spine (drone/pad cue) under several cues.
- **The fader tells the story.** Under narration: the bed. Where nobody speaks and the picture carries the story: "music up" with `ride` (+3 to +8 dB), builds by layers to one peak, then release. Plan the level curve (QC `cue_lufs`).
- **The title is held.** The main theme's first statement lands with the title; the title holds 4-8 s; the tail runs on. Ask for a speech-free window long enough for it.

## DO
- Silence, restraint and contrast are tools. Not every video needs music everywhere.
- One leitmotif per core idea; develop it (invert, augment, reharmonise, change one note) at story turns.
- Reduce density under dense explanation; let music speak in speech gaps and on visual-only moments.
- Engine choice per track: `gm` for acoustic realism (piano, strings, brass, winds, choir, mallets), `aac` for synths / sound-designed voices (slow: ~10x gm; use for few, sparse tracks; optional), `sfx` for impacts/swells/sub drops on hit points.
- Bed `bed_lu_under_voice` 11 (energetic) to 12.6 (calm), measured in speech regions - the script sets it exactly.
- New version = new out folder; never overwrite an approved render.

## DON'T
- No swish / whoosh / page-flip sound. `riser`/`swell` are tonal swells, use sparingly.
- No copied melodies, recognisable themes or reference-track arrangements.
- No same BPM/key/progression for every video; no loudness as a stand-in for emotion.
- No full palette swap at a chapter cut; no cue that stops and a different-sounding cue that starts on the same frame.
- No wall-to-wall bed at one volume in long-form; no comfort music right after a hard moment.
- No SFX without a visual or story reason; no SFX louder than narration.

## Known limits (tested)
- GM SoundFont orchestra = good mock-up, not Spitfire/Kontakt realism. Solo piano, pads, plucks, pizzicato and synths hold up best.
- One tempo per cue (tempo change = new cue). composition.mid uses absolute time with the first cue's tempo.
- audio-as-code render is slow (all-aac 76 s score: about 8 min on a Ryzen 5 5600H; mixed score: about 50 s).
- Claude cannot listen; QC numbers + spectrogram + user ears are the loop.
