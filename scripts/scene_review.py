"""Extract a local A/V audition with context. No score generation or gain changes."""
import argparse
import json
import math
import os
import tempfile
from pathlib import Path
import subprocess


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,duration", "-of", "json", str(path)]))


def anchors(clip, start):
    """Optional analysis of audible transient candidates. Keep the PCM mix intact."""
    if os.name == "nt":
        os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(tempfile.gettempdir()) / "scorewright_numba"))
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    import numpy as np
    import librosa
    sr = 22050
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(clip), "-map", "0:a:0",
        "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"])
    y = np.frombuffer(data, dtype="<f4")
    if len(y) < 2048 or not np.any(y):
        return []
    envelope = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
    indices = librosa.onset.onset_detect(onset_envelope=envelope, sr=sr, hop_length=256)
    strongest = sorted(indices, key=lambda i: envelope[i], reverse=True)[:12]
    return [round(start + int(i) * 256 / sr, 3) for i in sorted(strongest)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("picture", type=Path)
    ap.add_argument("outdir", type=Path, help="New folder for this audition")
    ap.add_argument("start", type=float, help="Seconds from picture start")
    ap.add_argument("end", type=float)
    ap.add_argument("--handles", type=float, default=2.0, help="Context on each side")
    ap.add_argument("--mix", type=Path, help="Replace audio with a full-length mix aligned to picture zero")
    ap.add_argument("--librosa", action="store_true", help="Also list possible audio attacks")
    a = ap.parse_args()
    info = probe(a.picture)
    if not any(s["codec_type"] == "video" for s in info["streams"]):
        ap.error("A video stream is required")
    duration = float(info["format"]["duration"])
    if not (0 <= a.start < a.end <= duration + .001 and 0 <= a.handles and math.isfinite(a.handles)):
        ap.error(f"Use a valid interval within 0..{duration} and nonnegative handles")
    lo = max(0, a.start - a.handles)
    hi = min(duration, a.end + a.handles)
    audio_info = probe(a.mix) if a.mix else info
    streams = [s for s in audio_info["streams"] if s["codec_type"] == "audio"]
    if a.mix and (not streams or float(streams[0].get("duration") or audio_info["format"]["duration"]) + .05 < hi):
        ap.error("Replacement mix needs audio covering the entire requested window including handles")
    if a.outdir.exists():
        ap.error("Choose a new audition directory")
    a.outdir.mkdir(parents=True)
    clip = a.outdir / "review.mp4"
    cmd = ["ffmpeg", "-nostdin", "-n", "-v", "error", "-ss", str(lo), "-i", str(a.picture)]
    if a.mix:
        cmd += ["-ss", str(lo), "-i", str(a.mix)]
    cmd += ["-t", str(hi-lo), "-map", "0:v:0", "-vf",
            "scale='min(1280,iw)':-2:force_original_aspect_ratio=decrease:force_divisible_by=2",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18"]
    if streams:
        cmd += ["-map", "1:a:0" if a.mix else "0:a:0", "-c:a", "aac", "-b:a", "192k"]
    subprocess.run(cmd + [str(clip)], check=True)
    result = {"picture": str(a.picture.resolve()), "requested_s": [a.start, a.end],
              "picture_window_s": [lo, hi], "picture_time_at_clip_zero_s": lo,
              "audio_source": str((a.mix or a.picture).resolve()) if streams else None,
              "review": str(clip.resolve())}
    if a.librosa and streams:
        try:
            result["possible_attacks_picture_s"] = anchors(clip, lo)
        except (ImportError, RuntimeError, AttributeError, ValueError) as exc:
            result["analysis_warning"] = str(exc)
    report = json.dumps(result, indent=2)
    (a.outdir / "window.json").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
