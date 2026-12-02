"""
Step 1 - Check what is inside your FakeAVCeleb copy.
It only READS: it does not move, change, unzip or delete anything.
Works on the extracted folder OR directly on FakeAVCeleb_v1.2.zip.

How to run (choose one):
  A) On your laptop:   python step1_check_fakeavceleb.py "C:\\path\\to\\FakeAVCeleb"
  B) In Google Colab:  mount Drive, then run:
       !python step1_check_fakeavceleb.py "/content/drive/MyDrive/FakeAVCeleb"

It prints a summary and also saves it to  step1_summary.txt  (next to this script).
Send me that file (it has no videos, only counts and names).
"""
import os
import sys
import zipfile
from collections import Counter, defaultdict

VIDEO_EXT = {".mp4", ".avi", ".mov", ".mkv"}


def human(nbytes):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if nbytes < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} PB"


def main_zip(zpath):
    """Count the contents of a .zip without extracting it."""
    lines = []
    out = lines.append
    zf = zipfile.ZipFile(zpath)
    infos = [i for i in zf.infolist() if not i.is_dir()]
    total = sum(i.file_size for i in infos)
    videos_per_top, size_per_top = Counter(), Counter()
    ids_per_top = defaultdict(set)
    csv_files, other_ext = [], Counter()
    example = None
    firsts = {i.filename.split("/")[0] for i in infos}
    wrapper = len(firsts) == 1  # everything sits inside one folder, e.g. FakeAVCeleb_v1.2/
    for i in infos:
        parts = i.filename.split("/")
        top_idx = 1 if wrapper and len(parts) > 2 else 0
        top = parts[top_idx] if len(parts) > top_idx + 1 else "(root)"
        ext = os.path.splitext(i.filename)[1].lower()
        if ext in VIDEO_EXT:
            videos_per_top[top] += 1
            size_per_top[top] += i.file_size
            for part in parts:
                if part.lower().startswith("id"):
                    ids_per_top[top].add(part)
            example = example or i.filename
        elif ext == ".csv":
            csv_files.append(i.filename)
        else:
            other_ext[ext or "(no extension)"] += 1
    out(f"FakeAVCeleb zip: {zpath}")
    out(f"Zip file size: {human(os.path.getsize(zpath))}")
    out(f"Size after unzipping: {human(total)}")
    out(f"Total videos: {sum(videos_per_top.values())}")
    out("")
    out("Videos per top-level folder:")
    for top in sorted(videos_per_top):
        out(f"  {top:<30} {videos_per_top[top]:>7} videos  {human(size_per_top[top]):>10}"
            f"  {len(ids_per_top[top]):>5} person IDs")
    out("")
    out(f"Example video path: {example}")
    out(f"CSV files found: {csv_files if csv_files else 'none'}")
    out(f"Other file types: {dict(other_ext)}")
    for c in csv_files[:3]:
        out("")
        out(f"First 5 lines of {c}:")
        with zf.open(c) as fh:
            for k, line in enumerate(fh):
                if k >= 5:
                    break
                out("  " + line.decode("utf-8", "replace").rstrip())
    return "\n".join(lines)


def main(root):
    if os.path.isfile(root) and root.lower().endswith(".zip"):
        text = main_zip(root)
        print(text)
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "step1_summary.txt"), "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print("\nSaved: step1_summary.txt")
        return
    if not os.path.isdir(root):
        print(f"Folder not found: {root}")
        sys.exit(1)

    lines = []
    out = lines.append
    total_size = 0
    videos_per_top = Counter()
    size_per_top = Counter()
    ids_per_top = defaultdict(set)
    csv_files = []
    other_ext = Counter()
    depth_example = None

    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        top = rel.split(os.sep)[0] if rel != "." else "(root)"
        for f in filenames:
            p = os.path.join(dirpath, f)
            try:
                s = os.path.getsize(p)
            except OSError:
                s = 0
            total_size += s
            ext = os.path.splitext(f)[1].lower()
            if ext in VIDEO_EXT:
                videos_per_top[top] += 1
                size_per_top[top] += s
                for part in rel.split(os.sep):
                    if part.lower().startswith("id"):
                        ids_per_top[top].add(part)
                if depth_example is None:
                    depth_example = os.path.join(rel, f)
            elif ext == ".csv":
                csv_files.append(os.path.relpath(p, root))
            else:
                other_ext[ext or "(no extension)"] += 1

    out(f"FakeAVCeleb folder: {root}")
    out(f"Total size: {human(total_size)}")
    out(f"Total videos: {sum(videos_per_top.values())}")
    out("")
    out("Videos per top-level folder:")
    for top in sorted(videos_per_top):
        out(f"  {top:<30} {videos_per_top[top]:>7} videos  {human(size_per_top[top]):>10}"
            f"  {len(ids_per_top[top]):>5} person IDs")
    out("")
    out(f"Example video path: {depth_example}")
    out(f"CSV files found: {csv_files if csv_files else 'none'}")
    out(f"Other file types: {dict(other_ext)}")

    for c in csv_files[:3]:
        out("")
        out(f"First 5 lines of {c}:")
        try:
            with open(os.path.join(root, c), encoding="utf-8", errors="replace") as fh:
                for i, line in enumerate(fh):
                    if i >= 5:
                        break
                    out("  " + line.rstrip())
        except OSError as e:
            out(f"  could not read: {e}")

    text = "\n".join(lines)
    print(text)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "step1_summary.txt"), "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print("\nSaved: step1_summary.txt")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python step1_check_fakeavceleb.py "PATH_TO_FakeAVCeleb"')
        sys.exit(1)
    main(sys.argv[1])
