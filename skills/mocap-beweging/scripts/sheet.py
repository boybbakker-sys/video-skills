"""Stick figures of a recording, to see what the actor does. Front view on top (the actor faces us), side view below.
Use: python -X utf8 -I sheet.py <data folder> <out.jpg> clip:t0:t1:step [clip:t0:t1:step ...]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cv2
import asf

folder, out = sys.argv[1], sys.argv[2]
CW, FH, SHH = 118, 150, 96
rows = []
for spec in sys.argv[3:]:
    clip, t0, t1, st = spec.split(':')
    ch = asf.load(clip, folder)
    fps = float(ch['fps'])
    ts = np.arange(float(t0), float(t1) + 1e-6, float(st))
    img = np.zeros((FH + SHH + 14, CW * len(ts), 3), np.uint8)
    for k, t in enumerate(ts):
        i = min(int(round(t * fps)), int(ch['n']) - 1)
        ox = k * CW
        pts = {'neck': np.zeros(3), 'head': ch['headc'][i], 'hip': np.array([0, -1.0, 0])}
        for s in 'lr':
            S = ch[s + 'clav']
            pts[s + 'S'], pts[s + 'E'], pts[s + 'W'] = S, S + ch[s + 'e'][i], S + ch[s + 'w'][i]
        def F(p):
            return int(ox + CW / 2 + p[0] * 40), int(FH * .52 - p[1] * 40)
        def Sd(p):
            return int(ox + CW * .35 + p[2] * 40), int(FH + SHH * .5 - p[1] * 40)
        for P, col in ((F, 1), (Sd, .6)):
            c1 = (int(90 * col), int(200 * col), int(255 * col))
            c2 = (int(255 * col), int(170 * col), int(60 * col))
            g = (int(150 * col),) * 3
            cv2.line(img, P(pts['hip']), P(pts['neck']), g, 1, cv2.LINE_AA)
            cv2.line(img, P(pts['lS']), P(pts['rS']), g, 1, cv2.LINE_AA)
            cv2.circle(img, P(pts['head']), 7, g, 1, cv2.LINE_AA)
            for s, c in (('l', c1), ('r', c2)):
                cv2.line(img, P(pts[s + 'S']), P(pts[s + 'E']), c, 2, cv2.LINE_AA)
                cv2.line(img, P(pts[s + 'E']), P(pts[s + 'W']), c, 2, cv2.LINE_AA)
                cv2.circle(img, P(pts[s + 'W']), 3, c, -1, cv2.LINE_AA)
        cv2.putText(img, '%.2f' % t, (ox + 3, FH + SHH + 10), cv2.FONT_HERSHEY_SIMPLEX, .36, (200, 200, 200), 1, cv2.LINE_AA)
        if k == 0:
            cv2.putText(img, clip, (ox + 3, 11), cv2.FONT_HERSHEY_SIMPLEX, .36, (120, 255, 120), 1, cv2.LINE_AA)
    rows.append(img)
w = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
print(out, np.vstack(rows).shape)
