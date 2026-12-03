"""After build_art.py: put every file under art/ back as it was before the build (backup dir = argv[1]),
except the PNG frames of the creatures named in argv[2:] (run from the repo root)."""
import os, sys, shutil, filecmp, re
B = sys.argv[1]; keys = sys.argv[2:]
mine = re.compile(r'^art/(%s)/\1_\w+\.png$' % '|'.join(keys))
kept = restored = removed = 0
for root, _, files in os.walk('art'):
    for f in files:
        p = os.path.join(root, f).replace(os.sep, '/'); b = os.path.join(B, p[4:])
        if mine.match(p): kept += 1; continue
        if os.path.exists(b):
            if not filecmp.cmp(p, b, shallow=False): shutil.copy2(b, p); restored += 1
        else: os.remove(p); removed += 1
for root, _, files in os.walk(B):   # files the build deleted
    for f in files:
        b = os.path.join(root, f); p = 'art/' + os.path.relpath(b, B).replace(os.sep, '/')
        if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); shutil.copy2(b, p); restored += 1
print('kept', kept, 'restored', restored, 'removed', removed)
