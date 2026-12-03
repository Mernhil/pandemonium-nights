"""After build_art.py: keep only what really changed, so a rebuild does not churn 2000 files.

    py -3 tools/art/keep_changed.py [--skip key1,key2]

The generators write every file again: PNGs re-encode, .tres and index.json get Windows line endings,
and a few generators place random sparkles. This keeps:
  - PNGs whose pixels changed (colour or transparency), except in the skipped folders;
  - every new file (new folders: PNGs and their .tres);
  - .tres files whose text changed (new frames or timings), line endings ignored;
  - art/index.json;
removes the files of keys the generators no longer make, and puts everything else back as committed. Text files are written with LF line endings.
Run the Godot import and tools/art/make_tileset.gd afterwards if tiles changed, then the validator.
"""
import collections, io, os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageChops

SKIP = {"dawn_wave", "mage_fire_acc_zone_hem"}  # random sparkle positions only
if "--skip" in sys.argv:
    SKIP |= set(sys.argv[sys.argv.index("--skip") + 1].split(","))


def git(*args, binary=False):
    r = subprocess.run(["git", *args], capture_output=True)
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def pixels_differ(path):
    old = Image.open(io.BytesIO(git("show", "HEAD:" + path, binary=True))).convert("RGBA")
    new = Image.open(path).convert("RGBA")
    if old.size != new.size:
        return True
    return bool(ImageChops.difference(old.convert("RGB"), new.convert("RGB")).getbbox()
                or ImageChops.difference(old.getchannel("A"), new.getchannel("A")).getbbox())


def text_differs(path):
    crlf, lf = bytes([13, 10]), bytes([10])
    old = git("show", "HEAD:" + path, binary=True).replace(crlf, lf)
    return old != open(path, "rb").read().replace(crlf, lf)


def main():
    keep, gone = [], []
    for line in git("status", "--porcelain", "--untracked-files=all", "art").splitlines():
        code, path = line[:2], line[3:].strip().strip('"')
        if not os.path.isdir(os.path.dirname(path)):
            gone.append(path)                                   # a key the generators no longer make
            continue
        if not os.path.exists(path):
            gone.append(path)                                   # a frame the generators no longer make
            continue
        if code == "??":
            keep.append(path)                                   # new file: PNG, .tres, .import
        elif path.endswith(".png") and path.split("/")[1] not in SKIP and pixels_differ(path):
            keep.append(path)
        elif path.endswith(".tres") and not path.startswith("art/tiles/") and os.path.exists(path) and text_differs(path):
            keep.append(path)                                   # frame lists or timings changed
    keep = [p for p in keep if not p.endswith(".import")]
    keep.append("art/index.json")
    if os.path.exists("art/fx_sizes.json") and "art/fx_sizes.json" not in keep:
        keep.append("art/fx_sizes.json")                        # effect sizes (fx_unify.py)
    tmp = tempfile.mkdtemp()
    for p in keep:
        shutil.copy(p, os.path.join(tmp, p.replace("/", "__")))
    git("checkout", "-q", "HEAD", "--", "art")
    git("clean", "-fdq", "art")
    for p in keep:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copy(os.path.join(tmp, p.replace("/", "__")), p)
        if p.endswith((".tres", ".json")):
            data = open(p, "rb").read().replace(b"\r\n", b"\n")
            open(p, "wb").write(data)
    for p in gone:
        if os.path.exists(p): os.remove(p)
    for d in sorted({os.path.dirname(p) for p in gone}, reverse=True):
        if os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
    shutil.rmtree(tmp, ignore_errors=True)
    print(len(keep), "files kept:", dict(collections.Counter(p.split("/")[1] for p in keep)), "-", len(gone), "removed")


if __name__ == "__main__":
    main()
