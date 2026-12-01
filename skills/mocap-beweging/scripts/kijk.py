"""Stick-figure preview of the character's movement (motion.js), without the graphics card. Front view on top, side view below.
Use: python -X utf8 -I kijk.py <motion.js> <out.jpg> t0:t1:step [t0:t1:step ...]"""
import sys
import json
import numpy as np
import cv2

mo = json.loads(open(sys.argv[1], encoding='utf-8').read().split('const MO=', 1)[1].rstrip().rstrip(';'))
SR, n = mo['sr'], mo['n']
SH = np.array([[1.3, 2.05, 0], [-1.3, 2.05, 0], [1.26, 1.62, -.22], [-1.26, 1.62, -.22], [1.1, 1.22, -.3], [-1.1, 1.22, -.3]])
A = {k: [np.array(mo[k][i]).reshape(n, -1) for i in range(6)] for k in ('h', 'p', 'n3', 'f')}
B = {k: np.array(v) for k, v in mo['b'].items()}
COL = [(60, 190, 255), (60, 190, 255), (80, 110, 255), (80, 110, 255), (255, 200, 90), (255, 200, 90)]


def at(a, t):
    x = min(max(t * SR, 0), n - 1.001)
    i = int(x)
    return a[i] * (1 - (x - i)) + a[i + 1] * (x - i)


def ik(S, T, pole):
    L1, L2 = 1.55, 1.45
    d = T - S
    L = np.linalg.norm(d)
    mx = L1 + L2 - .04
    if L > mx:
        d, L = d * mx / L, mx
    dr = d / L
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
    hh = np.sqrt(max(L1 * L1 - a * a, 0))
    pp = pole - dr * (pole @ dr)
    pp /= (np.linalg.norm(pp) or 1)
    return S + dr * a + pp * hh, S + d


def rot(t):
    side, lean, tw = at(B['side'], t), at(B['lean'], t), at(B['twist'], t)
    cz, sz, cx, sx, cy, sy = np.cos(side), np.sin(side), np.cos(lean), np.sin(lean), np.cos(tw), np.sin(tw)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


CW, FH, SHH, SC = 236, 170, 120, 24
rows = []
for spec in sys.argv[3:]:
    t0, t1, st = map(float, spec.split(':'))
    ts = np.arange(t0, t1 + 1e-6, st)
    img = np.zeros((FH + SHH + 14, CW * len(ts), 3), np.uint8)
    for k, t in enumerate(ts):
        ox, R = k * CW, rot(t)
        F = lambda p: (int(ox + CW / 2 + p[0] * SC), int(FH - 12 - p[1] * SC))
        Sd = lambda p: (int(ox + CW * .4 + p[2] * SC), int(FH + SHH - 8 - p[1] * SC))
        for V, dim in ((F, 1), (Sd, .7)):
            g = (int(130 * dim),) * 3
            cv2.line(img, V(R @ np.array([0, 0, 0.])), V(R @ np.array([0, 2.5, 0])), g, 1, cv2.LINE_AA)
            hp, hy = at(B['hp'], t), at(B['hy'], t)
            hc = R @ np.array([0, 3.55, 0])
            cv2.circle(img, V(hc), int(.85 * SC), g, 1, cv2.LINE_AA)
            nose = hc + R @ (np.array([np.sin(hy) * np.cos(hp), -np.sin(hp), np.cos(hy) * np.cos(hp)]) * 1.15)
            cv2.line(img, V(hc), V(nose), g, 1, cv2.LINE_AA)
            for i in (4, 5, 2, 3, 0, 1):
                h, p = at(A['h'][i], t), at(A['p'][i], t)
                E, Hh = ik(SH[i], h, p)
                tip = Hh + (Hh - E) / np.linalg.norm(Hh - E) * .55
                c = tuple(int(x * dim) for x in COL[i])
                pts = [V(R @ q) for q in (SH[i], E, Hh, tip)]
                cv2.line(img, pts[0], pts[1], c, 2, cv2.LINE_AA)
                cv2.line(img, pts[1], pts[2], c, 2, cv2.LINE_AA)
                cv2.line(img, pts[2], pts[3], c, 1, cv2.LINE_AA)
                cv2.circle(img, pts[2], 2, c, -1, cv2.LINE_AA)
        cv2.putText(img, '%.2f' % t, (ox + 3, FH + SHH + 10), cv2.FONT_HERSHEY_SIMPLEX, .38, (210, 210, 210), 1, cv2.LINE_AA)
    rows.append(img)
w = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]
out = np.vstack(rows)
cv2.imwrite(sys.argv[2], out, [cv2.IMWRITE_JPEG_QUALITY, 80])
print(sys.argv[2], out.shape)
