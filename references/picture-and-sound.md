# Score to what changes for the viewer

Use this pass before writing notes and again after mixing. Fit its depth to the request. Keep the existing score.json format. A short passage may need only one decision.

## Establish what is actually there

1. Identify the latest intended cut by path, version, duration and an opening and closing sync point. Distinguish narration, live dialogue, production effects, temp music and already mixed clips. Prefer aligned isolated stems. A composite soundtrack is a reference unless it is explicitly the intended base. Never double its voices or assume muting the entire mix isolates music.
2. Experience the sequence in order with its current sound. Cover the whole piece for a full score, in adjacent windows if necessary. Check the picture alone around key turns to see what a muted viewer understands. Then listen again with picture. Follow gaze, expectation, physical action, the first readable result, the reaction and what carries across the cut. Inspect a moving shot even if the edit detector finds no cut. Scan denser frames around impacts, reveals and tiny UI changes. Use frame presentation timestamps for variable frame rate footage.
3. When available, use video-understanding with frames and audio together. For local review use the helper below and actually present the returned clip to audiovisual tools, or inspect aligned frame sequences and listen to audio over the same interval. Merely creating a file, decoding PCM, reading captions or measuring onsets does not establish what it feels like. Record which parts were viewed and heard. If one modality is unavailable, try another supported local method. State any remaining gap. For storyboards only, provide provisional cues tied to actions, then re-spot on the cut.

## Local review helper

Use Python 3.10+ with ffmpeg and ffprobe on PATH. From the skill directory, using new project folders per audition, for example

    python scripts/scene_review.py cut.mp4 work/before 120 128 --handles 2
    python scripts/scene_review.py cut.mp4 work/after 120 128 --handles 2 --mix out/v1/preview_mix.wav --librosa

The first command keeps the first embedded audio stream if present. The second replaces it entirely with the first audio stream of a full-length mix aligned to picture zero. Use a real editor mix including source effects and creator audio for final approval. preview_mix.wav may contain only narration and score. If the clip is already mixed, inspect it directly without --mix. No automatic gain normalization. Check for delay and equalize perceived dialogue levels before judging alternatives. A clip with no audio is picture-only. An embedded silent track is different from no track.

review.mp4 is a compressed review copy, never a master. window.json records the time origin including handles. Add player time to that origin for approximate source time, then confirm precise sync on the original. Optional --librosa reports strong transient candidates on the picture clock. Speech consonants also create attacks. A pause, glance or slow reveal may have none. Treat a match as a question to investigate. Do not map energy, tempo or cuts directly to emotions. Omit the flag if librosa is unavailable.

## Spot before composing

Keep a concise spotting.md beside score.json. Group shots with one intention. Include meaningful holds and protected dry regions, even if no music or effects are being made there.

| Time and picture evidence | Existing sound to protect | Viewer expectation then change | Musical or sound decision, timing and exit | What would make it fail? |
|---|---|---|---|---|
| Ball misses, soundboard reacts, creator laughs | Actual horn, laugh and room sound | Curiosity becomes recognition that the software timed a joke | Resolve the bed before the attempt. Keep natural audio through the laugh. Re-enter on the editor's reaction if needed | An extra horn obscures which sound was triggered by the demo |
| Tutorial stays still while the learner's hands continue | Paper folds, confusion, small realization | Impatience becomes relief as the viewer sees the two images match | Remove pulse when tutorial stops. Compare dry against one held soft tone released after the folds match | Musical swell announces success before the viewer can verify it |
| Character falls during a confident task | Game cue, deadpan word and badge sound | Confidence collapses into embarrassment | Interrupt the established pulse at loss of footing. Hold through recognition, allow one existing confirmation sound | Riser gives away the fall or added hit obscures the word |
| A door opens but the character keeps smiling | Offscreen floorboard | Audience suspects danger before the character does | Carry a familiar chord through the cut, remove its bass on the look back. Test against bare room tone | Change of genre or horror sting reveals more than the story permits |

These are examples, never a preset. For every important turn, decide whose perspective leads, what the viewer should anticipate and when they should know. Distinguish the physical contact frame, viewer recognition and spoken explanation. Sync literal foley to contact. Let a musical change lead only for deliberate anticipation, land for recognition, or follow for reaction. Counterpoint is useful when the mismatch itself tells the joke. Give a callback a remembered sound with one meaningful change.

Map each scored decision to a cue ID or effect time. In its why, name the observed event, intended effect and musical mechanism. Specify the change in register, orchestration, rhythm, harmony, articulation or space and how it ends. Keep dry decisions in spotting.md. The renderer does not read that file. Respect protected intervals in actual cue boundaries, reverb tails and effects. If there is no useful job for a layer, omit it.

## Listen and revise in context

- Hear the export against picture at normal speed including the run-in and tail. Compare the same passage without the added layer and with it. At the most uncertain turn try a different entry, reduced arrangement or silence. Keep speech equally audible. Prefer the simpler version when the impact is equivalent.
- Ask what the viewer notices first, whether the cue spoils a reveal, masks proof, competes with a consonant, overstates a weak result, or cuts short a reaction. Check headphone/stereo and a quiet mono fold-down when possible. Check audible tails in dry gaps. Technical QC cannot answer these questions.
- Correct the cause, such as an early pickup or lingering reverb, and replay the affected transition. Check the complete final mix for repeated jokes, fatigue, drifting sync and a coherent arc. Note auditioned ranges, a comparison and the chosen revision in spotting.md. Report unresolved limitations honestly.
- Recheck anchors after any recut. If the user requested music only, do not change dialogue, edit timing or source effects. Deliver only requested layers.
