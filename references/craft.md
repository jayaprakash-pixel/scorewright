# Scoring craft - the decisions Claude makes

## 1. Spotting (where music lives)
- Watch first, then mark: **in** (where music starts), **out**, **hit points** (a reveal, a turn word, a cut that matters), **holds** (silence on purpose).
- Start music where a question is asked or a world opens. Stop before an important line, so that the line lands in clean air. A 0.3-0.6 s gap before a turn is stronger than an impact.
- A cue = one musical idea with one tempo. Change the cue at a story turn, not at every cut.
- Hit only the 2-4 moments that carry the story. Hitting everything is "mickey-mousing" and cheapens it.
- Speech-dense explanation: lower density (fewer layers, longer notes, no melody in the 1-4 kHz voice band). Gaps and visual-only shots: the music may speak.

## 1b. Plan the silence first (documentary / long-form)
- Spot the film WITHOUT music first. Mark the passages that stay dry, the moments a cue drops out, and where narration or natural sound alone carries a transition. Silence is a planned decision, not what is left after cutting cues.
- Leave a scene dry when the words or the picture already carry the weight (a loss, an injustice, an admission). A cue that comes in right after a painful line turns it into a "finished" beat too early. Let the audience sit with it for a few seconds of nothing.
- Cut the music when the emotion ends, then tell the next facts dry. Do not keep a bed running "to fill" space: wall-to-wall music numbs, and every later cue means less.
- After a silence, the first note carries great weight. Bring music back with less (one sustained colour, a quiet pulse, a fragment of the theme), on the image whose meaning it should frame (a face, an archive image, a change of place).
- Silence is strongest when it is noticed: a sudden drop-out inside an active passage marks a climax or a shock.
- Silence can manipulate too: do not drop out before a statement only to make it sound suspicious.
- Long-form documentary: music under roughly 50-75 % of the running time, never "everywhere". QC `music_coverage_pct` reports it.

## 1c. One score, not many videos (transitions)
- A score is one voice. Keep ONE core palette for the whole film (e.g. strings + piano + low drone). Give each chapter its colour by changing DENSITY, REGISTER, mode and rhythm, and by adding one guest colour - not by swapping the whole instrument set. A full palette swap at a cut makes the viewer feel that a new video has started.
- Fewest themes possible, repeated often (Berklee): the ear follows the theme through all changes.
- Hand-overs:
  - **Segue:** the next cue enters under the tail of the previous one (overlap 1-3 s); share an instrument or a held note.
  - **Fade out, then fade in (dip):** the outgoing cue fades out fully (fade_out 1.5-3 s) and only then the incoming cue fades in (fade_in 1.5-3 s), starting at or after the end of that tail. Use it when the story changes track and the palette changes too. Both fades must be at least 1 s, or QC flags a music cut.
  - **Common tone / pivot:** hold one note of the old chord as a note of the new one; prefer the same tonal centre (change mode, not root) or a close key (relative, a 3rd, a 5th).
  - **Spine:** a sustained drone/pad cue that runs under several cues (a chapter or a whole act) and keeps the film glued while the colour changes above it.
  - **Tail-out:** most cues end on a long held note that fades; the exit goes unnoticed. Fade-out-by-repeat (pop style) is not used for underscore.
  - **Hard out:** only on a real sync point (an impact, the word "nothing", a cut to black), on purpose (`hard_out: true`).
- Music that crosses a scene change should NOT put a downbeat or a new section on the cut; that underlines the seam. Change the music on a story turn (a line, a reveal), a little before or after the picture cut.
- Tempo and meter changes should be as imperceptible as possible; change tempo only at a new cue, with a tail between them.
- Chapter cuts: carry the music over the chapter card (an L-cut of music), or let the old cue tail out into a clean silence and start the new chapter dry. Never stop one cue and start a different-sounding one on the same frame.

## 1d. Dynamics: the fader is a storytelling tool
- Music is not one volume. Plan a level curve across the film (QC `cue_lufs`). Contrast makes the big moments big.
- Size follows the picture: wide shots, exteriors, scale = bigger music; close-ups, documents, interiors, narration = smaller (Berklee: E.T., Jurassic Park).
- Under narration: the bed (11-12.6 LU under the voice). Where narration stops and the picture tells the story (a march, a battle, a reveal, a montage): "music up" with `ride` +3 to +8 dB; the music carries the scene without words, like a fight or a chase in a feature film. Ride it back down 0.5 s before the next word.
- Builds: start small and grow by adding layers (ostinato, low pulse, then strings, then percussion) and with `cresc` / cue `env`; peak once, on the moment that matters; then release (drop to one sound, or to silence).
- Tension does not always need a pulse: a held silence or a single low note can hold more suspense than a drone.
- Do not "protect" the audience with comfort music too quickly after a hard moment; decide how long they stay with it dry.

## 1e. The main title
- The title is the film's first promise. Give it time: the music builds under the opening, the title arrives on the soft sync point (the end of a phrase or the first statement of the main theme), and it HOLDS long enough to be read twice and felt (about 4-8 s in a long-form documentary), then dissolves.
- The main theme's first clear statement belongs to the title. Let the title cue's tail run into the next scene (or into a planned silence) - do not cut it when the title leaves.
- Picture and music land together: title fade-in on the swell's arrival, hold through the theme, fade-out with the tail. The title needs its own speech-free window: ask the editor for it (insert a pause in the narration) instead of squeezing it into a 2-3 s gap.

## 2. Leitmotif (one idea = one musical cell)
- 3-5 notes, a clear rhythm, one strong interval. End on a non-tonic degree when the idea is a question.
- Develop it with the story: original (introduce) -> fragment (doubt) -> one note changed / reharmonised (change, twist) -> augmented on a warmer instrument (meaning understood) -> echo at the end (memory).
- Transform it, never just repeat it. Change the instrument, register, harmony or rhythm each time.

## 3. Emotional pacing
- Music follows what the audience *understands*, not what the screen shows. Hold back while a concept is being built; transform at the moment its meaning lands.
- An arc needs contrast: if the end must feel big, the middle must be smaller. Plan the dynamic curve (cresc, layer entrances) across the whole video.
- Counterpoint the picture when it helps: calm music under fast motion can read as control; a fast pulse under a still image can read as urgency.

## 4. Emotion -> musical levers (starting points, not rules)
| Emotion | Mode / harmony | Tempo / rhythm | Register / timbre | Texture |
|---|---|---|---|---|
| Curiosity | dorian, lydian; sus chords; end on 2nd/6th | moderate, light pulse | mid-high; piano, celesta, pizzicato, pluck | sparse, open |
| Mystery | phrygian, whole-tone; bII, tritone | slow or rubato | low drones + high glints | wide gaps |
| Wonder | lydian (#4), major add9, bVI-bVII-I | slow, broad | high strings, choir, bells, harp | building, wide reverb |
| Tension / suspense | minor, pedal point under moving chords, clusters | ostinato 8ths/16ths, heartbeat | low strings, pizz, sub pulse | layering, cresc |
| Fear / horror | atonal clusters, chromatic, b2 | irregular | extreme low/high, noise, metal | silence + hits |
| Urgency | minor, i-bVI-bVII | fast, driving 16ths | percussion, staccato strings, synth bass | dense |
| Sadness | minor, iv, descending lines | slow | solo cello/piano, mid-low | thin |
| Hope | major, IV-I, rising 6ths | moderate | warm strings, horn, piano | growing |
| Triumph | major, bVII-I, I-V | march-like or broad | brass, timpani, full strings | full |
| Nostalgia | major7, add9, IV-iv-I | slow, rubato | felt piano, tape-like pads, guitar | intimate |
| Calm | pentatonic, major, slow harmonic rhythm | slow, no strong pulse | pads, piano, flute | sustained |
| Scientific / process | modal, repeated patterns, additive rhythm | steady pulse | mallets, plucks, FM bells, arps | minimalist (process music) |
| Futuristic | modal + chromatic mediants, synth clusters | grid-exact | wavetable, FM, sub, glitch | cold, wide |
| Resolution | V-I, iv-I (plagal), Picardy third | slowing | full -> solo | thinning to one sound |

## 5. Genre palettes (blend; never a template)
- **Documentary minimal:** piano or mallet ostinato, string pads, slow harmonic rhythm, little percussion. Sits under voice well.
- **Hybrid orchestral-electronic:** strings/brass for meaning + synth pulse/sub for drive; electronic layer = "system", acoustic layer = "human".
- **Dark ambient:** drones, filtered pads, sub pulses, rare tonal events; silence matters.
- **Synthwave/futuristic:** saw/wavetable pads, arps 16ths, gated drums, minor modal harmony.
- **Process / minimalism:** interlocking ostinatos, additive patterns, gradual change (good for algorithms, data, mechanisms).
- **Neo-classical / emotional piano:** solo piano, close voicing, rubato (`human` 0.6+), cello line.
- **Epic cinematic:** ostinato strings, taiko/timpani, brass, choir; build in layers to one peak only.
- **World / historical colour:** modal scales (phrygian dominant, pentatonic), instruments of the place (koto, sitar, shakuhachi, oud-like plucks) used with respect, not as cliche.

## 6. Composer techniques (studied, never copied)
- **Hans Zimmer:** ostinato engines that grow by layering; sustained pedal tones; harmony that moves less than the rhythm; shepard-like rising tension; huge low end only at the peak.
- **Ludwig Goransson:** one signature non-orchestral sound as identity (an instrument or processed texture), blended with orchestra; rhythm from unusual sources.
- **Thomas Newman:** prepared/plucked textures, mallets, small repeating cells, ambiguous harmony (added 2nds/4ths), warmth through timbre rather than melody.
- **Johann Johannsson / Max Richter:** slow harmonic rhythm, long string tones, electronic processing of acoustic sources, repetition as emotion.
- **Trent Reznor & Atticus Ross:** degraded synth textures, piano with noise, restraint; tension from sound design more than harmony.
- **Documentary scorers (e.g. nature/science series):** music under narration stays out of the voice band, changes at paragraph boundaries, and swells only in visual-only moments.
- **Sci-fi scoring:** unfamiliar timbres (FM, granular, metal), modal harmony without functional cadences, wide space.

## 7. Sound design rules
- Every SFX answers a visual or story event. No ambience for its own sake under narration.
- Impacts land on the frame of the event (Scorewright places `t` exactly); risers/swells END on it.
- Layer: transient (click/noise) + body (mid) + sub. Keep SFX 8-10 LU under speech.
- No swish/whoosh/page-flip; no cartoon pops; no per-letter sounds.

## 8. Narration-aware mixing
- Bed 11 LU (energetic) to 12.6 LU (calm) under the voice in speech regions; duck a further 3-5 dB during words; carve 1.5-4 kHz by 4-6 dB under speech (done by Scorewright).
- Bass: high-pass non-bass stems (`hp` 150-300); sub only where it means something.
- Reverb: longer on pads/strings, short on rhythmic parts; reverb on the motif = memory/distance.
- Master for YouTube/Shorts: -14 LUFS +-0.3, TP <= -1.8 dBFS, `aresample=48000` after `loudnorm`.

## 9. QC questions (answer before delivery)
Does the music match the subject and arc? Does each cue start/stop at a story reason? Does the motif develop? Are hits audible (`rise_db` >= 3) and few? Is narration clear (bed gap, dip)? Is the ending resolved or intentionally open? Would the video lose something without this music? If not, simplify or remove it.

## Sources
Karlin & Wright, *On the Track* (Routledge, 2nd ed.) - spotting, timing, hit points; Berklee Online film-scoring curriculum pages (berklee.edu, online.berklee.edu) - spotting sessions, leitmotif, scoring to picture; EBU R128 / ITU-R BS.1770 (loudness); composer interviews and analyses are summaries of public commentary, not transcriptions.
Added 2026-11-30 (sections 1b-1e): S. McMahon, "Film Scoring Concepts You Need to Know" (Berklee Online Take Note) - hard outs vs tail outs, sync points, size of music vs shot size, fewest themes repeated often; R. Hoffmann, "Scene Change Transition Cues" and "Musical Silence" (robin-hoffmann.com) - no downbeats on the cut, extend a cue over the change, noticeable silence; K. Joseph, "Using Silence in Documentary Scores" (kenjosephmusic.com, 2026) - plan silence in spotting, the first note after silence, contrast, do not comfort too soon; Film Editing Pro, "Music Editing Timing Tips" (2020) - play a scene dry, start music at moments of importance, align the peak; W. Roberts, "What a Film Score Does" (filmmakergenius.com, 2026) - unity, silence as a job; StudioBinder, "What is a Sound Bridge" (2023) - music bridges; Sonilo, "Documentary Music" guide (2026) - cue sheet with in/out per scene, density vs level under narration; F. Leitão, "What Is an Ostinato" (2025) - builds by layering.
