import argparse
import subprocess
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("music")
ap.add_argument("--voice", help="optional voiceover file, added later")
ap.add_argument("--music-vol", type=float, default=0.25)
ap.add_argument("--out")
a = ap.parse_args()

video = Path(a.video)
out = Path(a.out) if a.out else video.with_name(video.stem + "_music.mp4")
dur = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration",
     "-of", "default=nw=1:nk=1", str(video)], text=True))

fade = f"volume={a.music_vol},afade=t=in:d=1,afade=t=out:st={max(dur - 2, 0):.2f}:d=2"
cmd = ["ffmpeg", "-y", "-i", str(video), "-stream_loop", "-1", "-i", a.music]
if a.voice:
    cmd += ["-i", a.voice]
    flt = f"[1:a]{fade}[m];[2:a]volume=1.0[v];[m][v]amix=inputs=2:duration=first:normalize=0[a]"
else:
    flt = f"[1:a]{fade}[a]"
cmd += ["-filter_complex", flt, "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", str(out)]
subprocess.run(cmd, check=True)
print("saved", out)