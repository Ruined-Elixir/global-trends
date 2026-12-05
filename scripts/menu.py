import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "videos"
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


def projects():
    return sorted(p.name for p in VIDEOS.glob("*")
                  if (p / "specs").is_dir() and not p.name.startswith("_"))


def pick_project(title="Video project:", extra=None):
    names = projects()
    if not names:
        print("No video projects in videos/. Use 'Create new video project'.")
        return None
    choice = choose(title, names + ([extra] if extra else []))
    return None if choice == extra else choice


def settings():
    fmt = choose("Format:", ["short", "long"])
    quality = choose("Quality:", ["draft (fast)", "final (full quality)"])
    return fmt, quality.startswith("final")


def make_video():
    project = pick_project()
    if project is None:
        return
    fmt, final = settings()
    args = [PY, "scripts/make_video.py", project, "--format", fmt]
    if final:
        args.append("--final")
    if choose("Voiceover:", ["with voice", "no voice (silent test)"]).startswith("no"):
        args.append("--no-voice")
    if choose("Scenes:", ["all scenes", "one scene only"]).startswith("one"):
        while True:
            n = input("Scene number: ").strip()
            if n.isdigit() and int(n) >= 1:
                break
            print("Enter a number like 1.")
        args += ["--only", n]
    run(*args)
    print(f"\nDone. Open output/{project}/{fmt}/ (newest run folder; see LATEST.txt).")


def new_project():
    run(PY, "scripts/new_video.py")


def _folder_stats(path):
    files = [f for f in path.rglob("*") if f.is_file()]
    return len(files), sum(f.stat().st_size for f in files)


def _force_remove(func, path, _exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def delete_project():
    project = pick_project("Delete which video project?", extra="Cancel")
    if project is None:
        return
    target = (VIDEOS / project).resolve()
    if target.parent != VIDEOS.resolve() or not target.is_dir():
        print("Refusing: that folder is not directly inside videos/.")
        return
    count, size = _folder_stats(target)
    print(f"\nThis will permanently delete videos/{project}/ "
          f"({count} files, {size / 1e6:.1f} MB). It does not go to the Recycle Bin.")
    if (ROOT / "output" / project).exists():
        print(f"Note: output/{project}/ (renders) will NOT be deleted.")
    if input("Confirmation 1 of 2 - delete this folder? [y/N]: ").strip().lower() != "y":
        print("Cancelled. Nothing was deleted.")
        return
    typed = input(f"Confirmation 2 of 2 - type the folder name exactly ({project}) to confirm: ").strip()
    if typed != project:
        print("Name did not match. Cancelled. Nothing was deleted.")
        return
    shutil.rmtree(target, onerror=_force_remove)
    print(f"Deleted videos/{project}/")


def main():
    actions = {
        "Make video from project": make_video,
        "Create new video project": new_project,
        "Delete video project": delete_project,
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
