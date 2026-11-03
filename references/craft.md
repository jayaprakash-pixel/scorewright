# Scoring craft - the decisions Claude makes

## 1. Spotting (where music lives)
- Watch first, then mark: **in** (where music starts), **out**, **hit points** (a reveal, a turn word, a cut that matters), **holds** (silence on purpose).
- Start music where a question is asked or a world opens. Stop before an important line, so that the line lands in clean air. A 0.3-0.6 s gap before a turn is stronger than an impact.
- A cue = one musical idea with one tempo. Change the cue at a story turn, not at every cut.
- Hit only the 2-4 moments that carry the story. Hitting everything is "mickey-mousing" and cheapens it.
- Speech-dense explanation: lower density (fewer layers, longer notes, no melody in the 1-4 kHz voice band). Gaps and visual-only shots: the music may speak.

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
