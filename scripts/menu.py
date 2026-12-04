import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def run(*cmd):
    print("\n>", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, cwd=ROOT)


def choose(title, options):
    print(f"\n{title}")
    for i, o in enumerate(options, 1):
        print(f"  {i}. {o}")
    while True:
        s = input("> ").strip()
        if s.isdigit() and 1 <= int(s) <= len(options):
            return options[int(s) - 1]
        print("Invalid choice.")


def pick_chart():
    charts = sorted((ROOT / "scripts" / "charts").glob("*.py"))
    if not charts:
        sys.exit("No chart scripts in scripts/charts/")
    return choose("Chart script:", charts) if len(charts) > 1 else charts[0]


def pick_music():
    tracks = sorted((ROOT / "assets" / "music").glob("*.mp3"))
    if not tracks:
        sys.exit("No MP3 files in assets/music/")
    return choose("Music track:", tracks) if len(tracks) > 1 else tracks[0]


def pick_spec():
    specs = sorted((ROOT / "specs").glob("*.toml"))
    if not specs:
        print("No spec files in specs/ (create e.g. specs/video02.toml)")
        return None
    spec = choose("Spec:", specs) if len(specs) > 1 else specs[0]
    return spec.relative_to(ROOT)


def settings():
    fmt = choose("Format:", ["short", "long"])
    quality = choose("Quality:", ["draft (fast)", "final (full quality)"])
    return fmt, quality.startswith("final")


def render(chart, fmt, final):
    args = [PY, chart, "--format", fmt] + (["--final"] if final else [])
    run(*args)
    return ROOT / "output" / f"{chart.stem}_{fmt}_{'final' if final else 'draft'}.mp4"


def add_music(video, track):
    run(PY, ROOT / "scripts" / "add_audio.py", video, track)
    return video.with_name(video.stem + "_music.mp4")


def make_from_spec():
    spec = pick_spec()
    if spec is None:
        return
    fmt, final = settings()
    args = [PY, "scripts/make_video.py", spec, "--format", fmt]
    if final:
        args.append("--final")
    if choose("Voiceover:", ["with voice (TTS)", "no voice (silent test)"]).startswith("no"):
        args.append("--no-voice")
    if choose("Scenes:", ["all scenes", "one scene only"]).startswith("one"):
        while True:
            n = input("Scene number: ").strip()
            if n.isdigit() and int(n) >= 1:
                break
            print("Enter a number like 1.")
        args += ["--only", n]
    run(*args)
    print("\nDone. Check the output/ folder.")


def main():
    actions = {
        "Make video from spec": make_from_spec,
        "Download and clean data": lambda: (run(PY, "scripts/fetch_data.py"), run(PY, "scripts/clean_data.py")),
        "Render chart only": lambda: print("Saved", render(pick_chart(), *settings())),
        "Add music to an existing video": lambda: print(
            "Saved", add_music(choose("Video:", sorted((ROOT / "output").glob("*.mp4"))), pick_music())),
        "Full pipeline (render + music)": lambda: print(
            "Saved", add_music(render(pick_chart(), *settings()), pick_music())),
        "Quit": None,
    }
    while True:
        name = choose("=== Global Trends pipeline ===", list(actions))
        if actions[name] is None:
            return
        try:
            actions[name]()
        except subprocess.CalledProcessError as e:
            print(f"\nStep failed (exit {e.returncode}). See the error above.")


if __name__ == "__main__":
    main()