import re, sys, subprocess, textwrap, os, shutil, glob
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

def find_ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    pattern = os.path.expandvars(
        r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\ffmpeg.exe")
    hits = glob.glob(pattern, recursive=True)
    if hits:
        return hits[0]
    raise SystemExit("ffmpeg not found")

FFMPEG = find_ffmpeg()

SR = 24000
W, H, FPS = 1920, 1080, 30
PAD = 0.4
VOICE = "af_heart"          # try: am_michael, bf_emma, bm_george
SPEED = 0.95
IMG_DIR = Path("images")
OUT = Path("output")

def parse(path):
    text = Path(path).read_text(encoding="utf-8")
    title, segs, cur = "Episode", [], None
    for block in re.split(r"\n\s*\n", text.strip()):
        block = block.strip()
        if block.startswith("# "):
            title = block[2:].strip()
            continue
        m = re.search(r"\[image:\s*(.+?)\]", block)
        if m:
            cur = m.group(1).strip()
            block = block.replace(m.group(0), "").strip()
        if block:
            segs.append({"text": " ".join(block.split()), "image": cur})
    return title, segs

def placeholder(name, dest):
    img = Image.new("RGB", (W, H), (226, 208, 170))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 54)
    except OSError:
        font = ImageFont.load_default()
    d.multiline_text((120, 420), textwrap.fill(f"MISSING MEDIA:\n{name}", 40),
                     fill=(90, 60, 30), font=font)
    img.save(dest)

def get_image(name, idx):
    if name and (IMG_DIR / name).exists():
        return IMG_DIR / name
    p = OUT / f"_placeholder_{idx:03d}.png"
    placeholder(name or "none", p)
    return p

def tts(segs, stem):
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="a")
    for i, s in enumerate(segs):
        wav = OUT / f"{stem}_{i:03d}.wav"
        if not wav.exists():
            chunks = [np.asarray(a) for _, _, a in pipe(s["text"], voice=VOICE, speed=SPEED)]
            sf.write(wav, np.concatenate(chunks), SR)
        s["wav"] = wav
        info = sf.info(wav)
        s["dur"] = info.frames / info.samplerate
        print(f"voice {i+1}/{len(segs)}")

def render_clip(img, wav, dur, idx, out):
    total = dur + PAD
    media_path = str(img).lower()

    # Branch 1: Animated video clip (such as Manim mp4)
    if media_path.endswith((".mp4", ".mov", ".mkv", ".webm")):
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
              f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS},"
              f"tpad=stop_mode=clone:stop_duration=120,format=yuv420p")
        cmd = [FFMPEG, "-y", "-loglevel", "error", "-i", str(img), "-i", str(wav),
               "-vf", vf, "-map", "0:v", "-map", "1:a", "-af", "apad",
               "-t", f"{total:.3f}",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-c:a", "aac", "-ar", "48000", "-ac", "2", str(out)]
        subprocess.run(cmd, check=True)
        return

    # Branch 2: Still image with Ken Burns pan/zoom
    n = int(total * FPS) + 1
    xs = ["iw/2-(iw/zoom/2)", "0", "iw-iw/zoom"][idx % 3]
    vf = (f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
          f"zoompan=z='1+0.12*on/{n}':x='{xs}':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
          f"format=yuv420p")
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-i", str(img), "-i", str(wav),
           "-vf", vf, "-af", "apad", "-t", f"{total:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-ar", "48000", "-ac", "2", str(out)]
    subprocess.run(cmd, check=True)

def ts(t):
    h, r = divmod(t, 3600); m, r = divmod(r, 60); s, ms = divmod(r, 1)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int(ms*1000):03}"

def write_srt(segs, path):
    lines, t, n = [], 0.0, 1
    for s in segs:
        sents = re.split(r"(?<=[.!?])\s+", s["text"])
        total = sum(len(x) for x in sents)
        start = t
        for x in sents:
            d = s["dur"] * len(x) / total
            lines += [str(n), f"{ts(start)} --> {ts(start + d)}", x, ""]
            start += d; n += 1
        t += s["dur"] + PAD
    path.write_text("\n".join(lines), encoding="utf-8")

def main(script):
    OUT.mkdir(exist_ok=True)
    stem = Path(script).stem
    title, segs = parse(script)
    print(title, "-", len(segs), "segments")
    tts(segs, stem)
    clips = []
    for i, s in enumerate(segs):
        clip = OUT / f"{stem}_{i:03d}.mp4"
        render_clip(get_image(s["image"], i), s["wav"], s["dur"], i, clip)
        clips.append(clip)
        print(f"clip {i+1}/{len(segs)}")
    lst = OUT / f"{stem}_list.txt"
    lst.write_text("".join(f"file '{c.name}'\n" for c in clips), encoding="utf-8")
    final = OUT / f"{stem}.mp4"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(final)], check=True)
    write_srt(segs, OUT / f"{stem}.srt")
    print("Done:", final)

if __name__ == "__main__":
    main(sys.argv[1])
