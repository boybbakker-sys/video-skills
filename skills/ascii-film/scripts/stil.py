"""Where does he stand still? Measures (1) how much the picture changes from frame to frame in the film
and (2) how fast his hands and body move in motion.js, and prints both on one time line.
Use: python -X utf8 -I mocap/stil.py <film.mp4> <motion.js>"""
import sys
import json
import numpy as np
import cv2

cap = cv2.VideoCapture(sys.argv[1])
fps = cap.get(cv2.CAP_PROP_FPS)
prev, d_all, d_mid, same = None, [], [], []
while True:
    ok, f = cap.read()
    if not ok:
        break
    g = cv2.cvtColor(cv2.resize(f, (270, 480)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    if prev is not None:
        a = np.abs(g - prev)
        d_all.append(a.mean())
        d_mid.append(a[60:380, 40:230].mean())          # the part of the picture where he is
        same.append((a > 12).mean())                      # share of the picture that really changed
    prev = g
d_all, d_mid, same = map(np.array, (d_all, d_mid, same))
print('film: %.2f fps, %d frames, %.2f s' % (fps, len(d_all) + 1, (len(d_all) + 1) / fps))

mo = json.loads(open(sys.argv[2], encoding='utf-8').read().split('const MO=', 1)[1].rstrip().rstrip(';'))
SR, n = mo['sr'], mo['n']
H = [np.array(mo['h'][i]).reshape(n, 3) for i in range(6)]
hs = np.array([np.linalg.norm(np.gradient(h, 1 / SR, axis=0), axis=1) for h in H])      # speed per hand
B = mo['b']
bs = sum(np.abs(np.gradient(np.array(B[k]), 1 / SR)) for k in ('lean', 'twist', 'side', 'hp', 'hy', 'hr'))


def warp(t):                                            # film time -> movement time (the stop at 13.0-14.2)
    return t if t < 13 else (13 if t < 14.2 else t - 1.2)


print('\n  t     picture  him   changed%%   fastest hand  hands>0.3  body')
step = int(round(fps * .1))
for k in range(0, len(d_all), step):
    t = (k + 1) / fps
    u = warp(t)
    j = min(n - 1, int(u * SR))
    sl = slice(k, k + step)
    frozen = 13 <= t < 14.2
    hv = hs[:, j]
    print('%5.2f  %6.2f %6.2f   %5.1f     %6.2f        %d      %5.2f %s' % (
        t, d_all[sl].mean(), d_mid[sl].mean(), same[sl].mean() * 100,
        0 if frozen else hv.max(), 0 if frozen else (hv > .3).sum(), 0 if frozen else bs[j],
        '#' * int(min(40, d_mid[sl].mean() * 2))))

# identical frames in a row = the film itself stutters
z = same < .0005
runs, i = [], 0
while i < len(z):
    if z[i]:
        j = i
        while j < len(z) and z[j]:
            j += 1
        if j - i >= 2:
            runs.append(((i + 1) / fps, (j + 1) / fps))
        i = j
    else:
        i += 1
print('\nstretches where the picture does not change at all:', ['%.2f-%.2f' % r for r in runs] or 'none')
