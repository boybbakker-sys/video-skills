"""Finds the usable moments in the recordings: hands meeting, arms opening, strikes.
Use: python -X utf8 -I scan.py <folder with .asf/.amc> [clip ...]"""
import os
import sys
import glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import asf

folder = sys.argv[1]
clips = sys.argv[2:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(folder, '*.amc')))

sk = asf.read_asf(os.path.join(folder, '12.asf'))
B = sk['bones']
print('rest pose: lclavicle', B['lclavicle']['dir'].round(2), 'lhumerus', B['lhumerus']['dir'].round(2), 'lthumb', B['lthumb']['dir'].round(2),
      'head', B['head']['dir'].round(2), 'lfoot', B['lfoot']['dir'].round(2), 'thorax axis', B['thorax']['axis'], 'lhand axis', B['lhand']['axis'], B['lhand']['dof'])

for c in clips:
    ch = asf.load(c, folder)
    fps = float(ch['fps'])
    n = int(ch['n'])
    WL, WR = ch['lclav'] + ch['lw'], ch['rclav'] + ch['rw']
    d = np.linalg.norm(WL - WR, axis=1)
    sp = lambda x: np.linalg.norm(np.gradient(asf.smooth(x, fps * .02), 1 / fps, axis=0), axis=1)
    vL, vR = sp(ch['lw']), sp(ch['rw'])
    print('\n%s  %.1f s  hands apart %.2f..%.2f  wrist height L %.2f..%.2f R %.2f..%.2f  top speed L %.1f R %.1f  lean %.0f..%.0f twist %.0f..%.0f head nod %.0f..%.0f turn %.0f..%.0f fingers %.0f..%.0f' % (
        c, n / fps, d.min(), d.max(), ch['lw'][:, 1].min(), ch['lw'][:, 1].max(), ch['rw'][:, 1].min(), ch['rw'][:, 1].max(), vL.max(), vR.max(),
        np.degrees(ch['lean'].min()), np.degrees(ch['lean'].max()), np.degrees(ch['twist'].min()), np.degrees(ch['twist'].max()),
        np.degrees(ch['hp'].min()), np.degrees(ch['hp'].max()), np.degrees(ch['hy'].min()), np.degrees(ch['hy'].max()), ch['lf'].min(), ch['lf'].max()))
    # hands meeting: a local minimum of the distance that was reached quickly from far apart
    w = int(fps * 1.5)
    ev = []
    for i in range(2, n - 2):
        if d[i] < .33 and d[i] <= d[i - 1] and d[i] < d[i + 1]:
            a = max(0, i - w)
            j = a + int(np.argmax(d[a:i + 1]))
            if d[j] > .8:
                # when did the closing really start: last time the distance was within 5% of that maximum
                k = j
                for q in range(i, j, -1):
                    if d[q] > d[j] * .93:
                        k = q
                        break
                ev.append((i / fps, d[i], k / fps, d[j], (WL[i] + WR[i]) / 2, max(vL[k:i + 1].max(), vR[k:i + 1].max())))
    last = -9
    for t, dm, t0, d0, mid, v in ev:
        if t - last < .25:
            continue
        last = t
        print('   MEET at %6.2f  apart %.2f  closing from %.2f at %6.2f (%.2f s)  where x%+.2f y%+.2f z%+.2f  speed %.1f' % (t, dm, d0, t0, t - t0, mid[0], mid[1], mid[2], v))
    # bursts: both wrists fast at the same time
    both = np.minimum(vL, vR)
    last = -9
    for i in range(2, n - 2):
        if both[i] > 4.5 and both[i] >= both[i - 1] and both[i] > both[i + 1] and i / fps - last > .4:
            last = i / fps
            print('   BURST at %6.2f  both wrists %.1f  apart %.2f  L(%+.1f %+.1f %+.1f) R(%+.1f %+.1f %+.1f)' % (i / fps, both[i], d[i], *ch['lw'][i], *ch['rw'][i]))
