#!/usr/bin/env python3
"""File G4 SS VR weeks into the repo (run from the repo root). Ported from the G3 kit's file_week.py, minus audio:
G4 VR pages are text only (oao-audio-budget), so there are no clips to reuse, pick up or log.
  python3 tools/vr/file_week.py 17          # build vr-17.html (repo mode) + copy its images + the engine
  python3 tools/vr/file_week.py all         # every week in tools/vr/weeks
Each week is built with the builder its week.json asks for: "kit": 2 -> build_vr2.py (Field Files v2 / Desk Day v2),
otherwise build_vr.py (v1). Both engines are copied, so a v1 page keeps working next to v2 pages.
Then: check_vr2 (0 FAIL; check_vr for a v1 week), playtest over http, and commit with explicit paths (git commit -- <paths>).
"""
import glob, json, os, shutil, subprocess, sys
K = 'tools/vr/weeks'
weeks = sorted(int(os.path.basename(p)) for p in glob.glob(K + '/*') if os.path.isdir(p) and os.path.basename(p).isdigit())
todo = weeks if sys.argv[1] == 'all' else [int(sys.argv[1])]
os.makedirs('assets/sparkle/vr', exist_ok=True)
for f in ('ff-base.css', 'vr.css', 'vr.js', 'vr2.css', 'vr2.js', 'optima-logo.png'):
    s, d = 'tools/vr/engine/' + f, 'assets/sparkle/vr/' + f
    if not (os.path.exists(d) and open(s, 'rb').read() == open(d, 'rb').read()):   # skip identical (read-only) copies
        shutil.copy(s, d)
for w in todo:
    a = 'assets/sparkle/vr-%d/img' % w
    os.makedirs(a, exist_ok=True)
    for f in glob.glob('%s/%d/img/*.jpg' % (K, w)): shutil.copy(f, a + '/')
    v2 = json.load(open('%s/%d/week.json' % (K, w), encoding='utf-8')).get('kit') == 2
    subprocess.run(['python3', 'tools/vr/build_vr2.py' if v2 else 'tools/vr/build_vr.py', '%s/%d/week.json' % (K, w), 'vr-%d.html' % w, '--repo'], check=True)
    print('filed week', w, 'v2' if v2 else 'v1', '->', 'vr-%d.html' % w, '+', a)
