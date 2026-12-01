"""Lists the strokes in the recordings: a wrist leaves a rest, travels, and comes to rest again.
Use: python -X utf8 -I moves.py <data folder> [clip ...]   (prints one line per stroke; 'B' = both hands at once)"""
import os
import sys
import glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import asf

folder = sys.argv[1]
clips = sys.argv[2:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(folder, '*.amc')))
SLOW, MINMOVE = .55, .55


def strokes(w, fps):
    v = np.linalg.norm(np.gradient(asf.smooth(w, fps * .025), 1 / fps, axis=0), axis=1)
    fast = v > SLOW
    out, i, n = [], 0, len(v)
    while i < n:
        if fast[i]:
            j = i
            while j < n and fast[j]:
                j += 1
            if j < n and i > 0:
                k = j                                   # how long does it rest afterwards
                while k < n and not fast[k]:
                    k += 1
                path = np.sum(np.linalg.norm(np.diff(w[i:j + 1], axis=0), axis=1))
                chord = np.linalg.norm(w[j] - w[i])
                if chord > MINMOVE:
                    out.append((i, j, k, path, chord, v[i:j].max()))
            i = j
        else:
            i += 1
    return out


for c in clips:
    ch = asf.load(c, folder)
    fps = float(ch['fps'])
    S = {s: strokes(ch[s + 'w'], fps) for s in 'lr'}
    rows = []
    for s in 'lr':
        for (i, j, k, path, chord, vm) in S[s]:
            o = 'r' if s == 'l' else 'l'
            partner = [q for q in S[o] if min(q[1], j) - max(q[0], i) > .5 * min(j - i, q[1] - q[0])]
            rows.append((i, s, j, k, path, chord, vm, bool(partner)))
    rows.sort()
    print('\n' + c)
    for (i, s, j, k, path, chord, vm, both) in rows:
        a, b = ch[s + 'w'][i], ch[s + 'w'][j]
        print(' %s%s %6.2f>%6.2f (%.2fs) rest %.2fs  top %.1f  curve %.2f  from(%+.1f %+.1f %+.1f) to(%+.1f %+.1f %+.1f)' % (
            s.upper(), 'B' if both else ' ', i / fps, j / fps, (j - i) / fps, (k - j) / fps, vm, path / chord, *a, *b))
