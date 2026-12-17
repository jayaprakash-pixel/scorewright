---
name: scorewright
description: Compose and produce the whole soundtrack for a video except the voice - original film score or background bed AND the sound-effects layer (UI pops/clicks/dings, hits, risers, foley-style thuds and typing, ambience and room tone, comedy/cartoon effects, licensed real recordings). Watch and spot the video, decide whether it needs music and SFX at all and how much, choose a musical identity (genre, key/mode, BPM, instruments, leitmotif), write a score.json, render real instruments (FluidSynth + GeneralUser GS, audio-as-code synths, 30+ synthesised effects), sync every effect to its frame, mix under the narration (ducking + speech dip, bed X LU under the voice, effects measured against the voice) and deliver stems, MIDI, previews and QC. Use for "score this video", "compose music for", "background music for my short", "add sound effects", "sound design this video", "SFX for my video", "ambience", "scorewright", "make a soundtrack", or any request for original music or sound effects timed to a video.
---

# Scorewright - Claude composes and sound-designs, the tools render

**Rule zero:** Claude makes every creative decision in `score.json` and writes the reason (`direction`, cue `why`). The script has no default style, BPM, key or progression. Never reuse the last score as a template; start from the video.

`PY` = a Python 3.10+ with `requirements.txt` installed. `SW` = `<this folder>/scripts/scorewright.py`.
Before the first render on a machine, run `PY SW doctor`. If it says `MISSING`, follow `README.md` > Install, then stop and tell the user.

## Runbook (QUICKSTART)
| # | Step | Command / action | Done when |
|---|---|---|---|
| 0 | Check | `PY SW doctor` | prints `ready` |
| 1 | Facts | `PY SW analyze <video> <work> --words <words.json>` (or `--voice`) | `facts.json` (duration, cuts, speech regions, timed words) + `contact.jpg` |
| 2 | Watch | Read `contact.jpg` (tile i = t i*step) and the timed words; read the script/storyboard if any | You can state message, audience feeling, emotional arc |
| 3 | Spot | Spot WITHOUT music first: mark dry passages, drop-outs and "music up" passages (no speech, picture tells the story). Then write the spotting table: cue in/out, hit points (word times, reveals, turns), how each cue hands over to the next (segue / dip = fade out then fade in / tail-out / hard out), emotion per section (dominant + secondary + intensity), level per section | Every cue start/hit is a measured time; every hand-over has a method; silence is planned |
| 3b | SFX | Decide `sfx_plan` level (none / minimal / light / medium / heavy) with a reason; list visible events; keep only events with a named job; sync each to its frame (`t = frame / fps`); choose type + `lu`. Use `references/sound-design.md` | `sfx_plan` written; every event has `why`; count inside budget |
| 4 | Direction | Choose identity with reasons: genre blend, key/mode, BPM per cue, palette, leitmotif (+ how it transforms), dynamic arc. Use `references/craft.md` | Written into `direction` |
| 5 | Score | Write `score.json` (`references/score-format.md`, example `examples/bed_demo.json`). Start each cue ON its hit point; use `s:<sec>` to place notes on words; `PY SW fit <times>` only to test one tempo inside a cue | Valid JSON |
| 6 | Render | `PY SW render score.json <out>` | stems, full, no_percussion, composition.mid, previews, SCORE_NOTES.md, qc.json, spectrogram.png |
| 7 | QC | Read `qc.json` + `spectrogram.png`; fix and re-render (new out folder per version) | all `checks` true (incl. `no_abrupt_switch`, `sfx_plan_ok`, `sfx_under_voice`); every hit `rise_db` >= 3; no unintended silences; every `warnings` line fixed or justified in `direction`; `cue_lufs` shows the planned level curve |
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

## Sound effects (`references/sound-design.md` - read it before writing `sfx`)
- **Decide the need first.** `sfx_plan` level by format and tone: serious doc / interview / grief = `none` or `minimal`; explainer = `light`; motion-graphics Short / screen demo = `medium`; comedy / cartoon / puppet = `heavy`. The house rulebook of the style wins.
- **One test per event:** name its job (points at something, makes an action physical, places us, builds or releases tension, lands a reveal, lands a joke). No job = no sound.
- **Sync to the frame.** Hard effects / UI on the first frame of contact or appearance; never early (45 ms early is noticed, 125 ms late is not). `riser`/`swell`/`reverse_hit` END on `t`; `whoosh` PEAKS on `t`.
- **Level against the voice** with `lu`: UI -9..-6, ding/chime -8..-6, hits in gaps -3..0, anything inside speech <= -6, ambience -30..-24, room tone -38..-30.
- **Comedy = jokes, not sprinkles:** intro, setup, punchline at recognition, tag; silence before the punchline.
- **Real-world sounds** (doors, feet, crowds, vehicles, nature) = licensed `sample` with `source`; synths for UI, designed, comedy and simple ambience. Audition the palette: `PY SW sfx gallery.wav`.

## DO
- Silence, restraint and contrast are tools. Not every video needs music everywhere.
- One leitmotif per core idea; develop it (invert, augment, reharmonise, change one note) at story turns.
- Reduce density under dense explanation; let music speak in speech gaps and on visual-only moments.
- Engine choice per track: `gm` for acoustic realism (piano, strings, brass, winds, choir, mallets), `aac` for synths / sound-designed voices (slow: ~10x gm; use for few, sparse tracks; optional). Effects go in the `sfx` list, not in tracks.
- Bed `bed_lu_under_voice` 11 (energetic) to 12.6 (calm), measured in speech regions - the script sets it exactly.
- New version = new out folder; never overwrite an approved render.

## DON'T
- No swish / whoosh / page-flip as a transition sound (cuts, slide changes, page turns). `whoosh` only for a visible fast pass past the lens, if the style allows it. `riser`/`swell` sparingly.
- No copied melodies, recognisable themes or reference-track arrangements.
- No same BPM/key/progression for every video; no loudness as a stand-in for emotion.
- No full palette swap at a chapter cut; no cue that stops and a different-sounding cue that starts on the same frame.
- No wall-to-wall bed at one volume in long-form; no comfort music right after a hard moment.
- No SFX without a named job; no effect on every cut or caption; no SFX louder than narration or on top of a key word.
- No comedy sounds in serious content; no single "funny" sound without a setup; no sub-only hit (phones lose it).
- No sample from an unknown or non-commercial (CC BY-NC, BBC RemArc) source in a monetised or client video.

## Known limits (tested)
- GM SoundFont orchestra = good mock-up, not Spitfire/Kontakt realism. Solo piano, pads, plucks, pizzicato and synths hold up best.
- One tempo per cue (tempo change = new cue). composition.mid uses absolute time with the first cue's tempo.
- audio-as-code render is slow (all-aac 76 s score: about 8 min on a Ryzen 5 5600H; mixed score: about 50 s).
- Claude cannot listen; QC numbers + spectrogram + user ears are the loop.
- Synthesised SFX are clean and stylised, not recorded reality: footsteps, cloth, doors, crowds and vehicles need a licensed `sample`.
