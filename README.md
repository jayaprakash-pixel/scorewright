<p align="center">
  <a href="https://jayaprakash-pixel.github.io/scorewright/"><img src="docs/banner.svg" alt="Scorewright: frequency bars coloured by band, with the voice band kept clear"></a>
</p>

<h1 align="center">Scorewright</h1>

<p align="center"><b>Claude composes. The tools render.</b><br>
A Claude Code skill that writes an original score and sound-effects layer for your video, spots both to the picture and mixes them under your narration.</p>

<p align="center">
  <a href="https://jayaprakash-pixel.github.io/scorewright/"><b>▶ Live 3D demo (Three.js) — play a real Scorewright render</b></a> ·
  <a href="#install">Install</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="LICENSE">MIT licence</a>
</p>

---

## What it does

You give Claude a video. Claude watches it, decides **where** music starts, stops and hits, chooses a musical identity (genre, key, mode, tempo, instruments, motif) **with a reason for each choice**, and writes it all in one `score.json`. One Python script renders that file to real audio:

- **Stems** (`perc`, `bass`, `atmos`, `melodic`, `sfx`), a full mix, a no-percussion mix and `composition.mid`
- **Narration-aware mix**: the bed sits 11–12.6 LU under your voice, ducks during words and carves 1.5–4 kHz out of the music
- **Sound effects**: 30+ synthesised effects and licensed samples, each synced to a frame and set against the voice
- **QC report**: loudness, true peak, band energy, hit audibility, stems-sum check, SFX budget and levels, spectrogram

The script has **no default style, tempo or key**. Every video gets its own music.

## Sound effects, ambience and foley

Scorewright also designs the **sound-effects layer**, with the same rule: Claude decides, the script renders.

- **First it decides if the video needs effects at all**: `sfx_plan` = none / minimal / light / medium / heavy, by format and tone (a grief documentary gets none, a cartoon gets many). QC holds the count to that budget.
- **Every effect needs a named job** (points at something, makes an action physical, places us, builds tension, lands a reveal or a joke) and is **synced to its frame**: never early, risers end on the moment, whooshes peak on it.
- **30+ built-in synthesised effects**: UI (pop, click, blip, ding, chime, coin, notify, error, typing, shutter), designed (impact, boom, sub drop, riser, swell, reverse hit, heartbeat, tick, glitch, whoosh), foley-style thud, ambience beds (wind, rain, rumble, room tone, crickets), comedy (boing, slide whistle, record scratch, honk, sparkle). Audition all of them: `python scripts/scorewright.py sfx gallery.wav`.
- **Real recordings** (doors, footsteps, crowds, vehicles) come in as licensed `sample` events, with a licence table (Freesound CC0/CC BY, Sonniss GDC, YouTube Audio Library, BBC RemArc, NASA).
- **Levels against the voice**: each effect's `lu` is measured on its loudest 400 ms relative to the narration; QC fails any effect inside speech louder than -4 LU.

The full craft guide (families, when to use each sound, comedy timing, mixing, licences) is [`references/sound-design.md`](references/sound-design.md); example: [`examples/sfx_demo.json`](examples/sfx_demo.json).

## Colour is sound

The banner above and the [live page](https://jayaprakash-pixel.github.io/scorewright/) use one colour code. Each colour is a part of the spectrum, and so a part of the mix:

| Colour | Band | What lives there |
|---|---|---|
| 🟪 violet `#6a3cff` | sub, below 60 Hz | sub bass, drops, weight |
| 🟦 blue `#3d7bff` | bass, 60–250 Hz | chord roots, kick |
| 🟩 teal `#19c6b4` | 250 Hz–1.5 kHz | pads, strings, warmth |
| ⬜ grey `#c9cbe0` | **voice band, 1.5–4 kHz** | **kept clear for your voice** |
| 🟧 amber `#ffb02e` | upper mids | pulse, bells, motif |
| 🟥 coral `#ff4f6d` | air, above 5 kHz | hats, sparkle |

On the live page, bar height is energy, the grey ribbon lights up while the voice speaks, and a white ring marks a hit point.

## Bed or score: the first decision

| | **Bed** | **Score** |
|---|---|---|
| For | narrated explainers, tutorials, Shorts | film, documentary, trailers with speech-free stretches |
| Melody | none under speech | leitmotif per core idea, developed at story turns |
| Identity from | timbre and rhythm | melody and harmony |
| Why | a tune is a second voice: the viewer must choose, and your explanation loses | the music speaks in the gaps |

## How it works

| # | Step | Command / action |
|---|---|---|
| 0 | Check tools | `python scripts/scorewright.py doctor` |
| 1 | Facts | `python scripts/scorewright.py analyze video.mp4 work/ --words words.json` |
| 2 | Watch | Review moving picture and original sound. See [Picture and sound](references/picture-and-sound.md) |
| 3 | Spot | cue in/out, hit points on words and reveals, where silence is better; SFX plan + events synced to frames |
| 4 | Direction | genre, key/mode, BPM, palette, leitmotif, dynamic arc — each with a reason |
| 5 | Score | Claude writes `score.json` ([format](references/score-format.md), [example](examples/bed_demo.json)) |
| 6 | Render | `python scripts/scorewright.py render score.json out/v1` |
| 7 | QC | Claude reads `qc.json` and `spectrogram.png`, fixes, re-renders |
| 8 | Listen | Audition the mix against the picture and a dry comparison, revise, then replay. |

Craft rules (spotting, leitmotif, emotion mapping, narration-aware mixing) are in [`references/craft.md`](references/craft.md).

## Install

**1. Get the skill into Claude Code**

```bash
git clone https://github.com/jayaprakash-pixel/scorewright ~/.claude/skills/scorewright
cd ~/.claude/skills/scorewright
```

**2. Python 3.10+ packages**

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt     # Windows
# .venv/bin/python -m pip install -r requirements.txt       # macOS / Linux
```

`audio-as-code` is optional. Without it, use the `gm` engine only.

**3. External tools**

| Tool | Get it | Where Scorewright looks |
|---|---|---|
| FluidSynth 2.x | [releases](https://github.com/FluidSynth/fluidsynth/releases) · `brew install fluid-synth` · `apt install fluidsynth` | PATH |
| GeneralUser GS SoundFont | [GeneralUser-GS](https://github.com/mrbumpy409/GeneralUser-GS) | `soundfonts/GeneralUser-GS.sf2` |
| ffmpeg + ffprobe | [ffmpeg.org](https://ffmpeg.org/download.html) | PATH |

A tool in another place? Copy `config.example.json` to `config.json` and set the paths, or set `SCOREWRIGHT_FLUIDSYNTH`, `SCOREWRIGHT_SF2`, `SCOREWRIGHT_AAC`.

**4. Check**

```bash
.venv/Scripts/python scripts/scorewright.py doctor    # prints "ready"
.venv/Scripts/python scripts/test_theory.py           # prints "theory ok"
.venv/Scripts/python scripts/scorewright.py render examples/bed_demo.json out/demo
```

**5. Use it**

In Claude Code: `/scorewright score this video: my_video.mp4` (add a `words.json` with word timings for narration-aware mixing).

## Known limits

- A General MIDI SoundFont gives a good mock-up, not sample-library realism. Piano, pads, plucks, pizzicato and synths hold up best.
- One tempo per cue. A tempo change is a new cue.
- The `aac` engine is slow (about 10× the `gm` engine). Use it for a few sparse tracks.
- Review available audio directly alongside picture. Report any missing listening checks. Technical meters cannot establish dramatic impact.

## Licence

Scorewright code and docs: [MIT](LICENSE) © 2026 Jayaprakash, White Noise Academy.

Scorewright does not bundle third-party tools. They keep their own licences:
[FluidSynth](https://github.com/FluidSynth/fluidsynth) (LGPL-2.1) ·
[GeneralUser GS](https://github.com/mrbumpy409/GeneralUser-GS) (GeneralUser GS License v2.0) ·
[audio-as-code](https://github.com/joaoCarvalho1000/audio-as-code) (MIT) ·
[ffmpeg](https://ffmpeg.org/legal.html) (LGPL/GPL) ·
[Three.js](https://github.com/mrdoob/three.js) (MIT, demo page only).

Music you render with Scorewright is yours. Check the SoundFont licence for your use case.
