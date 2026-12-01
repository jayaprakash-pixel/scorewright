# Sound design: sound effects, ambience, foley (Scorewright v2)

Read this before you write the `sfx` list. Music tells the audience what to FEEL; sound effects tell them what HAPPENED and WHERE they are. Most videos need fewer effects than an editor first thinks.

**The one test (use it on every event):** say out loud what the sound does - points at something, makes an action physical, places us somewhere, builds or releases tension, lands a reveal, lands a joke. If you cannot name the job, do not add the sound. (Descript, OverseerOS, CreatorsSuite: "every sound effect needs a job you can name; if you can't, cut it".)

## 1. First decision: does this video need SFX, and how many? (`sfx_plan`)
Decide BEFORE spotting, write it in `score.json` as `"sfx_plan": {"level": "...", "why": "..."}`. QC counts the events (ambience beds excluded) against the budget.

| Level | Budget | Typical videos | What is allowed |
|---|---|---|---|
| `none` | 0 | Serious documentary / interview, grief, tragedy, sensitive news, meditation, music video, a talking head with no graphics, any video the user says "no SFX" | Nothing. A room-tone bed is still allowed (it is not an effect). |
| `minimal` | 1 / min (min 2) | Long-form documentary, premium company / product film, testimonial, keynote | Diegetic sound for archive or live action (a door, a crowd, a machine), ambience per location, at most 1-2 accent hits on the biggest reveals |
| `light` | 3 / min (min 4) | Narrated explainer with graphics, tutorial, course lesson, slow product demo | Pop on the key call-outs only (not every caption), UI click when a click is SHOWN, one riser + hit per real reveal |
| `medium` | 6 / min (min 8) | Shorts / Reels explainers with dense motion graphics, screen recordings, whiteboard animation, kids education | UI family on visible UI events, typing under typed text, ding / chime on right answers, error on wrong ones, 2-3 hits |
| `heavy` | 12 / min (min 15) | Comedy and meme edits, cartoon / stickman / puppet animation, gaming montage, fast commentary | Comedy and cartoon family, exaggerated movement sounds, foley on most visible actions - still built as JOKES (section 5), not sprinkled |

How to decide (answer in `why`):
1. **Is there something to hear?** Visible actions, objects, UI, places. A static talking head or a slide with no motion has nothing to sync to -> `none`/`minimal`.
2. **What is the tone?** Serious, sad, dignified -> fewer and only realistic sounds. Playful, comic, kids -> more and stylised.
3. **How dense is the speech?** Continuous dense explanation leaves little room; put effects in the gaps, not on words.
4. **What does the style / house rulebook say?** It wins (e.g. a channel that bans page-flip or whoosh sounds).
5. **Would a viewer notice the silence of a missing sound?** A door that closes in silence breaks immersion -> add it. A slide that changes in silence breaks nothing -> leave it.

## 2. The families (what exists) and the built-in palette
Film sound splits effects into families (Production Expert, Sound Ideas, FilmSound.org, Film Editing Pro):

| Family | What it is | Built-in `type`s | Needs a recording (`sample`) for |
|---|---|---|---|
| **Hard / spot effects** | Visible events in sync: doors, cars, impacts | `thud`, `impact`, `shutter`, `click` | doors, cars, glass, gunshots, engines, machines |
| **Foley** | Body sounds performed to picture: feet, moves (cloth), props | `typing`, `thud` | footsteps, cloth, keys, paper, cups (perform or license; synths sound fake) |
| **Backgrounds / ambience** | The constant sound of a place; not synced | `wind`, `rain`, `rumble`, `crickets` (night) | city, cafe, forest, ocean, office, crowd (walla) |
| **Room tone** | The "silence" of one room; fills dry passages and edits | `room_tone` | location room tone, if the footage has it |
| **Designed / cinematic** | Sounds that do not exist: hits, booms, drones, risers, swells, reverses | `impact`, `boom`, `sub_drop`, `riser`, `swell`, `reverse_hit`, `heartbeat`, `tick` (clock), `glitch` | creature, sci-fi weapon, magic layers |
| **Transitions / motion** | Cover or punctuate movement | `whoosh` (fast object past camera), `reverse_hit` (suck-back), `swell` | - |
| **UI / interface** | Feedback for screen events | `pop`, `click`, `blip`, `ding`, `chime`, `coin`, `notify`, `error`, `typing`, `shutter` | brand UI sounds |
| **Comedy / cartoon** | Exaggerated, onomatopoeic | `boing`, `slide_whistle` (`dir` up/down), `record_scratch`, `honk`, `crickets`, `sparkle` | rimshot (or `gm_drum` snare+crash), splat, bonk, spring |

Built-in sounds and their jobs (`PY SW sfx gallery.wav` renders all of them to audition):

| type | Job (use when) | Do not use when | Start `lu` | Sync point = `t` |
|---|---|---|---|---|
| `pop` | A caption, label, bubble or list item APPEARS and matters | Every caption; dense captions under speech | -9 to -7 | first frame of the element |
| `click` | A click is shown (cursor, button, switch) | No visible click | -9 to -7 | frame of the press |
| `blip` | Counter steps, data point, small UI beep | Long sequences (use one) | -10 to -8 | the step |
| `ding` | Idea, correct answer, "got it" | Sad or serious moment | -8 to -6 | the answer turns right |
| `chime` | Success, unlock, "it works" | More than 1-2 per video | -8 to -6 | the success frame |
| `coin` | Money, price, reward appears | Serious finance loss | -9 to -7 | the number lands |
| `notify` | A message / notification arrives on screen | - | -9 to -7 | the bubble appears |
| `error` | Wrong answer, failure, access denied | Real tragedy | -9 to -7 | the red state |
| `typing` | Text is typed on screen (`dur` = typing time) | Text that fades in (use nothing or `pop`) | -12 to -9 | typing starts |
| `shutter` | Photo, screenshot, freeze frame | - | -9 to -7 | the flash / freeze |
| `thud` | Object lands, book on desk, small fall | Large impacts (use `impact`) | -8 to -5 | contact frame |
| `impact` | THE reveal / turn, a big landing; 2-4 per video max | Every cut; inside dense speech | gap: -3 to 0; speech: <= -6 | the reveal frame |
| `boom` / `sub_drop` | Weight under a title or reveal | Phones lose < 100 Hz: layer a `thud`/`click` on top | -6 to -3 | the reveal |
| `riser` / `swell` | Build INTO a reveal; ENDS on `t` | Without a payoff at `t` | -10 to -6 | the moment it resolves |
| `reverse_hit` | Suck-back into a cut or a new music cue; ENDS on `t` | Repeatedly | -9 to -6 | the cut |
| `whoosh` | A fast object or camera passes the lens; PEAK on `t` | Page turns, plain cuts, slide changes (house rule: never as a transition sound) | -10 to -7 | the object at frame centre |
| `heartbeat` | Tension, fear, body | Comedy | -10 to -6 | beat aligned to a cut or a word gap |
| `tick` | Clock, countdown, time pressure (repeat it) | - | -12 to -9 | each second / beat |
| `glitch` | Digital error, hack, corrupted data | Clean UI | -9 to -6 | the glitch frame |
| `rumble` | Earthquake, engine room, distant threat (bed) | Under speech louder than -25 | -28 to -22 | scene start, with fades |
| `wind` / `rain` | Exterior place, weather, loneliness (bed) | Indoor scenes | -30 to -24 | scene start, with fades |
| `room_tone` | Dry passages, between music cues, under edits | - | -38 to -30 | the whole passage |
| `crickets` | Awkward silence (comedy) / night exterior | Serious | -14 to -10 (comedy) | after the line that falls flat |
| `boing` / `honk` / `slide_whistle` / `record_scratch` | Cartoon jokes (section 5) | Documentary, premium, serious | -8 to -5 | the punchline frame |
| `sparkle` | Magic, something precious or new is revealed | Serious tech claims | -10 to -7 | the reveal |
| `sample` | Everything real (doors, feet, crowds, vehicles, animals, nature, weapons) | Unknown licence | per family | `sync` = sound's own sync offset |

`lu` = loudness of the sound's loudest 400 ms relative to the narration (LU). Ambience beds use their integrated loudness. Without a voice file the reference is `target_lufs + bed_lu_under_voice` (where a voice would sit), so one set of numbers works for both.

## 3. Spotting the SFX (timing)
1. **List the events** from `contact.jpg`, `facts.json` (`scene_cuts`, `fps`), the storyboard and the timed words: every visible action, every element that appears, every place change, every reveal or joke.
2. **Apply the one test** (top). Strike every event without a named job. Then apply the `sfx_plan` budget: keep the events that carry the story.
3. **Find the exact sync time.** Sync to the FRAME: `t = frame / fps`. Read the frame from the picture, not from a guess.
   - Hard effects, foley, UI, pops: on the first frame of contact / appearance.
   - Sound may be a little LATE but never EARLY: viewers notice sound 45 ms early but accept up to 125 ms late (ITU-R BT.1359). When in doubt, 1 frame late, never early.
   - `riser`, `swell`, `reverse_hit` END on `t` (they build into the moment). `whoosh` PEAKS on `t`. A stinger / hit LANDS on `t`.
   - "A riser builds toward a cut; a whoosh covers one; a stinger lands on it" (Vinc / Epidemic Sound definitions).
4. **Make room.** Put important effects in speech gaps. Under a word, an effect fights the word; move it to the word gap or lower it to <= -6 LU. Pair a big hit with a music `ride` dip or a planned music drop-out (`craft.md` 1b) so it lands in clean air.
5. **Silence is sound design.** A deliberate drop-out before a punchline or key line is often stronger than an effect.

## 4. Mixing the SFX
- **Priority:** voice > important SFX > music > ambience. Every layer is judged against the one above it.
- **Under speech:** events <= -6 LU under the voice (QC fails at > -4). In speech gaps a hit may reach 0 LU; never louder than the narration.
- **Ambience** sits 25-30 LU under the voice; room tone 30-38. Fade ambience in/out (`fade_in`/`fade_out` 0.5-1.5 s); never hard-cut a bed.
- **Sound bridge:** start the next scene's ambience 0.5-1 s BEFORE the picture cut (an L/J-cut of sound) so the place change feels motivated.
- **Keep the voice band clear:** under words, high-pass or low-pass effects away from 1.5-4 kHz (`hp`, `lp`), or keep them short.
- **Phones:** small speakers lose < 120 Hz. A sub hit alone vanishes on a phone - layer a mid transient (`thud`, `click`, `impact`) at the same `t`.
- **Layering:** a convincing hit = transient (click / snap) + body (thud / impact) + tail (reverb / boom). Put 2-3 events at the same `t` with different `lu`.
- **Pan** small (-0.3..0.3) to follow screen position; keep hits centred.
- **Reverb** (`reverb` 0-1) puts an effect into the music's space; dry = close, in the viewer's face.

## 5. Comedy and cartoon timing (Boom Box Post / SoundGirls, Sonilo)
- **A single funny sound is almost never funny.** It is a punchline without a setup. Build a sonic JOKE: introduction (the sound that starts the gag, e.g. a whistle as an object flies) -> setup (contrasting sounds that build anticipation, often rising in pitch) -> punchline (the sound that resolves it, often a callback to the intro) -> optional tag (one last small sound on a reaction).
- **Place the punchline at RECOGNITION** (the first frame the audience gets it), not on the nearest cut. Test three placements: on the action, 1-2 frames before, 2-4 frames after; keep the one that preserves the setup.
- **Silence before** the punchline builds anticipation; a clean stop after it leaves room for the laugh. Pull the music out under the gag.
- **Scale mismatch is the joke:** a huge hit on a tiny eyebrow raise works because it is wrong - once.
- **Repetition creates a signature; automatic repetition kills it.** Reserve a recurring sound for one meaning; vary it (`semi` +-1-3, shorter, quieter) or leave it out once. Count the whole video, not one scene.
- Captions must not reveal the punchline word before the sound lands.
- Never make an accent, a language, a ceremony or a group the joke.

## 6. Repetition, identity, variety
- A small, consistent palette (the same pop, the same ding) becomes the channel's sound identity. A new random sound every time is noise.
- Do not put the same effect on every cut or every caption: viewers stop hearing it, then start skipping the channel.
- QC warns when one type occurs 4 times within 30 s (typing, tick, heartbeat excepted).
- Vary repeated effects with `semi` (+-1-2 semitones) and level (+-2 LU).

## 7. Real recordings (`sample`) and licences
Synthesised effects cover UI, designed, comedy and simple ambience. For real-world sounds (doors, footsteps, crowds, vehicles, animals, water, weapons) use a licensed recording:
`{"type": "sample", "file": "sfx/door_slam.wav", "t": 12.4, "sync": 0.08, "trim": [0, 1.2], "lu": -6, "why": "...", "source": "Freesound #12345 by X, CC0"}`
- `sync` = seconds into the file where the sync point is (the slam), so the slam lands on `t`. `loop` + `dur` tile an ambience; set `"ambience": true` on beds so they do not count as events.
- Write the source and licence in `source` on every sample. Keep a credits line for every CC BY sound.

| Source | Licence | Commercial / monetised video | Credit |
|---|---|---|---|
| Freesound | per sound: CC0, CC BY, CC BY-NC (old: Sampling+) | CC0 and CC BY yes; **CC BY-NC no** | CC BY: title, author, link, licence, "edited" |
| Sonniss GDC Game Audio Bundles | house licence, royalty-free | yes, unlimited projects | not required; **no AI/ML training**, no resale as a library |
| YouTube Audio Library | YouTube terms | yes ON YOUTUBE (no Content ID claims) | some items need attribution; check before other platforms |
| BBC Sound Effects (RemArc) | personal / educational / research only | **no** - buy a licence | required |
| NASA audio | mostly public domain (US) | yes, without implying endorsement; logos are not free | credit NASA |
| Own recordings | yours | yes | - |

Never use ripped meme sounds, film / TV / game rips or copyrighted songs, even for a second. Filter Freesound to CC0 + CC BY before searching for a commercial project.

## 8. DON'T
- No sound without a named job; no effect on every cut, caption or slide.
- No whoosh / swish / page-flip as a transition sound (house rule); whoosh only for a visible fast pass, if the style allows it.
- No effect louder than the narration; no effect on top of a key word.
- No comedy sounds in serious, sad or dignified content; no comic effect without a setup.
- No sub-only hit (it disappears on phones); no hard-cut ambience.
- No effect from an unknown or non-commercial source in a monetised or client video.

## 9. QC (qc.json)
`sfx` (each event: `lu_vs_voice` measured on the event alone, `in_speech`, `ambience`), `sfx_count` vs `sfx_budget`, `sfx_per_min`; checks `sfx_plan_ok` (plan declared, count inside budget) and `sfx_under_voice` (no event inside speech louder than -4 LU); `warnings` for over-budget, loud-in-speech, loud ambience and repetition. `hits[].rise_db` >= 3 applies to impacts / thuds / reveal hits; soft UI sounds may read lower.

## Sources (read 2026-12-01)
CreatorsSuite, "Sound Design for YouTube Videos: Music, SFX and Levels" (2026) - layer order, named-job test, density by format, music 18-24 dB under narration in plain editors; Bensound, "A Creator's Guide to SFX" (2026) - SFX families, avoid overuse, match the content style; Vinc, "Types of Sound Effects in Film" (2026, citing Production Expert, Sound Ideas, FilmSound.org, Sound On Sound) - hard effects, foley (feet/moves/props), backgrounds, walla, room tone, designed effects, stingers, "a riser builds toward a cut; a whoosh covers one; a stinger lands on it", stingers sparingly; Film Editing Pro, "A Video Editor's Guide to Sound Design" (2014) - hits, drones, whooshes, swells, rises, suckbacks/reverses and their uses; Sonilo, "Funny Sound Effects for Videos: How to Time the Joke" (2026) - recognition point, silence around the gag, three-placement test, repetition, captions; Kate Finan (Boom Box Post) via SoundGirls, "3 Easy Steps to Cutting Classic Cartoon Sound Effects" - joke anatomy intro/setup/punchline/tag; ITU-R BT.1359-1 (via ITU, Wikipedia) - A/V sync detectability +45 ms early / -125 ms late; Mubert, "Free Sound Effects for Video: Libraries and Licences" (2026) - Freesound, BBC RemArc, Sonniss GDC, YouTube Audio Library, NASA licence terms; Google search summaries of OverseerOS, HookSounds and Epidemic Sound guides - attention cues, room tone, avoid repetitive transition sounds.
