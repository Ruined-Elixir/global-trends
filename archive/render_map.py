import os, sys, glob, shutil, subprocess
from pathlib import Path
from build import FFMPEG

spec = sys.argv[1]
name = Path(spec).stem
env = dict(os.environ, MAP_SPEC=spec)
env["PATH"] = os.path.dirname(FFMPEG) + os.pathsep + env["PATH"]

subprocess.run([sys.executable, "-m", "manim", "-r", "1920,1080", "--fps", "30",
                "--media_dir", "output/manim", "-o", name, "mapscene.py", "MapScene"],
               check=True, env=env)

hits = sorted(glob.glob(f"output/manim/videos/mapscene/**/{name}.mp4", recursive=True),
              key=os.path.getmtime)
if not hits:
    raise SystemExit("Rendered file not found under output/manim")
Path("images").mkdir(exist_ok=True)
shutil.copy(hits[-1], f"images/{name}.mp4")
print(f"Done: images/{name}.mp4  ->  use  [image: {name}.mp4]  in your script")
