"""Scorewright - render a Claude-written film score (score.json) to stems, a mix, MIDI and a QC report.
Claude makes every creative decision in score.json; this file only executes it.

  python scorewright.py analyze <video> <outdir> [--words words.json] [--voice voice.wav] [--step 2] [--scene 0.3]
  python scorewright.py fit <t1> <t2> ... [--bpm 50:150] [--bar 4]       # tempo grids that land hit times on beats/bars
  python scorewright.py render <score.json> <outdir>                    # stems + full + midi + preview + qc
  python scorewright.py qc <outdir>                                     # re-run QC on a render folder
  python scorewright.py doctor                                          # check fluidsynth, soundfont, aac, ffmpeg
  python scorewright.py sfx <out.wav> [type ...]                        # audition the built-in sound effects

Engines: gm (FluidSynth + GeneralUser GS, sampled), gm_drum (GM/GS kits), aac (audio-as-code voices, synthesised),
sfx (numpy sound design). Format: references/score-format.md.
"""
import sys, os, json, subprocess, argparse, re, shutil, tempfile, math, zlib
import numpy as np, soundfile as sf, pretty_midi, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
from pedalboard import Pedalboard, Reverb, HighpassFilter, LowpassFilter, Limiter

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try: CFG = json.load(open(os.path.join(SKILL, "config.json"), encoding="utf-8"))  # optional, git-ignored
except (OSError, ValueError): CFG = {}

def tool(key, exe, default=None):
    """Tool path: env SCOREWRIGHT_<KEY> > config.json > next to this Python > PATH > default."""
    p = os.environ.get("SCOREWRIGHT_" + key.upper()) or CFG.get(key)
    if p: return p
    if exe:
        near = os.path.join(os.path.dirname(sys.executable), exe + (".exe" if os.name == "nt" else ""))
        if os.path.exists(near): return near
        return shutil.which(exe) or default or exe
    return default

FLUID = tool("fluidsynth", "fluidsynth")
AAC = tool("aac", "aac")
SF2 = tool("sf2", None, os.path.join(SKILL, "soundfonts", "GeneralUser-GS.sf2"))
SR = 48000
METER = pyln.Meter(SR)

# ------------------------------------------------------------------ theory
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
MODES = dict(major=[0, 2, 4, 5, 7, 9, 11], ionian=[0, 2, 4, 5, 7, 9, 11], dorian=[0, 2, 3, 5, 7, 9, 10],
             phrygian=[0, 1, 3, 5, 7, 8, 10], lydian=[0, 2, 4, 6, 7, 9, 11], mixolydian=[0, 2, 4, 5, 7, 9, 10],
             minor=[0, 2, 3, 5, 7, 8, 10], aeolian=[0, 2, 3, 5, 7, 8, 10], locrian=[0, 1, 3, 5, 6, 8, 10],
             harmonic_minor=[0, 2, 3, 5, 7, 8, 11], melodic_minor=[0, 2, 3, 5, 7, 9, 11],
             phrygian_dominant=[0, 1, 4, 5, 7, 8, 10], whole_tone=[0, 2, 4, 6, 8, 10],
             pent_major=[0, 2, 4, 7, 9], pent_minor=[0, 3, 5, 7, 10], chromatic=list(range(12)))
ROMAN = ["vii", "iii", "vi", "iv", "ii", "v", "i"]
RN = dict(i=0, ii=1, iii=2, iv=3, v=4, vi=5, vii=6)

def pc_of(name):  # "F#" -> 6
    return (PC[name[0].upper()] + name[1:].count("#") - name[1:].count("b")) % 12

def note_num(x):  # "D4" / 62 -> 62
    if isinstance(x, (int, float)): return int(x)
    m = re.fullmatch(r"([A-Ga-g][#b]*)(-?\d)", x.strip())
    if not m: raise ValueError(f"bad note {x!r}")
    return 12 * (int(m.group(2)) + 1) + pc_of(m.group(1))

class Key:
    def __init__(self, tonic, mode):
        self.t, self.sc = pc_of(tonic), MODES[mode]
    def deg(self, d, octave=4):  # scale degree (0 = tonic, may be negative / > len) -> midi
        n = len(self.sc); return 12 * (octave + 1) + self.t + self.sc[d % n] + 12 * (d // n)
    def chord(self, sym):
        """Roman numeral -> semitone offsets from the tonic. Case = quality for chromatic (b/#) or non-heptatonic;
        diatonic otherwise. Suffixes: 7 maj7 sus2 sus4 add9 dim + 5 (power). 'N' = no chord."""
        if sym in ("N", "-", ""): return []
        m = re.fullmatch(r"([b#]?)(vii|iii|vi|iv|ii|v|i|VII|III|VI|IV|II|V|I)(.*)", sym)
        if not m: raise ValueError(f"bad chord {sym!r}")
        acc, rn, suf = m.groups(); d = RN[rn.lower()]; up = rn.isupper()
        if acc or len(self.sc) != 7:
            root = (MODES["major"][d] if acc else self.sc[d % len(self.sc)]) + (1 if acc == "#" else -1 if acc == "b" else 0)
            tri = [0, 4, 7] if up else [0, 3, 7]
            ch = [root + i for i in tri]
            sev = root + (11 if "maj7" in suf else 10)
        else:
            ch = [self.sc[d] + 0, self.sc[(d + 2) % 7] + 12 * ((d + 2) // 7), self.sc[(d + 4) % 7] + 12 * ((d + 4) // 7)]
            sev = self.sc[(d + 6) % 7] + 12 * ((d + 6) // 7)
            if "maj7" in suf: sev = ch[0] + 11
        if "dim" in suf: ch = [ch[0], ch[0] + 3, ch[0] + 6]
        if "+" in suf: ch = [ch[0], ch[0] + 4, ch[0] + 8]
        if "sus2" in suf: ch[1] = ch[0] + 2
        if "sus4" in suf: ch[1] = ch[0] + 5
        if suf.strip() == "5": ch = [ch[0], ch[0] + 7]
        if "7" in suf: ch.append(sev)
        if "add9" in suf: ch.append(ch[0] + 14)
        return ch

def voice_lead(offsets, tonic_pc, prev, octave):
    """Place chord tones near the previous voicing (smooth inner voices)."""
    if not offsets: return []
    if not prev:
        base = 12 * (octave + 1) + tonic_pc
        return sorted(base + o for o in offsets)
    c = float(np.mean(prev)); out = []
    for o in offsets:
        p = 12 * (octave + 1) + tonic_pc + o
        p += 12 * round((c - p) / 12)
        while p in out: p += 12
        out.append(p)
    return sorted(out)

GM = dict(piano=0, bright_piano=1, epiano=4, harpsichord=6, celesta=8, glockenspiel=9, music_box=10, vibraphone=11,
          marimba=12, xylophone=13, tubular_bells=14, organ=19, accordion=21, nylon_guitar=24, steel_guitar=25,
          clean_guitar=27, acoustic_bass=32, finger_bass=33, fretless_bass=35, synth_bass=38, violin=40, viola=41,
          cello=42, contrabass=43, tremolo_strings=44, pizzicato=45, harp=46, timpani=47, strings=48, slow_strings=49,
          synth_strings=50, choir=52, oohs=53, synth_voice=54, trumpet=56, trombone=57, tuba=58, muted_trumpet=59,
          horn=60, brass=61, synth_brass=62, alto_sax=65, oboe=68, english_horn=69, bassoon=70, clarinet=71,
          piccolo=72, flute=73, recorder=74, pan_flute=75, shakuhachi=77, whistle=78, ocarina=79, lead_square=80,
          lead_saw=81, pad_newage=88, pad_warm=89, pad_poly=90, pad_choir=91, pad_bowed=92, pad_metal=93,
          pad_halo=94, pad_sweep=95, fx_rain=96, fx_soundtrack=97, fx_crystal=98, fx_atmosphere=99, fx_brightness=100,
          fx_goblins=101, fx_echoes=102, fx_scifi=103, sitar=104, koto=107, kalimba=108, taiko=116, melodic_tom=117,
          synth_drum=118, reverse_cymbal=119)
DRUM = dict(kick=36, kick2=35, rim=37, snare=38, clap=39, snare2=40, tom_floor=41, tom_low=45, tom_mid=47, tom_high=50,
            hat=42, pedal_hat=44, open_hat=46, crash=49, ride=51, china=52, ride_bell=53, tambourine=54, splash=55,
            cowbell=56, crash2=57, bongo_hi=60, bongo_lo=61, conga_hi=63, conga_lo=64, timbale=65, cabasa=69,
            shaker=70, claves=75, woodblock=76, triangle=81, open_triangle=81)
STEMS = ["perc", "bass", "atmos", "melodic", "sfx"]
STEM_ALIAS = dict(percussion="perc", drums="perc", atmosphere="atmos", pad="atmos", harmony="melodic", melody="melodic")

# ------------------------------------------------------------------ score -> notes
def beats(cue, v):
    """Beat position inside a cue. 's:12.3' = absolute seconds (for word-time sync)."""
    if isinstance(v, str) and v.startswith("s:"): return (float(v[2:]) - cue["start"]) * cue["bpm"] / 60
    return float(v)

def chord_spans(cue, key):
    prog = cue.get("progression") or [["i", cue.get("meter", 4)]]
    total = (cue["end"] - cue["start"]) * cue["bpm"] / 60
    spans, b, i = [], 0.0, 0
    while b < total:
        sym, ln = prog[i % len(prog)]; spans.append((b, b + ln, sym)); b += ln; i += 1
        if not cue.get("loop_progression", True) and i >= len(prog): spans.append((b, total, prog[-1][0])); break
    return spans

def motif_notes(m, tr):
    """motif = [[degree|null, beats, (vel)], ...]; transforms: invert retro augment diminish transpose:n."""
    m = [list(x) for x in m]
    for tf in tr.get("transform", []):
        if tf == "invert": m = [[None if x[0] is None else -x[0]] + x[1:] for x in m]
        elif tf == "retro": m = m[::-1]
        elif tf == "augment": m = [[x[0], x[1] * 2] + x[2:] for x in m]
        elif tf == "diminish": m = [[x[0], x[1] / 2] + x[2:] for x in m]
        elif tf.startswith("transpose:"): k = int(tf.split(":")[1]); m = [[None if x[0] is None else x[0] + k] + x[1:] for x in m]
    return m

def track_notes(score, cue, tr, key):
    """-> list of (start_beat, dur_beats, midi, vel01)."""
    play, oc, v0 = tr.get("play", "notes"), tr.get("octave", 4), tr.get("vel", 0.7)
    out, prev = [], []
    spans = chord_spans(cue, key)
    if play == "notes":
        for n in tr["notes"]:
            out.append((beats(cue, n[0]), float(n[2]), note_num(n[1]), n[3] if len(n) > 3 else v0))
    elif play == "drums":
        bar = tr.get("bar", cue.get("meter", 4)); total = (cue["end"] - cue["start"]) * cue["bpm"] / 60
        for name, hits in tr["pattern"].items():
            num = DRUM[name] if name in DRUM else int(name)
            if isinstance(hits, str): step = dict(whole=bar, half=2, quarters=1, eighths=.5, sixteenths=.25, triplets=1/3)[hits]; hits = list(np.arange(0, bar, step))
            for b0 in np.arange(0, total, bar):
                for h in hits:
                    hv = h if isinstance(h, list) else [h, v0]
                    out.append((b0 + hv[0], .25, num, hv[1]))
    elif play == "motif":
        m = motif_notes(score["motifs"][tr["motif"]], tr)
        at = [beats(cue, a) for a in tr.get("at", [0])]
        if "every" in tr:
            end_b = beats(cue, tr["to"]) if "to" in tr else (cue["end"] - cue["start"]) * cue["bpm"] / 60
            at = list(np.arange(at[0], end_b, tr["every"]))
        for a in at:
            b = a
            for x in m:
                d, ln = x[0], x[1]
                if d is not None: out.append((b, ln * tr.get("legato", .95), key.deg(d + tr.get("degree", 0), oc), x[2] if len(x) > 2 else v0))
                b += ln
    else:
        for s, e, sym in spans:
            offs = key.chord(sym)
            if not offs: prev = []; continue
            if play == "chords":
                vo = voice_lead(offs, key.t, prev, oc); prev = vo
                hits = tr.get("rhythm", [0]); hits = [h for h in hits if s + h < e]
                for j, h in enumerate(hits):
                    end = s + (hits[j + 1] if j + 1 < len(hits) else e - s)
                    for p in vo: out.append((s + h, (end - s - h) * tr.get("legato", .98), p, v0))
            elif play in ("arp", "pulse"):
                vo = voice_lead(offs, key.t, prev, oc); prev = vo
                rate = tr.get("rate", .5)
                if play == "arp":
                    seq = vo + [p + 12 for p in vo] * (tr.get("octaves", 1) - 1)
                    shape = tr.get("shape", "up")
                    if shape == "down": seq = seq[::-1]
                    elif shape == "updown": seq = seq + seq[-2:0:-1]
                else:
                    seq = [vo[min(i, len(vo) - 1)] for i in tr.get("tones", [0])]
                for k, b in enumerate(np.arange(s, e, rate)):
                    if play == "pulse":
                        for p in seq: out.append((b, rate * tr.get("legato", .6), p, v0 * (1.15 if (b - s) % cue.get("meter", 4) == 0 else 1)))
                    else: out.append((b, rate * tr.get("legato", .9), seq[k % len(seq)], v0))
            elif play == "bass":
                root = 12 * (oc + 1) + key.t + offs[0]
                for j, h in enumerate(r := tr.get("rhythm", [0])):
                    if s + h >= e: continue
                    ln = (r[j + 1] if j + 1 < len(r) else e - s) - h
                    out.append((s + h, ln * tr.get("legato", .95), root, v0))
            elif play == "drone":
                root = 12 * (oc + 1) + key.t + offs[0]
                for p in [root] + ([root + 7] if tr.get("fifth", True) else []): out.append((s, (e - s) * 1.0, p, v0))
    # window, dynamics, humanize
    fr, to = beats(cue, tr.get("from", 0)), beats(cue, tr.get("to", 1e9))
    out = [(b, min(d, to - b), p, v) for b, d, p, v in out if fr <= b < to and d > 0]
    if "cresc" in tr:  # [v_start, v_end] across the window
        c0, c1 = tr["cresc"]; lo = fr; hi = min(to, (cue["end"] - cue["start"]) * cue["bpm"] / 60)
        out = [(b, d, p, v * (c0 + (c1 - c0) * (b - lo) / max(hi - lo, 1e-6))) for b, d, p, v in out]
    rng = np.random.default_rng(zlib.crc32(f"{cue['id']}/{tr['name']}".encode()))
    h = tr.get("human", .3)
    out = [(max(0, b + rng.normal(0, .012 * h) * cue["bpm"] / 60), d, p + 12 * tr.get("shift_oct", 0), float(np.clip(v + rng.normal(0, .05 * h), .05, 1))) for b, d, p, v in out]
    return out

# ------------------------------------------------------------------ engines
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: raise RuntimeError(f"{cmd[0]} failed: {r.stderr[-800:]}")
    return r

def to_stereo(x):
    return np.stack([x, x], 1) if x.ndim == 1 else x[:, :2]

def render_gm(notes, bpm, prog, drum, tmp, tag):
    pm = pretty_midi.PrettyMIDI(); ins = pretty_midi.Instrument(program=prog, is_drum=drum)
    spb = 60 / bpm; end = 0
    for b, d, p, v in notes:
        s = b * spb; e = s + max(d * spb, .05); end = max(end, e)
        ins.notes.append(pretty_midi.Note(int(np.clip(v * 127, 1, 127)), int(p), s, e))
    ins.control_changes.append(pretty_midi.ControlChange(7, 100, 0)); ins.control_changes.append(pretty_midi.ControlChange(91, 0, 0))
    ins.control_changes.append(pretty_midi.ControlChange(1, 0, end + 4.0))     # keep the player alive for release tails
    pm.instruments.append(ins); mid = os.path.join(tmp, tag + ".mid"); wav = os.path.join(tmp, tag + ".wav")
    pm.write(mid)
    run([FLUID, "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.5", "-r", str(SR), "-F", wav, SF2, mid])
    x, sr = sf.read(wav, dtype="float32"); return to_stereo(x)

def render_aac(notes, bpm, inst, tone, tmp, tag):
    tot = max((b + d for b, d, *_ in notes), default=1) + 8
    sc = {"schema_version": "1", "title": tag, "bpm": float(bpm), "beats": float(math.ceil(tot)), "sample_rate": SR, "seed": 7,
          "master_gain": 1.0, "tracks": [{"name": tag, "instrument": inst, "gain": 1.0, "pan": 0.0, "tone": tone,
          "notes": [{"pitch": pretty_midi.note_number_to_name(int(p)), "start": round(b, 4), "duration": round(max(d, .05), 4),
                     "velocity": round(float(v), 3), "release_seconds": None, "articulation": None} for b, d, p, v in notes]}]}
    js = os.path.join(tmp, tag + ".json"); wav = os.path.join(tmp, tag + ".wav")
    json.dump(sc, open(js, "w")); run([AAC, "render", js, "-o", wav, "--format", "float32", "--no-normalize"])
    x, sr = sf.read(wav, dtype="float32"); x = to_stereo(x)
    return x if sr == SR else resample_poly(x, SR, sr, axis=0).astype(np.float32)

# --- sound design (numpy; adapted from vox make_music.py, which stays untouched)
rng_sfx = np.random.default_rng(11)
def _t(d): return np.arange(int(d * SR)) / SR
def _f(x, f, typ="low", o=2):
    w = np.clip(np.asarray(f, float) / (SR / 2), 1e-4, .99); w = float(w) if w.size == 1 else w
    return sosfilt(butter(o, w, typ, output="sos"), x)
def sfx_impact(d=2.2, **k):
    t = _t(d); f = 32 + 55 * np.exp(-t / .07); sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .6)
    body = _f(rng_sfx.normal(0, 1, len(t)), 1800) * np.exp(-t / .25) * .35
    return np.tanh(1.4 * (sub + body))
def sfx_boom(d=3.0, **k):
    t = _t(d); f = 45 * np.exp(-t / 1.5) + 28; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .9) * np.minimum(t / .004, 1)
def sfx_sub_drop(d=1.6, **k):
    t = _t(d); f = 90 * np.exp(-t / .35) + 30; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .7) * np.minimum(t / .01, 1)
def sfx_riser(d=2.0, **k):  # filtered-noise swell + rising tone, ends exactly at t
    t = _t(d); kk = t / d; n = rng_sfx.normal(0, 1, len(t)); out = np.zeros_like(t); seg = int(.04 * SR)
    for i in range(0, len(t), seg):
        fc = 300 * 15 ** kk[i]; out[i:i + seg] = _f(n[i:i + seg + 1500], [fc * .7, min(fc * 1.4, 16000)], "band")[:len(out[i:i + seg])]
    return (out * .6 + .1 * np.sin(2 * np.pi * np.cumsum(150 * 4 ** kk) / SR)) * kk ** 2
def sfx_swell(d=2.5, **k):  # dark tonal swell (no hiss, not a whoosh)
    t = _t(d); kk = t / d; base = 55.0 * 2 ** (k.get("semi", 0) / 12)
    x = sum(np.sin(2 * np.pi * base * h * t + rng_sfx.uniform(0, 6)) / h for h in (1, 2, 3, 4.01, 6))
    out = np.zeros_like(x); seg = int(.04 * SR)
    for i in range(0, len(x), seg): out[i:i + seg] = _f(x[max(0, i - 2000):i + seg], 400 + 2500 * kk[i] ** 2)[-len(x[i:i + seg]):]
    return out * kk ** 2.5
def sfx_heartbeat(d=1.0, **k):
    t = _t(d); thump = lambda o: np.sin(2 * np.pi * 50 * (t - o)) * np.exp(-np.clip(t - o, 0, None) / .07) * (t >= o)
    return thump(0) + .7 * thump(.28)
def sfx_tick(d=.08, **k):
    t = _t(d); return _f(rng_sfx.normal(0, 1, len(t)), [2000, 6000], "band") * np.exp(-t / .006) * .8
def sfx_glitch(d=.35, **k):
    t = _t(d); x = np.sign(np.sin(2 * np.pi * rng_sfx.choice([220, 440, 880, 1760]) * t)) * (rng_sfx.random(len(t)) > .3)
    x = np.repeat(x[::24], 24)[:len(t)]; return _f(x, 6000) * (np.sin(2 * np.pi * 18 * t) > 0) * .5
# v2 palette (references/sound-design.md says WHEN each one is right). All deterministic, mono, peak-normalised later.
_st = lambda k: 2 ** (k.get("semi", 0) / 12)
def _sweep(f, t): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)
def _bell(t, f0, tau=.6, parts=((1, 1), (2.76, .5), (5.4, .25), (8.93, .12))):
    return sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * r ** .5 / tau) for r, a in parts) * np.minimum(t / .002, 1)
def _at(t, o, x):  # place signal x starting at o seconds inside a buffer of len(t)
    y = np.zeros_like(t); i = int(o * SR); n = min(len(x), len(y) - i); y[i:i + n] = x[:n]; return y
def _bands(n, edges=(500, 1500, 4000)):  # fixed filter bank, mixed with time-varying weights (no zipper noise)
    lo, m1, m2 = edges; return [_f(n, lo), _f(n, [lo, m1], "band"), _f(n, [m1, m2], "band"), _f(n, m2, "high")]
def sfx_pop(d=.14, **k):      # caption / list item / bubble appears
    t = _t(d); s = _st(k); return _sweep((300 + 700 * np.exp(-t / .015)) * s, t) * np.exp(-t / .03) * np.minimum(t / .001, 1)
def sfx_click(d=.05, **k):    # UI click, cursor, button
    t = _t(d); n = rng_sfx.normal(0, 1, len(t)); c = lambda o, a: _at(t, o, _f(n, [2500, 9000], "band") * np.exp(-t / .002) * a)
    return c(0, 1) + c(.012, .45)
def sfx_blip(d=.09, **k):     # UI beep, data point, counter step
    t = _t(d); return np.tanh(3 * np.sin(2 * np.pi * 1200 * _st(k) * t)) * np.minimum(t / .002, 1) * np.exp(-t / .03) * .6
def sfx_ding(d=1.4, **k):     # idea, correct answer, notification bell
    return _bell(_t(d), 1320 * _st(k), .5)
def sfx_chime(d=1.4, **k):    # success / unlock / "it works": two rising bell notes
    t = _t(d); s = _st(k); return _bell(t, 1047 * s, .45) * .8 + _at(t, .12, _bell(t, 1568 * s, .5))
def sfx_coin(d=.8, **k):      # money, price, reward
    t = _t(d); s = _st(k); return _bell(t, 1976 * s, .12) * .7 + _at(t, .07, _bell(t, 2637 * s, .3))
def sfx_notify(d=.8, **k):    # message arrives, phone ping
    t = _t(d); s = _st(k); return sum(_at(t, o, _bell(t, f * s, .2)) for o, f in ((0, 880), (.08, 1109), (.16, 1319)))
def sfx_error(d=.4, **k):     # wrong answer, failure, denied
    t = _t(d); s = _st(k); buzz = lambda f, l: np.tanh(4 * np.sin(2 * np.pi * f * s * t)) * (t < l)
    return _f(buzz(220, .13) + _at(t, .17, buzz(185, .16)), 3000) * .5
def sfx_typing(d=1.5, **k):   # keyboard typing under on-screen text; dur = how long
    t = _t(d); y = np.zeros_like(t); o = 0.0; n = rng_sfx.normal(0, 1, int(.03 * SR)); tt = _t(.03)
    while o < d - .03:
        space = rng_sfx.random() < .12; band = [400, 2500] if space else [1500, 6500]
        y += _at(t, o, _f(n, band, "band") * np.exp(-tt / (.006 if space else .003)) * rng_sfx.uniform(.5, 1)); o += rng_sfx.uniform(.06, .16)
    return y
def sfx_shutter(d=.25, **k):  # photo taken, screenshot, freeze frame
    t = _t(d); n = rng_sfx.normal(0, 1, len(t)); cl = lambda o: _at(t, o, _f(n, [1500, 8000], "band") * np.exp(-t / .003))
    return cl(0) + .5 * _at(t, .01, _f(n, [800, 4000], "band") * np.exp(-t / .02)) + .8 * cl(.07)
def sfx_thud(d=.5, **k):      # object lands, book on desk, body falls (small)
    t = _t(d); return np.tanh(1.5 * (_sweep(70 * np.exp(-t / .3) + 45, t) * np.exp(-t / .08) + _f(rng_sfx.normal(0, 1, len(t)), 400) * np.exp(-t / .03) * .6))
def sfx_whoosh(d=.8, **k):    # fast object past camera ONLY (peak lands on t). Not for page turns / plain cuts.
    t = _t(d); p = .6 * d; b = np.exp(-((t - p) / (d / 5)) ** 2); L = _bands(rng_sfx.normal(0, 1, len(t)))
    return (L[0] * (1 - b) * .5 + L[1] * b + L[2] * b ** 2 + L[3] * b ** 3 * .5) * b
def sfx_reverse_hit(d=1.2, **k):  # "suck-back" into a moment; ENDS on t
    x = (_bell(_t(d), 330 * _st(k), .4) + .6 * sfx_impact(d))[::-1]; return x * (_t(d) / d) ** 1.5
def sfx_rumble(d=4.0, **k):   # earthquake, engine room, distant threat (sustained low)
    t = _t(d); return _f(rng_sfx.normal(0, 1, len(t)), 120) * 3 * (.7 + .3 * np.sin(2 * np.pi * .3 * t)) + .4 * np.sin(2 * np.pi * 38 * t)
def sfx_wind(d=8.0, **k):     # exterior, desert, height, loneliness (ambience)
    t = _t(d); L = _bands(rng_sfx.normal(0, 1, len(t)), (300, 900, 2500)); g = .5 + .5 * np.sin(2 * np.pi * .11 * t + 1)
    return (L[0] * (1 - g) + L[1] * g + L[2] * g ** 3 * .4) * (.6 + .4 * np.sin(2 * np.pi * .07 * t))
def sfx_rain(d=8.0, **k):     # rain ambience (hiss bed + drops)
    t = _t(d); y = _f(_f(rng_sfx.normal(0, 1, len(t)), 6000), 400, "high") * .25; k5 = _t(.005)
    for f in (1900, 2700, 3600, 4800):   # drops at four pitches, so no single tonal line
        dr = np.zeros_like(t); idx = rng_sfx.integers(0, len(t), int(d * 18)); dr[idx] = rng_sfx.uniform(.2, 1, len(idx))
        y += np.convolve(dr, np.exp(-k5 / .0015) * np.sin(2 * np.pi * f * k5), "same")
    return y
def sfx_room_tone(d=8.0, **k):  # "silence" of a room: keeps dry passages from sounding dead
    t = _t(d); br = _f(np.cumsum(rng_sfx.normal(0, 1, len(t))), 20, "high"); return _f(br, 500) / (np.abs(br).max() + 1e-9) + .02 * _f(rng_sfx.normal(0, 1, len(t)), [500, 2000], "band")
def sfx_crickets(d=4.0, **k): # awkward silence (comedy) / night exterior
    t = _t(d); y = np.zeros_like(t); o = rng_sfx.uniform(0, .3); p = _t(.015)
    while o < d - .1:
        for j in range(3): y += _at(t, o + j * .025, np.sin(2 * np.pi * 4500 * p) * np.hanning(len(p)))
        o += rng_sfx.uniform(.6, 1.0)
    return y
def sfx_boing(d=.7, **k):     # comedy bounce, spring, "nope"
    t = _t(d); f = (150 + 250 * (1 - np.exp(-t / .1)) + 60 * np.sin(2 * np.pi * 14 * t) * np.exp(-t / .3)) * _st(k)
    return np.tanh(2 * _sweep(f, t)) * np.exp(-t / .35)
def sfx_slide_whistle(d=.8, **k):  # comedy rise/fall; "dir": "up" | "down"
    t = _t(d); kk = t / d; kk = kk if k.get("dir", "up") == "up" else 1 - kk
    return _sweep(500 * 3.2 ** kk * (1 + .01 * np.sin(2 * np.pi * 6 * t)) * _st(k), t) * np.minimum(t / .03, 1) * np.minimum((d - t) / .05, 1)
def sfx_record_scratch(d=.35, **k):  # comedy "wait, what?" stop
    t = _t(d); f = 600 + 500 * np.sin(2 * np.pi * 6 * t); saw = _f(np.sign(_sweep(f, t)), 4000) * .5
    return (saw + _f(rng_sfx.normal(0, 1, len(t)), [300, 3000], "band") * .5) * np.minimum(t / .005, 1) * np.exp(-t / .2)
def sfx_honk(d=.3, **k):      # bulb horn (cartoon)
    t = _t(d); return _f(np.tanh(3 * (np.sin(2 * np.pi * 340 * _st(k) * t) + np.sin(2 * np.pi * 352 * _st(k) * t))), 2500) * np.minimum(t / .01, 1) * np.minimum((d - t) / .04, 1)
def sfx_sparkle(d=1.2, **k):  # magic, reveal of something precious, "new"
    t = _t(d); y = np.zeros_like(t)
    for o in np.sort(rng_sfx.uniform(0, d * .7, 12)): y += _at(t, o, np.sin(2 * np.pi * rng_sfx.uniform(2000, 6000) * _st(k) * t) * np.exp(-t / .12) * rng_sfx.uniform(.3, 1))
    return y * np.sin(np.pi * np.clip(t / d, 0, 1))
def sfx_sample(d=None, **k):  # a licensed recording: "file", "trim" [a, b], "semi", "loop" + "dur"
    x, sr = sf.read(k["_path"], dtype="float32"); x = to_stereo(x)
    if sr != SR: x = resample_poly(x, SR, sr, axis=0)
    if k.get("trim"): x = x[int(k["trim"][0] * SR):int(k["trim"][1] * SR)]
    if k.get("semi"): x = resample_poly(x, 1000, int(round(1000 * _st(k))), axis=0)
    if d and k.get("loop"): x = np.tile(x, (int(np.ceil(d * SR / len(x))), 1))
    return x[:int(d * SR)] if d else x
SFX = dict(impact=sfx_impact, boom=sfx_boom, sub_drop=sfx_sub_drop, riser=sfx_riser, swell=sfx_swell,
           heartbeat=sfx_heartbeat, tick=sfx_tick, glitch=sfx_glitch, pop=sfx_pop, click=sfx_click, blip=sfx_blip,
           ding=sfx_ding, chime=sfx_chime, coin=sfx_coin, notify=sfx_notify, error=sfx_error, typing=sfx_typing,
           shutter=sfx_shutter, thud=sfx_thud, whoosh=sfx_whoosh, reverse_hit=sfx_reverse_hit, rumble=sfx_rumble,
           wind=sfx_wind, rain=sfx_rain, room_tone=sfx_room_tone, crickets=sfx_crickets, boing=sfx_boing,
           slide_whistle=sfx_slide_whistle, record_scratch=sfx_record_scratch, honk=sfx_honk, sparkle=sfx_sparkle,
           sample=sfx_sample)
ANCHOR = dict(riser=1.0, swell=1.0, reverse_hit=1.0, whoosh=.6)    # fraction of the sound BEFORE t (sync point)
ENDS_AT_T = {k for k, v in ANCHOR.items() if v == 1.0}
AMBIENCE = {"wind", "rain", "room_tone", "rumble", "crickets"}     # beds, not events: excluded from the SFX budget

def sfx_dur(e): return e.get("dur") or SFX[e["type"]].__defaults__[0] or .4

def make_sfx(e, rel):
    """One sfx event -> (stereo signal, start sample offset in s relative to t). Level is set by the caller."""
    k = {kk: v for kk, v in e.items() if kk not in ("type", "t", "dur")}
    if e["type"] == "sample": k["_path"] = rel(e["file"])
    f = SFX[e["type"]]; x = f(e["dur"], **k) if e.get("dur") else f(**k)
    x = to_stereo(np.asarray(x, np.float32)); n = len(x)
    lead = e["sync"] if "sync" in e else ANCHOR.get(e["type"], 0) * n / SR     # seconds of sound before the sync point
    if e.get("hp"): x = _f(x.T, e["hp"], "high").T
    if e.get("lp"): x = _f(x.T, e["lp"]).T
    w = np.ones(n)
    if e.get("fade_in"): w *= np.clip(np.arange(n) / (e["fade_in"] * SR), 0, 1)
    if e.get("fade_out"): w *= np.clip((n - np.arange(n)) / (e["fade_out"] * SR), 0, 1)
    x = pan(x * w[:, None], e.get("pan", 0)).astype(np.float32)
    if e.get("reverb"): x = Pedalboard([Reverb(room_size=.9, wet_level=e["reverb"] * .6, dry_level=1)])(np.vstack([x, np.zeros((SR * 3, 2), np.float32)]).T, SR).T
    return x, lead

# ------------------------------------------------------------------ processing helpers
def loud(x):
    try:
        v = METER.integrated_loudness(x if x.ndim == 2 else x[:, None]); return v if np.isfinite(v) else -99.0
    except Exception: return -99.0

def peak_lu(x):
    """Loudest 400 ms of a sound (max momentary loudness, LUFS): how loud an SFX event feels next to the voice."""
    w, h = int(.4 * SR), int(.1 * SR)
    if len(x) < w: x = np.vstack([x, np.zeros((w - len(x), 2), np.float32)])
    return max(loud(x[i:i + w]) for i in range(0, len(x) - w + 1, h))

def db(v): return 10 ** (v / 20)

def pan(x, p):
    g = np.array([np.sqrt(.5 * (1 - p)), np.sqrt(.5 * (1 + p))]) * np.sqrt(2); return x * g

def env_db(points, n, sr_per_unit, off):
    """[[unit, dB], ...] -> per-sample gain."""
    if not points: return np.ones(n)
    xs = np.array([p[0] for p in points]) * sr_per_unit - off; ys = np.array([p[1] for p in points], float)
    return db(np.interp(np.arange(n), xs, ys))

def true_peak(x, block=SR * 30, pad=256):
    # chunked 4x oversampling: same peak, bounded memory on long films
    m = 0.0
    for i in range(0, len(x), block):
        seg = x[max(0, i - pad):i + block + pad]
        m = max(m, float(np.abs(resample_poly(seg, 4, 1, axis=0)).max()))
    return 20 * np.log10(m + 1e-12)

def speech_regions(words_path, gap=.35):
    w = json.load(open(words_path, encoding="utf-8")); w = w["words"] if isinstance(w, dict) else w
    reg = []
    for x in w:
        s, e = float(x["start"]), float(x["end"])
        if reg and s - reg[-1][1] < gap: reg[-1][1] = max(reg[-1][1], e)
        else: reg.append([s, e])
    return reg

def region_env(reg, n, attack=.12, release=.35):
    m = np.zeros(n)
    for s, e in reg: m[max(0, int((s - attack) * SR)):int((e + release * .3) * SR)] = 1
    a = np.exp(-1 / (attack * SR)); r = np.exp(-1 / (release * SR))
    # one-pole smoothing with separate attack/release (vectorised in blocks of 1 ms)
    blk = SR // 1000; mb = m[::blk]; y = np.zeros_like(mb); v = 0.0
    ab, rb = a ** blk, r ** blk
    for i, t in enumerate(mb):
        c = ab if t > v else rb; v = t + (v - t) * c; y[i] = v
    return np.interp(np.arange(n), np.arange(len(y)) * blk, y)

# ------------------------------------------------------------------ render
def cmd_render(a):
    score = json.load(open(a.score, encoding="utf-8")); out = a.outdir; os.makedirs(out + "/stems", exist_ok=True)
    base = os.path.dirname(os.path.abspath(a.score)); rel = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    T = float(score["duration"]); N = int(T * SR) + SR * 6
    bus = {s: np.zeros((N, 2), np.float32) for s in STEMS}
    tmp = tempfile.mkdtemp(prefix="sw_"); midi_all = pretty_midi.PrettyMIDI(initial_tempo=score["cues"][0]["bpm"]); log = []
    for cue in score["cues"]:
        key = Key(cue.get("key", "C"), cue.get("mode", "minor")); spb = 60 / cue["bpm"]; c0 = int(cue["start"] * SR)
        cue_len = int((cue["end"] - cue["start"]) * SR); fo = cue.get("fade_out", 1.5); fi = cue.get("fade_in", 0.0)
        for tr in cue["tracks"]:
            if tr.get("mute"): continue
            notes = track_notes(score, cue, tr, key)
            if not notes: continue
            tag = re.sub(r"\W", "_", f"{cue['id']}_{tr['name']}"); eng = tr.get("engine", "gm")
            if eng in ("gm", "gm_drum"):
                drum = eng == "gm_drum"; prog = tr.get("kit", 0) if drum else (GM[tr["inst"]] if isinstance(tr["inst"], str) else int(tr["inst"]))
                x = render_gm(notes, cue["bpm"], prog, drum, tmp, tag)
            elif eng == "aac":
                prog, drum = 81, False; x = render_aac(notes, cue["bpm"], tr["inst"], tr.get("tone"), tmp, tag)
            else: raise ValueError(f"unknown engine {eng}")
            mi = pretty_midi.Instrument(program=prog, is_drum=drum, name=tag)
            mi.notes = [pretty_midi.Note(int(np.clip(v * 127, 1, 127)), int(p), cue["start"] + b * spb, cue["start"] + (b + max(d, .05)) * spb) for b, d, p, v in notes]
            midi_all.instruments.append(mi)
            # level: normalise each track to -20 LUFS, then the composer's gain_db
            L = loud(x); x = x * db(-20 - L) if L > -70 else x
            fx = []
            if tr.get("hp"): fx.append(HighpassFilter(tr["hp"]))
            if tr.get("lp"): fx.append(LowpassFilter(tr["lp"]))
            if tr.get("reverb", 0) > 0:
                x = np.vstack([x, np.zeros((SR * 4, 2), np.float32)])
                rv = float(tr["reverb"]); fx.append(Reverb(room_size=tr.get("room", .85), damping=.45, wet_level=rv * .6, dry_level=1 - rv * .45, width=1.0))
            if fx: x = Pedalboard(fx)(x.T.astype(np.float32), SR).T
            x = pan(x, tr.get("pan", 0)) * db(tr.get("gain_db", 0))
            if "env" in tr: x = x * env_db(tr["env"], len(x), SR * spb, 0)[:, None]      # [[beat, dB], ...]
            # cue level: one gain for the whole cue + an envelope in FILM seconds (builds / fades shared by all tracks)
            x = x * db(cue.get("gain_db", 0))
            if "env" in cue: x = x * env_db(cue["env"], len(x), SR, c0)[:, None]          # [[film_sec, dB], ...]
            # cue window: fade in, notes stop at end, tail fades over fade_out
            n = min(len(x), cue_len + int(fo * SR), N - c0); x = x[:n].copy(); idx = np.arange(n) / SR
            w = np.ones(n)
            if fi > 0: w *= np.clip(idx / fi, 0, 1)
            w *= np.clip(1 - (idx - (cue["end"] - cue["start"])) / max(fo, 1e-3), 0, 1)
            x *= w[:, None]
            stem = STEM_ALIAS.get(tr.get("stem", "melodic"), tr.get("stem", "melodic")); bus[stem][c0:c0 + n] += x
            log.append(f"{cue['id']:>6} {tr['name']:<14} {eng}:{tr.get('inst', tr.get('kit', 'kit'))} notes={len(notes)} stem={stem}")
    N = int(T * SR); bus = {k: v[:N] for k, v in bus.items()}
    mix = score.get("mix", {})
    # narration-aware: duck + 1.5-4 kHz dip under speech
    voice = None; reg = []
    if score.get("words"): reg = speech_regions(rel(score["words"]))
    if score.get("voice"):
        voice, vsr = sf.read(rel(score["voice"]), dtype="float32"); voice = to_stereo(voice)
        if vsr != SR: voice = resample_poly(voice, SR, vsr, axis=0).astype(np.float32)
        voice = np.vstack([voice, np.zeros((max(0, N - len(voice)), 2), np.float32)])[:N]
    if reg:
        e = region_env(reg, N)
        duck = 1 - e * (1 - db(mix.get("duck_db", -5))); dip = e * (1 - db(mix.get("speech_dip_db", -5)))
        bp = butter(2, [1500 / (SR / 2), 4000 / (SR / 2)], "band", output="sos")
        for s in ("perc", "bass", "atmos", "melodic"):
            x = bus[s]; band = np.stack([sosfiltfilt(bp, x[:, c]).astype(np.float32) for c in range(x.shape[1])], 1); bus[s] = ((x - band * dip[:, None]) * duck[:, None]).astype(np.float32)
    music = sum(bus.values())   # the sfx bus is still empty here: the bed is calibrated on music alone
    # level: bed X LU under the voice (measured where speech is), else standalone target
    if voice is not None and reg:
        sel = np.concatenate([np.arange(int(s * SR), min(N, int(e2 * SR))) for s, e2 in reg])
        g = (loud(voice[sel]) - mix.get("bed_lu_under_voice", 11)) - loud(music[sel])
    else: g = mix.get("target_lufs", -18) - loud(music)
    gain = db(g)
    for s in bus: bus[s] = bus[s] * gain
    # the RIDE = the dubbing mixer's music fader in FILM seconds, after the bed calibration.
    # Raise it only in speech-free passages ("music up"); in speech keep it <= 0 dB (QC bed_gap_ok guards the voice).
    if score.get("ride"):
        r = env_db(score["ride"], N, SR, 0)[:, None]
        for s in ("perc", "bass", "atmos", "melodic"): bus[s] = bus[s] * r
    # SFX after the bed: `lu` = loudness relative to the VOICE (or to target_lufs without a voice); legacy `gain_db` follows the bed
    # no voice: the reference is where a voice WOULD sit (music + bed gap), so one set of `lu` numbers works everywhere.
    # Tested 2026-12-01: against the music itself, UI sounds were masked (rise < 0 dB). Hot hits then trip the true-peak guard (logged).
    ref = loud(voice[sel]) if voice is not None and reg else mix.get("target_lufs", -18) + mix.get("bed_lu_under_voice", 11)
    for e in score.get("sfx", []):
        x, lead = make_sfx(e, rel); lev = loud if e["type"] in AMBIENCE or e.get("ambience") else peak_lu
        if "lu" in e: x = x * db(ref + e["lu"] - lev(x))
        else: x = x / (np.abs(x).max() + 1e-9) * db(e.get("gain_db", -6) - 6) * gain
        e["_lu_vs_ref"] = lev(x) - ref                       # measured, for QC (the true-peak guard below is added later)
        i = int((e["t"] - lead) * SR)
        if i < 0: x, i = x[-i:], 0
        x = x[:max(0, N - i)]; bus["sfx"][i:i + len(x)] += x
        log.append(f"   sfx {e['type']:<14} t={e['t']}" + (f" lu={e['lu']}" if "lu" in e else f" gain_db={e.get('gain_db', -6)} (legacy)"))
    music = sum(bus.values())
    tp = true_peak(music)
    if tp > -1.0:                          # never clip; scale everything down and report it in the log
        for s in bus: bus[s] = bus[s] * db(-1.0 - tp)
        for e in score.get("sfx", []): e["_lu_vs_ref"] += -1.0 - tp
        log.append(f"   true-peak guard: whole score lowered {tp + 1.0:.1f} dB (ride or hits too hot)")
    music = sum(bus.values())
    W = lambda p, x: sf.write(os.path.join(out, p), np.clip(x, -1, 1), SR, subtype="PCM_24")
    for s in STEMS: W(f"stems/{s}.wav", bus[s])
    W("full_soundtrack.wav", music); W("no_percussion.wav", music - bus["perc"])
    midi_all.write(os.path.join(out, "composition.mid"))
    if voice is not None:
        W("preview_mix.wav", voice + music)
        run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(out, "preview_mix.wav"), "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-b:a", "192k", os.path.join(out, "preview_with_voice.mp3")])
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(out, "full_soundtrack.wav"), "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-b:a", "192k", os.path.join(out, "preview_music.mp3")])
    lock = dict(score, **{k: os.path.abspath(rel(score[k])) for k in ("voice", "words") if score.get(k)})
    json.dump(lock, open(os.path.join(out, "score.lock.json"), "w", encoding="utf-8"), indent=1); shutil.rmtree(tmp, ignore_errors=True)
    notes_md(score, out, log)
    print("\n".join(log)); cmd_qc(argparse.Namespace(outdir=out))

def notes_md(score, out, log):
    L = [f"# {score.get('title', 'Score')} - score notes", "", score.get("direction", ""), "",
         "| Cue | Start-End (s) | BPM | Key / mode | Why |", "|---|---|---|---|---|"]
    for c in score["cues"]: L.append(f"| {c['id']} | {c['start']}-{c['end']} | {c['bpm']} | {c.get('key')} {c.get('mode')} | {c.get('why', '')} |")
    L += ["", "**Hit points / SFX:** " + ", ".join(f"{e['type']}@{e['t']}s" for e in score.get("sfx", [])) or "none",
          "", "**Mix:** " + json.dumps(score.get("mix", {})), "", "```", *log, "```"]
    open(os.path.join(out, "SCORE_NOTES.md"), "w", encoding="utf-8").write("\n".join(L))

# ------------------------------------------------------------------ QC
def cmd_qc(a):
    out = a.outdir; score = json.load(open(os.path.join(out, "score.lock.json"), encoding="utf-8"))
    m, _ = sf.read(os.path.join(out, "full_soundtrack.wav"), dtype="float32"); q = {}
    q["music_lufs"] = round(loud(m), 1); q["true_peak_dbtp"] = round(true_peak(m), 2); q["clipped_samples"] = int((np.abs(m) > .999).sum())
    stems = sum(sf.read(os.path.join(out, f"stems/{s}.wav"), dtype="float32")[0] for s in STEMS)
    q["stems_sum_error_db"] = round(20 * np.log10(np.abs(stems - m).max() + 1e-9), 1)
    mono = m.mean(1); spec = np.abs(np.fft.rfft(mono[:SR * 120])) ** 2; fr = np.fft.rfftfreq(min(len(mono), SR * 120), 1 / SR)
    bands = dict(sub_lt60=(0, 60), low_60_250=(60, 250), mid_250_2k=(250, 2000), pres_2k_5k=(2000, 5000), air_gt5k=(5000, 24000))
    tot = spec.sum() + 1e-12; q["band_energy_pct"] = {k: round(100 * spec[(fr >= lo) & (fr < hi)].sum() / tot, 1) for k, (lo, hi) in bands.items()}
    rms = lambda s, e: 20 * np.log10(np.sqrt(np.mean(mono[max(0, int(s * SR)):max(int(s * SR) + 1, int(e * SR))] ** 2)) + 1e-9)
    q["hits"] = [{"type": e["type"], "t": e["t"], "rise_db": round(rms(e["t"], e["t"] + .08) - rms(e["t"] - .3, e["t"] - .02), 1)} for e in score.get("sfx", []) if e["type"] not in ANCHOR and e["type"] not in AMBIENCE and not e.get("ambience")]
    fr_db = np.array([rms(i / 10, i / 10 + .1) for i in range(int(len(mono) / SR * 10))]); sil, s0 = [], None
    for i, v in enumerate(list(fr_db) + [0]):
        if v < -60 and s0 is None: s0 = i
        elif v >= -60 and s0 is not None:
            if i - s0 >= 10: sil.append([s0 / 10, i / 10])
            s0 = None
    q["silences_s"] = sil
    pv = os.path.join(out, "preview_mix.wav"); sfx_st = sf.read(os.path.join(out, "stems/sfx.wav"), dtype="float32")[0]
    reg = []
    if os.path.exists(pv) and score.get("words"):
        wp = score["words"]
        if os.path.exists(wp):
            reg = speech_regions(wp); v = sf.read(pv, dtype="float32")[0] - m
            sel = np.concatenate([np.arange(int(s * SR), min(len(m), int(e * SR))) for s, e in reg])
            q["voice_minus_bed_lu_in_speech"] = round(loud(v[sel]) - loud(m[sel] - sfx_st[sel]), 1)
    # dynamics: one loudness per cue (the score's level curve) + how much of the film carries music
    win = lambda s, e: m[max(0, int(s * SR)):max(0, int(e * SR))]
    cues = sorted(score["cues"], key=lambda c: c["start"])
    q["cue_lufs"] = {c["id"]: round(loud(win(c["start"], c["end"])), 1) for c in cues if c["end"] - c["start"] >= .5}
    lv = [v for v in q["cue_lufs"].values() if v > -70]
    q["cue_level_range_lu"] = round(max(lv) - min(lv), 1) if lv else 0
    mm = (m - sfx_st).mean(1)   # music only: ambience beds and SFX do not count as music
    mus_db = np.array([20 * np.log10(np.sqrt(np.mean(mm[i * SR // 10:(i + 1) * SR // 10] ** 2)) + 1e-9) for i in range(len(fr_db))])
    q["music_coverage_pct"] = round(100 * float((mus_db > -50).mean()), 1) if len(fr_db) else 0
    # transitions: how each cue hands over to the next (gap < 0 = overlap / segue)
    inst = lambda c: {str(t.get("inst", t.get("kit"))) for t in c["tracks"] if not t.get("mute")}
    q["transitions"], warn = [], []
    for a, b in zip(cues, cues[1:]):
        fo, fi = a.get("fade_out", 1.5), b.get("fade_in", 0.0)
        t = {"from": a["id"], "to": b["id"], "at": b["start"], "gap_s": round(b["start"] - (a["end"] + fo), 2),
             "tail_out_s": fo, "fade_in_s": fi, "shared_inst": sorted(inst(a) & inst(b)),
             "key_change": f"{a.get('key')} {a.get('mode')} -> {b.get('key')} {b.get('mode')}" if (a.get("key"), a.get("mode")) != (b.get("key"), b.get("mode")) else "",
             "bpm_change": a["bpm"] != b["bpm"]}
        gap = b["start"] - a["end"]
        # kind: hard = cut on purpose (hard_out); dip = the outgoing tail has finished before the next cue starts
        # (fade out, then fade in); segue = the next cue starts while the tail still plays (crossfade)
        kind = "hard" if a.get("hard_out") else "dip" if gap >= fo - .05 else "segue"
        t["kind"] = kind
        touching = -0.2 < gap < 0.6                                     # the next cue starts as this one stops
        t["abrupt"] = bool((kind == "dip" and min(fo, fi) < 1.0) or (kind == "segue" and fi < 0.5))
        if touching and not t["shared_inst"] and kind != "hard":
            warn.append(f"{a['id']}->{b['id']} @{b['start']}s: palette jump (no shared instrument) - feels like a new video unless the story turns here; add a spine layer or overlap")
        if kind == "dip" and t["abrupt"]: warn.append(f"{a['id']}->{b['id']} @{b['start']}s: music cut (fade-out {fo}s, fade-in {fi}s) - give the outgoing cue fade_out >= 1 s and the incoming cue fade_in >= 1 s, or mark a segue (overlap) / hard_out if intended")
        if kind == "segue" and t["abrupt"]: warn.append(f"{a['id']}->{b['id']} @{b['start']}s: hard switch (short tail + short fade-in) - segue (overlap 1-3 s) or mark hard_out if intended")
        q["transitions"].append(t)
    if q["music_coverage_pct"] > 90 and len(m) / SR > 120: warn.append(f"music under {q['music_coverage_pct']}% of the film - wall-to-wall; plan dry passages")
    if lv and len(m) / SR > 120 and q["cue_level_range_lu"] < 4: warn.append(f"cue levels span only {q['cue_level_range_lu']} LU - one volume all the way; use ride/cue gain for contrast")
    # SFX: was the need decided (sfx_plan), is the count inside its budget, is every event under the voice, is anything repeated to death
    plan = score.get("sfx_plan") or {}; lvl = plan.get("level"); mins = len(m) / SR / 60
    PER_MIN, FLOOR = dict(none=0, minimal=1, light=3, medium=6, heavy=12), dict(none=0, minimal=2, light=4, medium=8, heavy=15)
    ev = [e for e in score.get("sfx", []) if e["type"] not in AMBIENCE and not e.get("ambience")]
    budget = max(math.ceil(PER_MIN[lvl] * mins), FLOOR[lvl]) if lvl in PER_MIN else None
    inspeech = lambda t: any(s - .1 <= t <= e + .1 for s, e in reg)
    q["sfx"] = []
    for e in score.get("sfx", []):
        amb = e["type"] in AMBIENCE or e.get("ambience")   # level measured on the event alone at render (peak 400 ms; ambience = integrated)
        q["sfx"].append({"type": e["type"], "t": e["t"], "lu_vs_voice": round(e.get("_lu_vs_ref", 0), 1), "in_speech": inspeech(e["t"]), "ambience": bool(amb)})
    q["sfx_count"], q["sfx_budget"], q["sfx_per_min"] = len(ev), budget, round(len(ev) / max(mins, 1e-9), 1)
    if not lvl: warn.append("no sfx_plan: decide the SFX level first (none/minimal/light/medium/heavy + why) - references/sound-design.md 1")
    elif len(ev) > budget: warn.append(f"{len(ev)} sfx events > budget {budget} for level '{lvl}' - cut the ones without a named job")
    for x in q["sfx"]:
        if x["in_speech"] and not x["ambience"] and x["lu_vs_voice"] > -4: warn.append(f"sfx {x['type']}@{x['t']}s is {x['lu_vs_voice']} LU vs the voice inside speech - keep events <= -6 LU under narration")
        if x["ambience"] and x["lu_vs_voice"] > -18: warn.append(f"ambience {x['type']}@{x['t']}s only {-x['lu_vs_voice']} LU under the voice - beds sit about 20-30 LU under")
    seen = {}
    for e in sorted(ev, key=lambda e: e["t"]):
        if e["type"] in ("typing", "tick", "heartbeat"): continue
        seen.setdefault(e["type"], []).append(e["t"]); ts = [t for t in seen[e["type"]] if e["t"] - t <= 30]
        if len(ts) == 4: warn.append(f"sfx '{e['type']}' 4x within 30 s (to {e['t']}s) - predictable; vary, drop or save it for the biggest moment")
    q["warnings"] = warn
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(out, "full_soundtrack.wav"), "-lavfi", "showspectrumpic=s=1200x400:legend=1:scale=log", os.path.join(out, "spectrogram.png")])
    tgt = score.get("mix", {}).get("bed_lu_under_voice", 11)
    q["checks"] = {"no_clipping": q["clipped_samples"] == 0, "true_peak_le_-1": q["true_peak_dbtp"] <= -1.0,
                   "stems_sum_ok": q["stems_sum_error_db"] < -60,
                   "bed_gap_ok": abs(q.get("voice_minus_bed_lu_in_speech", tgt) - tgt) <= 1.5,
                   "sub_not_dominant": q["band_energy_pct"]["sub_lt60"] < 45,
                   "no_abrupt_switch": not any(t["abrupt"] for t in q["transitions"]),
                   "sfx_plan_ok": bool(lvl) and len(ev) <= budget,
                   "sfx_under_voice": not any(x["in_speech"] and not x["ambience"] and x["lu_vs_voice"] > -4 for x in q["sfx"])}
    J = lambda o: round(o.item(), 2) if isinstance(o.item(), float) else o.item(); json.dump(q, open(os.path.join(out, "qc.json"), "w"), indent=1, default=J); print(json.dumps(q, indent=1, default=J))

# ------------------------------------------------------------------ analyze / fit
def cmd_analyze(a):
    os.makedirs(a.outdir, exist_ok=True); v = a.video
    pr = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,r_frame_rate,width,height", "-of", "json", v]).stdout)
    dur = float(pr["format"]["duration"]); f = {"video": os.path.abspath(v), "duration": round(dur, 3)}
    vs = [s for s in pr["streams"] if s["codec_type"] == "video"]
    if vs: f["fps"] = vs[0]["r_frame_rate"]; f["size"] = f"{vs[0]['width']}x{vs[0]['height']}"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-vf", f"select='gt(scene,{a.scene})',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True)
    f["scene_cuts"] = [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    step = a.step; n = int(dur / step) + 1; cols = 8
    run(["ffmpeg", "-y", "-v", "error", "-i", v, "-vf", f"fps=1/{step},scale=200:-1,tile={cols}x{math.ceil(n / cols)}", "-frames:v", "1", os.path.join(a.outdir, "contact.jpg")])
    f["contact_sheet"] = {"file": "contact.jpg", "step_s": step, "cols": cols, "note": "tile i (row-major, from 0) = t i*step"}
    if a.words:
        reg = speech_regions(a.words, .6); f["speech"] = [[round(s, 2), round(e, 2)] for s, e in reg]
        w = json.load(open(a.words, encoding="utf-8")); w = w["words"] if isinstance(w, dict) else w
        f["words_text"] = " ".join(f"[{x['start']:.1f}]{x.get('w', x.get('word', ''))}" for x in w)
    elif a.voice or any(s["codec_type"] == "audio" for s in pr["streams"]):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.voice or v, "-af", "silencedetect=n=-35dB:d=0.5", "-f", "null", "-"], capture_output=True, text=True)
        f["silences"] = list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", r.stderr)), map(float, re.findall(r"silence_end: ([\d.]+)", r.stderr))))
    json.dump(f, open(os.path.join(a.outdir, "facts.json"), "w"), indent=1)
    print(json.dumps({k: (v if k != "words_text" else v[:300] + "...") for k, v in f.items()}, indent=1))

def cmd_fit(a):
    t = np.array(a.times, float); lo, hi = map(float, a.bpm.split(":")); res = []
    for bpm in np.arange(lo, hi + .01, .5):
        unit = 60 / bpm * a.bar; offs = np.arange(0, unit, .002)
        err = np.abs(((t[None, :] - offs[:, None] + unit / 2) % unit) - unit / 2).max(1); i = err.argmin()
        res.append((err[i], bpm, offs[i]))
    print(f"grid unit = {a.bar} beat(s). Top fits (max error s, bpm, offset s):")
    for e, b, o in sorted(res)[:10]:
        print(f"  err {e * 1000:5.0f} ms  bpm {b:6.1f}  offset {o:.3f}  -> units {[round(float((x - o) / (60 / b * a.bar)), 2) for x in t]}")

def cmd_sfx(a):
    """Audition: every built-in sfx (or the named ones) in one WAV, 1 s apart, peak -6 dBFS; prints the start time of each."""
    names = a.types or [k for k in SFX if k != "sample"]; parts, t = [], 0.0
    for n in names:
        x, _ = make_sfx({"type": n, "t": 0, "dur": min(sfx_dur({"type": n}), 3)}, lambda p: p)
        x = x / (np.abs(x).max() + 1e-9) * db(-6); parts += [x, np.zeros((SR, 2), np.float32)]; print(f"  {t:6.2f}s  {n}"); t += len(x) / SR + 1
    sf.write(a.out, np.vstack(parts), SR, subtype="PCM_24"); print("wrote", a.out)

def cmd_doctor(a):
    ok = True
    for name, p, req in (("fluidsynth", FLUID, True), ("soundfont", SF2, True), ("aac (optional)", AAC, False),
                         ("ffmpeg", shutil.which("ffmpeg"), True), ("ffprobe", shutil.which("ffprobe"), True)):
        found = bool(p) and (os.path.exists(p) or bool(shutil.which(p)))
        ok &= found or not req
        print(f"  {'OK ' if found else ('-- ' if not req else 'MISSING')} {name:<15} {p or ''}")
    print("ready" if ok else "not ready: see README 'Install'"); sys.exit(0 if ok else 1)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); sp = p.add_subparsers(dest="c", required=True)
    x = sp.add_parser("analyze"); x.add_argument("video"); x.add_argument("outdir"); x.add_argument("--words"); x.add_argument("--voice"); x.add_argument("--step", type=float, default=2); x.add_argument("--scene", type=float, default=.3)
    x = sp.add_parser("fit"); x.add_argument("times", nargs="+"); x.add_argument("--bpm", default="50:150"); x.add_argument("--bar", type=int, default=1)
    x = sp.add_parser("render"); x.add_argument("score"); x.add_argument("outdir")
    x = sp.add_parser("qc"); x.add_argument("outdir")
    x = sp.add_parser("doctor")
    x = sp.add_parser("sfx"); x.add_argument("out"); x.add_argument("types", nargs="*")
    a = p.parse_args(); dict(analyze=cmd_analyze, fit=cmd_fit, render=cmd_render, qc=cmd_qc, doctor=cmd_doctor, sfx=cmd_sfx)[a.c](a)
