"""Self-check for scorewright theory helpers: python test_theory.py"""
import importlib.util, os
spec = importlib.util.spec_from_file_location("sw", os.path.join(os.path.dirname(__file__), "scorewright.py")); sw = importlib.util.module_from_spec(spec); spec.loader.exec_module(sw)
k = sw.Key("D", "dorian")
assert k.chord("i") == [0, 3, 7] and k.chord("IV") == [5, 9, 12] and k.chord("bVI") == [8, 12, 15]
assert k.chord("v7") == [7, 10, 14, 17] and k.chord("isus2") == [0, 2, 7] and k.chord("N") == []
assert k.deg(0, 4) == 62 and k.deg(-1, 4) == 60 and k.deg(7, 4) == 74
assert sw.voice_lead(k.chord("IV"), k.t, [62, 65, 69], 4) == [62, 67, 71]
assert sw.motif_notes([[0, 1], [2, .5]], {"transform": ["invert", "augment"]}) == [[0, 2], [-2, 1.0]]
assert sw.note_num("D4") == 62 and sw.note_num("Bb3") == 58
cue = {"id": "c", "start": 10.0, "end": 14.0, "bpm": 120, "progression": [["i", 4]]}
assert sw.beats(cue, "s:11.0") == 2.0
print("theory ok")
