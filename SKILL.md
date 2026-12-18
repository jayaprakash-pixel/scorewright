---
name: scorewright
description: Score and sound-design video from its visuals, dialogue, existing audio and intended audience impact. Use for Scorewright, composing original music or a background bed, spotting and syncing cues, SFX, foley, ambience, soundtracks, scoring to picture, comedy timing, or reviewing and revising a mix against the edit. Watch and listen before composing, plan silence, write score.json, render with FluidSynth or audio-as-code, and audition the result with picture. Preserve original voices. Deliver requested stems, MIDI, previews and QC.
---

# Scorewright - score the scene

**Start with the audience.** Watch and listen before choosing a style. Identify what changes for the viewer, what the original audio already accomplishes, and what the added layer should contribute. Read [Picture and sound](references/picture-and-sound.md) for spotting and listening checks. Use this process even when the user only asks for background music. For audio-only commissions, use the available sound and brief without inventing visuals.

Make creative decisions in `score.json` and explain them in `direction` and cue or effect `why`. Keep scene observations and protected dry passages in `spotting.md`. Start fresh for each project. The tools measure and render. The agent interprets the scene.

`PY` = a Python 3.10+ with `requirements.txt` installed. `SW` = `<this folder>/scripts/scorewright.py`.
Run `PY SW doctor` before rendering. Locate installed environments and tools first. See README.md for setup. Missing instruments do not block spotting, listening or other available engines.

On this Windows workstation, if present, use the following in PowerShell for the session. Preserve existing user overrides.

```powershell
$py = 'C:/whitenoise/video-tools/venvs/music/Scripts/python.exe'
if (!(Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    $env:Path = (Get-Item C:/whitenoise/vdo_editor/deps/ffmpeg/*/bin | Select-Object -First 1).FullName + ';' + $env:Path
}
if (!$env:SCOREWRIGHT_FLUIDSYNTH) {
    $env:SCOREWRIGHT_FLUIDSYNTH = (Get-Item C:/whitenoise/video-tools/music/fluidsynth/*/bin/fluidsynth.exe | Select-Object -First 1).FullName
}
if (!$env:SCOREWRIGHT_SF2) { $env:SCOREWRIGHT_SF2 = 'C:/whitenoise/video-tools/music/sf/GeneralUser-GS.sf2' }
```

For an entirely dry decision, document what to preserve and skip music rendering. The renderer expects a nonempty cues list. The listening helper runs separately from the renderer.

## Runbook (QUICKSTART)
| # | Step | Command / action | Done when |
|---|---|---|---|
| 0 | Check | `PY SW doctor` | prints `ready` |
| 1 | Facts | `PY SW analyze <video> <work> --words <words.json>` (or `--voice`) | `facts.json` (duration, cuts, speech regions, timed words) + `contact.jpg` |
| 2 | Watch and listen | Review moving picture and source audio in order. Use contact sheets and timed words to navigate. Replay decisive windows with context. See `scripts/scene_review.py` in the linked guide. | Observed action, audible evidence and intended viewer change at each turn |
| 3 | Spot | Write the scene table in `spotting.md` before composing. Mark protected dialogue, source effects and dry space first. Pick the lead, sync or delayed response, level and handover for each cue (segue / dip = fade out then fade in / tail-out / hard out). | A specific reason and observable test for each musical choice, including silence |
| 3b | SFX | Decide `sfx_plan` level (none / minimal / light / medium / heavy) with a reason; list visible events; keep only events with a named job; sync each to its frame (`t = frame / fps`); choose type + `lu`. Use `references/sound-design.md` | `sfx_plan` written; every event has `why`; count inside budget |
| 4 | Direction | Choose identity with reasons: genre blend, key/mode, BPM per cue, palette, leitmotif (+ how it transforms), dynamic arc. Use `references/craft.md` | Written into `direction` |
| 5 | Score | Use `references/score-format.md` and `examples/bed_demo.json` for syntax. Use measured cue bounds and `s:<sec>` anchors for story beats. Test tempo fit with `PY SW fit <times>`. | Valid JSON, each cue tied to the current cut |
| 6 | Render | `PY SW render score.json <out>` | stems, full, no_percussion, composition.mid, previews, SCORE_NOTES.md, qc.json, spectrogram.png |
| 7 | QC | Read `qc.json` + `spectrogram.png`; fix and re-render (new out folder per version) | all `checks` true (incl. `no_abrupt_switch`, `sfx_plan_ok`, `sfx_under_voice`); every hit `rise_db` >= 3; no unintended silences; every `warnings` line fixed or justified in `direction`; `cue_lufs` shows the planned level curve |
| 8 | Audition | Watch and listen to the mixed result in sync. Compare key turns with and without the added layer at matched dialogue level. Revise and replay weak transitions. | Record versions heard, timestamps, what improved or failed and any gaps. Check the complete final mix when available. |
| 9 | Deliver | Supply requested tracks and succinct listening notes. Confirm which source sounds the editor must retain. | Check sync and avoid doubling any embedded audio |

## Choose bed, score or silence by scene
- **Explanations and dense speech.** Start with a sparse bed or silence. Let a motif speak when the picture takes over. Leave room for a creator reaction or a meaningful pause even in comedy.
- **Film and documentary.** Develop themes through viewpoint changes. Speech gaps can belong to footsteps, anticipation or quiet. Let the scene decide.
- A melody under explanation is a second voice: the viewer must choose, and the explanation loses.

## Long-form documentary rules (research 2026-11-30, `references/craft.md` 1b-1e)
- **Silence is planned first.** Choose coverage by narrative need. Avoid percentage quotas.
- **One score, not many videos.** One core palette for the whole film; chapters change density, register, mode and one guest colour, never the whole instrument set. Every hand-over is a segue (overlap 1-3 s, shared instrument or held note), a tail-out into planned silence, or an intended `hard_out` on a sync point. Use a spine (drone/pad cue) under several cues.
- **The fader tells the story.** Use a ride only when the music should take attention. Check the level curve against actual speech and natural sound.
- **Titles.** Work within the existing edit. Use a theme here only when the title is the emotional arrival.

## Sound effects (`references/sound-design.md` - read it before writing `sfx`)
- **Decide the need first.** Choose the SFX budget from the job left after listening to source audio. Even a comedy can need zero added sounds. Respect the project rulebook.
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
- Use actual audio playback or audio-capable media tools when available. Disclose inaccessible media or incomplete listening. Never infer a listening pass from a waveform, tool success or model name.
- Synthesised SFX are clean and stylised, not recorded reality: footsteps, cloth, doors, crowds and vehicles need a licensed `sample`.
