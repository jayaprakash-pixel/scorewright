# score.json format (Scorewright v2)

Times: cue `start`/`end` in seconds (voice clock). Inside a cue, positions are **beats** from the cue start, or `"s:<seconds>"` (absolute, for word sync). Velocities 0-1.

```json
{
 "title": "...", "duration": 76.0,
 "voice": "voice.wav", "words": "words.json",          // optional; enables ducking, bed level, preview
 "direction": "identity + reasons",
 "motifs": {"F": [[0, 0.5, 0.6], [4, 0.5], [null, 0.5], [3, 1]]},   // [scale degree | null=rest, beats, (vel)]
 "cues": [{
   "id": "1M1", "start": 0.0, "end": 8.6, "bpm": 84, "key": "D", "mode": "dorian",
   "fade_in": 0.3, "fade_out": 1.2, "loop_progression": true, "meter": 4, "why": "...",
   "progression": [["i", 8], ["IV", 4]],
   "tracks": [ { "name": "piano", "stem": "melodic", "engine": "gm", "inst": "piano", "play": "motif", ... } ]
 }],
 "sfx_plan": {"level": "light", "why": "narrated explainer, graphics, one reveal"},   // none | minimal | light | medium | heavy
 "sfx": [{"type": "impact", "t": 48.4, "lu": -2, "reverb": 0.4, "why": "the reveal, in a word gap"}],
 "mix": {"bed_lu_under_voice": 11, "duck_db": -4, "speech_dip_db": -5, "target_lufs": -18}
}
```

**Modes:** major ionian dorian phrygian lydian mixolydian minor aeolian locrian harmonic_minor melodic_minor phrygian_dominant whole_tone pent_major pent_minor chromatic.

**Chords (roman):** diatonic in the mode (`i`, `IV`, `vii`...). `b`/`#` prefix = chromatic root from the major scale, case = quality (`bVI`, `bII`, `#iv`). Suffixes `7 maj7 sus2 sus4 add9 dim + 5`. `N` = no chord.

**Track keys:** `name`, `stem` (perc | bass | atmos | melodic | sfx), `engine` (gm | gm_drum | aac), `inst`, `play`, `octave`, `vel`, `from`, `to`, `cresc` [v0, v1], `human` (0-1, default .3), `legato`, `gain_db`, `pan` (-1..1), `reverb` (0-1), `room`, `hp`, `lp`, `env` [[beat, dB], ...], `shift_oct`, `mute`.

| play | extra keys | result |
|---|---|---|
| `chords` | `rhythm` [beats in chord] | voice-led block chords |
| `arp` | `rate`, `shape` up/down/updown, `octaves` | arpeggio over the voicing |
| `pulse` | `rate`, `tones` [voicing index] | ostinato on chord tones, downbeat accent |
| `bass` | `rhythm` | chord root at `octave` |
| `drone` | `fifth` (true) | root (+5th) per chord span |
| `motif` | `motif`, `at` [..] or `every`, `transform` [invert, retro, augment, diminish, transpose:n], `degree` | leitmotif statements |
| `notes` | `notes` [[beat, "D4"/62, dur, vel], ...] | hand-written line |
| `drums` | `pattern` {name/num: [beats] or [[beat, vel]] or "eighths"...}, `bar`, `kit` (gm_drum: 0 standard, 25 TR-808, 40 brush, 48 orchestra) | groove per bar |

**gm inst names:** piano bright_piano epiano harpsichord celesta glockenspiel music_box vibraphone marimba xylophone tubular_bells organ accordion nylon_guitar steel_guitar clean_guitar acoustic_bass finger_bass fretless_bass synth_bass violin viola cello contrabass tremolo_strings pizzicato harp timpani strings slow_strings synth_strings choir oohs synth_voice trumpet trombone tuba muted_trumpet horn brass synth_brass alto_sax oboe english_horn bassoon clarinet piccolo flute recorder pan_flute shakuhachi whistle ocarina lead_square lead_saw pad_newage pad_warm pad_poly pad_choir pad_bowed pad_metal pad_halo pad_sweep fx_rain fx_soundtrack fx_crystal fx_atmosphere fx_brightness fx_goblins fx_echoes fx_scifi sitar koto kalimba taiko melodic_tom synth_drum reverse_cymbal (or a GM number).

**drum names:** kick kick2 rim snare clap snare2 tom_floor tom_low tom_mid tom_high hat pedal_hat open_hat crash ride china ride_bell tambourine splash cowbell crash2 bongo_hi bongo_lo conga_hi conga_lo timbale cabasa shaker claves woodblock triangle.

**aac inst ids** (`aac instruments`): guitar electric_guitar bass_guitar harp ukulele banjo violin viola cello double_bass piano electric_piano organ harpsichord flute clarinet saxophone oboe bassoon trumpet trombone french_horn tuba kick snare hat toms cymbal congas bongos tambourine marimba xylophone vibraphone glockenspiel bell timpani sine triangle pluck bass pad synthesizer drum_machine theremin mandolin kalimba celesta recorder acid_bass supersaw reese_bass fm_bass clavinet string_machine disco_bass trance_pluck fm_bell wavetable_pad sync_lead hoover sub_bass kick_808 kick_909 clap electronic_snare metal_hat open_hat electronic_ride fm_percussion. Optional `tone` dict passes aac tone controls.

**sfx (v2, full guide `references/sound-design.md`):** one event = `{"type", "t", ...}`; `t` = the sync point in film seconds (snap to a frame).
- **types:** designed `impact boom sub_drop riser swell reverse_hit heartbeat tick glitch whoosh`; UI `pop click blip ding chime coin notify error typing shutter`; foley-style `thud typing`; ambience beds `wind rain rumble room_tone crickets`; comedy `boing slide_whistle record_scratch honk crickets sparkle`; `sample` (a licensed WAV). Audition: `PY SW sfx out.wav [types]`.
- **sync:** most sounds START at `t`; `riser swell reverse_hit` END at `t`; `whoosh` PEAKS at `t`. `sync` (s) overrides: seconds of the sound before the sync point (for samples: where the slam is in the file).
- **level:** `lu` = loudness of the loudest 400 ms relative to the voice (beds: integrated). Without a voice file the reference is `target_lufs + bed_lu_under_voice`. Legacy `gain_db` (peak-normalised, follows the bed) still works; use `lu` for new scores.
- **keys:** `dur` (s; length for beds/typing/risers), `semi` (pitch), `dir` (slide_whistle up/down), `pan`, `reverb` 0-1, `hp`, `lp` (Hz), `fade_in`, `fade_out` (s), `why` (the job), sample: `file`, `trim` [a, b], `loop` + `dur`, `ambience` true (bed, not counted), `source` (origin + licence).
- **SFX are placed after the bed calibration** (the bed level is measured on music alone) and are not ducked: set them with `lu`.
- **`sfx_plan`** is required for QC `sfx_plan_ok`: events (beds excluded) must stay inside the level's budget (none 0; minimal 1/min, min 2; light 3/min, min 4; medium 6/min, min 8; heavy 12/min, min 15).

**Cue keys (besides id/start/end/bpm/key/mode/progression/tracks):** `fade_in` (s), `fade_out` (s; the TAIL after `end`: notes stop at `end`, then the sound fades over `fade_out`), `gain_db` (whole cue), `env` [[film_sec, dB], ...] (one envelope for all tracks of the cue, in FILM seconds - use it for builds and slow fades), `hard_out` true (the cue ends on a sync point on purpose; QC does not flag it).

**Segue (cue to cue without a seam):** start the next cue 1-3 s BEFORE the previous `end`, give it `fade_in` 1.5-3 s, and give the previous cue `fade_out` 2-4 s. Keep at least one shared instrument (or a spine cue under both).

**Fade out, then fade in (dip, a clean track change):** the previous cue's tail finishes first, then the next cue fades in. Set the previous cue `fade_out` 1.5-3 s, the next cue `fade_in` 1.5-3 s, and start the next cue at or after `previous.end + fade_out` (a short silence between them is fine). Both fades must be >= 1 s. QC `transitions[].kind` = `dip` | `segue` | `hard`; a dip with a fade under 1 s, or a segue whose incoming fade is under 0.5 s, is a warning (`music cut` / `hard switch`).

QC `transitions` reports kind, gap/overlap, shared instruments, key and tempo changes for every hand-over.

**Score key `ride`:** [[film_sec, dB], ...] = the music fader (the dubbing mixer's hand), applied after the bed calibration. Raise it (+3 to +8 dB) only where nobody speaks ("music up"); bring it back to 0 dB about 0.5 s before the next word. In speech keep it <= 0 dB. Linear in dB between points; before the first point = first value, after the last = last value.

**Level model:** each track is normalised to -20 LUFS, then the track `gain_db`, then the cue `gain_db` and cue `env`. With voice+words the whole bed is scaled to sit `bed_lu_under_voice` below the voice in speech regions; without, to `target_lufs`. Then the `ride` applies. If the result would pass -1 dBTP, the whole score is lowered and the log says so.

**QC (qc.json):** `checks` (all must be true, incl. `no_abrupt_switch`, `sfx_plan_ok`, `sfx_under_voice`), `sfx` (per event `lu_vs_voice`, `in_speech`, `ambience`), `sfx_count` / `sfx_budget` / `sfx_per_min`, `cue_lufs` (level of every cue = the score's dynamic curve), `cue_level_range_lu`, `music_coverage_pct`, `transitions`, `warnings` (palette jump, hard switch, wall-to-wall music > 90 %, flat level < 4 LU on videos > 2 min, no sfx_plan, SFX over budget, SFX loud inside speech, loud ambience, one SFX type 4x in 30 s). `music_coverage_pct` counts music only (not SFX or ambience). Fix every warning, or write the reason for it in `direction`.
