"""the character's whole performance, put together from recorded movement of real people (mocap.cs.cmu.edu).

Every stroke of every arm is a real stroke of a real arm: its path, its speed curve, its overshoot and the way it comes to
rest are the actor's. Only where it starts and where it lands are ours (the poses of the film), so the claps still land on
6.2 / 7.7 / 9.2 and the six throws on the six clicks. His chest and head move the way the actor's chest and head moved
during that same stroke. Between strokes his hands drift the way hands drift in slow tai chi.

Use: python -X utf8 -I beweging.py <folder with recordings> <out motion.js>
Time here is film time. From 13.0 to 14.2 the world stands still (the page stops its own clock u there), but he does not.

The data used in this project was obtained from mocap.cs.cmu.edu.
The database was created with funding from NSF EIA-0196217.
"""
import os
import sys
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import asf

D = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else 'motion.js'
SR, T_END, ARM, GS = 120, 17.8, 3.0, 5.4
N = int(T_END * SR) + 1
U = np.arange(N) / SR
SH = np.array([[1.3, 2.05, 0], [-1.3, 2.05, 0], [1.26, 1.62, -.22], [-1.26, 1.62, -.22], [1.1, 1.22, -.3], [-1.1, 1.22, -.3]])
CL = [6.2, 7.7, 9.2]
TK = [10 + i * .48 for i in range(6)]
ORDER = [0, 3, 4, 1, 2, 5]
MX = np.array([-1.0, 1, 1])


def ss(a, b, x):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def idx(t):
    return int(round(t * SR))


# ---------------------------------------------------------------- the poses of the film (hand on his +x side; MIR gives the other)
def P(h, p, n, f):
    return {'h': np.array(h, float), 'p': np.array(p, float), 'n': np.array(n, float), 'f': np.array(f, float)}


def MIR(q):
    return {'h': q['h'] * MX, 'p': q['p'] * MX, 'n': q['n'] * MX, 'f': q['f']}


CROSS_R, CROSS_L = P([-.45, 1.95, .74], [1, -.7, .2], [0, -.2, -1], [.3, .2]), P([.45, 1.68, .8], [-1, -.7, .2], [0, -.2, -1], [.3, .2])
PRAY, CUP = P([.13, .75, 1.0], [1, -1, .3], [-1, 0, 0], [.05, 0]), P([.38, .2, .9], [1, -.5, -.3], [0, 1, 0], [.3, .3])
OPEN = [P([2.4, 3.6, .3], [.6, -1, -.4], [0, 1, .2], [.8, .1]), P([3.0, 1.9, .5], [.3, -1, -.5], [0, .3, 1], [.7, .1]), P([2.4, .6, .6], [1, -.4, -.5], [0, 1, .1], [.8, .1])]
WIDE = [P([3.9, 2.6, -.6], [.5, -1, -.3], [-1, 0, .2], [1, 0]), P([3.9, 1.75, -.2], [.3, -1, -.4], [-1, 0, .2], [1, 0]), P([3.5, 1.0, -.1], [.5, -1, -.3], [-1, 0, .3], [1, 0])]
CLAP = [P([.1, 2.9, 1.7], [1, -1, .2], [-1, 0, 0], [.1, 0]), P([.1, 1.75, 1.75], [1, -1, .3], [-1, 0, 0], [.1, 0]), P([.1, .8, 1.5], [1, -1, .3], [-1, 0, 0], [.1, 0])]
FAN = [P([2.2, 3.9, .2], [.2, -1, -.4], [0, .3, 1], [1, 0]), P([3.0, 2.3, .3], [.2, -1, -.4], [0, .3, 1], [1, 0]), P([2.6, .4, .4], [.5, -1, -.4], [0, 1, .2], [1, 0])]
RAISE = [P([1.4, 4.7, .4], [.8, -.5, -.6], [0, .3, 1], [.9, .3]), P([2.6, 3.3, .3], [.6, -.7, -.6], [0, .3, 1], [.9, .3]), P([2.7, 2.0, .2], [.6, -.7, -.5], [0, .3, 1], [.9, .3])]
PRESS = P([.1, 2.15, 1.5], [1, -1, .3], [-1, 0, 0], [.1, 0])       # the clapped upper hands come down to his chest, clear of his face
LOW = [P([1.6, .9, 1.9], [.9, -.1, -.5], [0, -.6, .8], [1, 0]), P([2.2, .2, 1.7], [.9, -.1, -.5], [0, -.6, .8], [1, 0]), P([2.3, .1, 1.7], [.9, .1, -.5], [0, -.6, .8], [1, 0])]


def pose(i, Q):
    return Q if i % 2 == 0 else MIR(Q)


# ---------------------------------------------------------------- reading the actor
def samp(a, fps, t):
    x = np.clip(np.atleast_1d(np.asarray(t, float)) * fps, 0, len(a) - 1.001)
    i = x.astype(int)
    f = x - i
    if a.ndim > 1:
        f = f[:, None]
    return a[i] * (1 - f) + a[i + 1] * f


def arm_src(clip, i, t, swap=False):
    """wrist (character's units, from the shoulder), elbow and palm of the actor's arm on the same side as hand i"""
    ch = asf.load(clip, D)
    fps = float(ch['fps'])
    side = 'l' if i % 2 == 0 else 'r'
    if swap:
        side = 'r' if side == 'l' else 'l'
    w, e, n = samp(ch[side + 'w'], fps, t) * ARM, samp(ch[side + 'e'], fps, t), samp(ch[side + 'n'], fps, t)
    if swap:
        w, e, n = w * MX, e * MX, n * MX
    return w, e, n


def rot_between(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


H = {'h': np.full((6, N, 3), np.nan), 'p': np.full((6, N, 3), np.nan), 'n': np.full((6, N, 3), np.nan), 'f': np.full((6, N, 2), np.nan)}
fill = [0] * 6
LOG = []


def cur(i):
    return {k: H[k][i, fill[i] - 1].copy() for k in 'hpnf'}


def put(i, h, p, n, f):
    a = fill[i]
    m = min(len(h), N - a)
    H['h'][i, a:a + m], H['p'][i, a:a + m], H['n'][i, a:a + m], H['f'][i, a:a + m] = h[:m], p[:m], n[:m], f[:m]
    fill[i] = a + m


def start(i, Q):
    put(i, Q['h'][None], Q['p'][None], Q['n'][None], Q['f'][None])


def stroke(i, ub, clip, ta, tb, Q, swap=False, settle=0.0, real=.6):
    """Hand i travels from where it is to pose Q, arriving at ub, the way the actor's hand travelled between ta and tb.
    After arriving it settles for `settle` seconds exactly as the actor's hand settled (in real time)."""
    ia, ib = fill[i], idx(ub)
    c, ua = cur(i), U[fill[i] - 1]
    ie = idx(ub + settle)
    u = U[ia:ie + 1]
    rate = (tb - ta) / (ub - ua)
    tau = np.where(u <= ub, ta + (u - ua) * rate, tb + (u - ub))
    w, e, n = arm_src(clip, i, tau, swap)
    (w0, e0, n0), (w1, e1, n1) = [[x[0] for x in arm_src(clip, i, [t], swap)] for t in (ta, tb)]
    ds, dg = w1 - w0, Q['h'] - c['h']
    s, R = np.linalg.norm(dg) / np.linalg.norm(ds), rot_between(ds, dg)
    h = c['h'] + s * (w - w0) @ R.T
    prog = np.clip((w - w0) @ ds / (ds @ ds), -.15, 1.15)[:, None]
    k = ss(0, 1, np.clip(prog, 0, 1))
    p = c['p'] + (Q['p'] - c['p']) * k + real * 2 * ((e - (e0 + (e1 - e0) * prog)) @ R.T)
    nn = c['n'] + (Q['n'] - c['n']) * k + real * ((n - (n0 + (n1 - n0) * prog)) @ R.T)
    f = c['f'] + (Q['f'] - c['f']) * k
    put(i, h, p, nn, f)
    LOG.append('hand %d  %5.2f>%5.2f  %s %.2f>%.2f  speed x%.2f  size x%.2f  turned %3.0f deg' % (i, ua, ub, clip, ta, tb, rate, s, np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))))


def hold(i, ub, clip, ta, gain=.5, rate=1.0, swap=False, to=None, keep=.3, mirror=False):
    """Hand i stays where it is until ub, but alive: it drifts the way the actor's hand drifted from ta on."""
    ia, ib = fill[i], idx(ub)
    if ib < ia:
        return
    c, ua = cur(i), U[fill[i] - 1]
    u = U[ia:ib + 1]
    w, e, n = arm_src(clip, i, ta + (u - ua) * rate, swap)
    (w0, e0, n0) = [x[0] for x in arm_src(clip, i, [ta], swap)]
    k = ((u - ua) / max(ub - ua, 1e-6))[:, None]
    if mirror:                                      # undo the mirroring of `swap`: this hand moves exactly as its partner does
        w, w0, e, e0, n, n0 = w * MX, w0 * MX, e * MX, e0 * MX, n * MX, n0 * MX
    dw = (w - w0) * gain
    dw = dw - k * dw[-1] * (1 - keep)
    h, p, nn, f = c['h'] + dw, c['p'] + 2 * gain * (e - e0), c['n'] + gain * (n - n0), np.repeat(c['f'][None], len(u), 0)
    if to is not None:
        m = ss(0, 1, k)
        h, p, nn, f = h + m * (to['h'] - c['h']), p + m * (to['p'] - c['p']), nn + m * (to['n'] - c['n']), f + m * (to['f'] - c['f'])
    put(i, h, p, nn, f)


BD = {c: np.zeros(N) for c in ('lean', 'twist', 'side', 'hp', 'hy', 'hr', 'gy')}


def body(uk, tk, clip, g, ref, flip=False, fin=.2, fout=.6):
    """His chest and head do what the actor's did. uk / tk: matching moments in the film and in the recording."""
    ia, ib = idx(uk[0]), min(idx(uk[-1]), N - 1)
    u = U[ia:ib + 1]
    tau = np.interp(u, uk, tk)
    win = ss(uk[0], uk[0] + fin, u) * (1 - ss(uk[-1] - fout, uk[-1], u))
    ch = asf.load(clip, D)
    fps = float(ch['fps'])
    for c, gain in g.items():
        a = ch['ry'] * ARM * GS if c == 'gy' else ch[c]
        d = (samp(a, fps, tau) - samp(a, fps, [ref])[0]) * gain
        if flip and c in ('twist', 'side', 'hy', 'hr'):
            d = -d
        BD[c][ia:ib + 1] += d * win


# ================================================================ the performance
SLEEP = [CROSS_R, CROSS_L, PRAY, MIR(PRAY), CUP, MIR(CUP)]
for i in range(6):
    start(i, SLEEP[i])
CLAPG = {'lean': .6, 'twist': .5, 'side': .5, 'hp': .6, 'hy': .35, 'hr': .5, 'gy': .12}

# --- asleep: only the breath of someone standing still. Then each pair opens, one after the other, and locks (3.62 / 4.42 / 5.22)
for i in (0, 1):                                    # upper pair: thrown up into a V, the way someone throws his arms up
    hold(i, 2.95, '79_94', .6, gain=1.2, rate=.6)
    stroke(i, 3.62, '79_69', 1.62, 2.38, pose(i, OPEN[0]), settle=.36)
    hold(i, 5.60, '12_04', 44.5 if i == 0 else 93.5, gain=.7, to=pose(i, OPEN[0]), keep=.5)
body([2.85, 2.95, 3.62, 4.6], [1.52, 1.62, 2.38, 2.75], '79_69', {'lean': .7, 'twist': .5, 'side': .5, 'hy': .3, 'hr': .5, 'gy': .12}, 1.62)
for i in (2, 3):                                    # middle pair: out to the sides
    hold(i, 3.93, '79_94', .9, gain=1.2, rate=.5)
    stroke(i, 4.42, '79_69', 6.03, 6.60, pose(i, OPEN[1]), settle=.8)
    hold(i, 6.95, '12_04', 131.5, gain=.8, to=pose(i, OPEN[1]), keep=.5)
body([3.83, 3.93, 4.42, 5.5], [5.93, 6.03, 6.60, 7.68], '79_69', {'lean': .6, 'twist': .5, 'side': .5, 'hy': .3, 'hr': .5}, 6.03)
for i in (4, 5):                                    # lower pair: a short hard thrust
    hold(i, 4.84, '79_94', 1.2, gain=1.2, rate=.5)
    stroke(i, 5.22, '26_02', 14.37, 14.67, pose(i, OPEN[2]), settle=.45)
    hold(i, 8.43, '12_04', 44.5 if i == 4 else 93.5, gain=.6, to=pose(i, OPEN[2]), keep=.5)
body([4.74, 4.84, 5.22, 6.0], [14.27, 14.37, 14.67, 15.45], '26_02', {'lean': .6, 'twist': .5, 'side': .5, 'hy': .3, 'hr': .5}, 14.37)

# --- three claps, three different people clapping. Drawn wide, then the slam; contact exactly on the beat.
for i in (0, 1):                                    # a referee: short and crisp
    stroke(i, 5.925, '26_02', 13.55, 13.83, pose(i, WIDE[0]))
    stroke(i, CL[0], '26_02', 13.83, 14.08, pose(i, CLAP[0]))
    hold(i, 6.47, '26_02', 14.08, gain=.5)
    stroke(i, 7.05, '79_69', 2.77, 3.42, pose(i, PRESS), settle=.5)
    hold(i, 9.26, '12_04', 135.5, gain=.7, to=pose(i, PRESS), swap=bool(i % 2), mirror=bool(i % 2))
body([5.5, 5.60, 5.925, CL[0], 7.1], [13.45, 13.55, 13.83, 14.08, 14.98], '26_02', CLAPG, 13.55)
# a man in an argument: arms flung open, held, then slammed shut. His other hand hardly moved, so that hand is the referee's.
stroke(2, 7.316, '80_48', 13.87, 14.20, pose(2, WIDE[1]))
stroke(2, CL[1], '80_48', 14.62, 15.10, pose(2, CLAP[1]))
hold(2, 7.95, '80_48', 15.10, gain=.4)
stroke(3, 7.34, '26_02', 38.42, 38.70, pose(3, WIDE[1]))
stroke(3, CL[1], '26_02', 38.72, 39.02, pose(3, CLAP[1]))
hold(3, 7.9, '26_02', 39.02, gain=.5)
for i in (2, 3):
    hold(i, 9.23, '12_04', 50.5, gain=.7, to=pose(i, CLAP[1]), swap=bool(i % 2), mirror=bool(i % 2))
body([6.85, 6.95, 7.316, CL[1], 8.6], [13.77, 13.87, 14.62, 15.10, 16.0], '80_48', CLAPG, 13.87)
for i in (4, 5):                                    # a conductor: full span, chest in, head back, everything he has
    stroke(i, 8.85, '120_04', 17.84, 18.26, pose(i, WIDE[2]))
    stroke(i, CL[2], '120_04', 18.26, 18.63, pose(i, CLAP[2]))
body([8.33, 8.43, 8.85, CL[2], 9.9], [17.74, 17.84, 18.26, 18.63, 19.33], '120_04', CLAPG, 17.84)

# --- the third clap blows all six arms open into the fan, the lowest pair first
for i in (4, 5):
    stroke(i, 9.42, '26_02', 39.24, 39.55, pose(i, FAN[2]), settle=.25)
for i in (2, 3):
    stroke(i, 9.45, '79_69', 1.62, 2.38, pose(i, FAN[1]), settle=.1)
for i in (0, 1):
    stroke(i, 9.48, '79_69', 6.03, 6.60, pose(i, FAN[0]), settle=.25)

# --- after the third clap he stands still in the fan: the army does the work. No throws, no flailing.
# Then one gesture: one hand rises slowly in front of him (a tai chi stroke) and, while the world stands still, closes into a fist.
# On the hit (14.3) the fist flies open.
HIT = 14.3
RISE = P([1.0, 1.9, 2.0], [.9, -.6, -.3], [0, .1, 1], [.9, .05])
FIST = P([.95, 1.95, 2.1], [.9, -.6, -.3], [0, .1, 1], [0, 1])
for i in range(1, 6):
    hold(i, HIT, '12_04', 40.0 + i, gain=.3, to=pose(i, FAN[i // 2]))
hold(0, 11.5, '12_04', 40.0, gain=.3, to=pose(0, FAN[0]))
stroke(0, 12.9, '12_04', 45.67, 47.09, RISE)
hold(0, HIT - .06, '12_04', 47.09, gain=.12, to=FIST)
stroke(0, HIT + .16, '79_69', 6.03, 6.60, pose(0, FAN[0]), settle=.25)
body([HIT - .18, HIT - .08, HIT + .18, HIT + 1.2], [5.93, 6.03, 6.60, 7.62], '79_69', {'lean': .5, 'twist': .3, 'side': .3, 'hy': .2, 'hr': .3, 'gy': .12}, 6.03, fin=.1, fout=.6)

# --- the end card: he never stands still. All six hands come slowly forward and out, towards us, drifting the way hands move in tai chi
END = [P([2.4, 4.1, 1.0], [.2, -1, -.4], [0, .3, 1], [1, 0]), P([3.1, 2.4, 1.1], [.2, -1, -.4], [0, .3, 1], [1, 0]), P([2.8, .5, 1.2], [.5, -1, -.4], [0, .6, .8], [1, 0])]
ENDW = [44.5, 93.5, 131.5, 131.5, 135.5, 135.5]
for i in range(6):
    hold(i, T_END, '12_04', ENDW[i], gain=(.3, .5, .7, .6, .9, .9)[i], to=pose(i, END[i // 2]), keep=.3)
# slow life in the chest and head while he waits (tai chi), and at the end he lowers his head to look down at us
body([3.7, 9.0], [22.0, 27.3], '12_04', {'twist': .45, 'side': .6, 'lean': .6, 'hy': .3}, 22.0, fin=.8, fout=.8)
body([14.5, 17.8], [142.5, 145.8], '12_04', {'twist': .35, 'side': .6, 'lean': .6, 'hy': .25, 'hr': .5}, 142.5, fin=.6, fout=.05)
BD['hp'] += .2 * ss(14.7, 17.2, U)

# ================================================================ finishing
for i in range(6):
    assert fill[i] >= N, (i, fill[i], N)
for i in (4, 5):                                    # his lowest hands stay clear of his own knees
    y, F, S = H['h'][i][:, 1], .15, .2
    H['h'][i][:, 1] = F + S * np.log1p(np.exp((y - F) / S))
from scipy.ndimage import gaussian_filter1d
for i in range(6):                                  # takes the corner off where one stroke hands over to the next (a hundredth of a second)
    H['h'][i] = gaussian_filter1d(H['h'][i], 1.2, axis=0, mode='nearest')
    for kk in 'pn':
        H[kk][i] /= np.linalg.norm(H[kk][i], axis=1, keepdims=True)
# fingers trail behind a fast hand and open again when it arrives
for i in range(6):
    sp = np.linalg.norm(np.gradient(H['h'][i], 1 / SR, axis=0), axis=1)
    drag = np.clip(gaussian_filter1d(sp, SR * .05) / 22, 0, 1)
    drag = np.roll(drag, int(SR * .05))
    f = H['f'][i]
    f[:, 1] = np.clip(f[:, 1] + .5 * drag, 0, 1)
    f[:, 0] = f[:, 0] * (1 - .4 * drag)
    H['f'][i] = gaussian_filter1d(f, SR * .03, axis=0)

# ---------------------------------------------------------------- checks
print('\n'.join(LOG))
print()
for k, tc in enumerate(CL):
    a, b = H['h'][2 * k, idx(tc)], H['h'][2 * k + 1, idx(tc)]
    print('clap %d at %.2f: wrists %.2f apart, at height %.2f' % (k + 1, tc, np.linalg.norm(a - b), a[1]))
HEAD, HR = np.array([0, 3.55, 0]), 1.0
for i in range(6):
    h = H['h'][i]
    d = np.linalg.norm(h - HEAD, axis=1)
    reach = np.linalg.norm(h - SH[i], axis=1)
    chest = (np.abs(h[:, 0]) < .95) & (h[:, 1] > .2) & (h[:, 1] < 2.5) & (np.abs(h[:, 2]) < .6)
    v = np.linalg.norm(np.gradient(h, 1 / SR, axis=0), axis=1)
    acc = np.linalg.norm(np.gradient(np.gradient(h, 1 / SR, axis=0), 1 / SR, axis=0), axis=1)
    bad = lambda m: ('%.2f-%.2f' % (U[np.argmax(m)], U[len(m) - 1 - np.argmax(m[::-1])])) if m.any() else '-'
    print('hand %d  in head: %s  in chest: %s  over-reach: %s  behind (z<-1): %s  top speed %.0f at %.2f  hardest jolt %.0f at %.2f' % (
        i, bad(d < HR), bad(chest), bad(reach > 2.96), bad(h[:, 2] < -1), v.max(), U[v.argmax()], acc.max(), U[acc.argmax()]))
print('chest: lean %.2f..%.2f  twist %.2f..%.2f  side %.2f..%.2f | head: nod %.2f..%.2f turn %.2f..%.2f tilt %.2f..%.2f | float %.2f..%.2f' % (
    BD['lean'].min(), BD['lean'].max(), BD['twist'].min(), BD['twist'].max(), BD['side'].min(), BD['side'].max(),
    BD['hp'].min(), BD['hp'].max(), BD['hy'].min(), BD['hy'].max(), BD['hr'].min(), BD['hr'].max(), BD['gy'].min(), BD['gy'].max()))

# ---------------------------------------------------------------- out: 60 samples a second
st = SR // 60
r3 = lambda a: [round(float(x), 3) for x in np.asarray(a).ravel()]
mo = {'sr': 60, 'n': len(U[::st]), 'h': [r3(H['h'][i, ::st]) for i in range(6)], 'p': [r3(H['p'][i, ::st]) for i in range(6)],
      'n3': [r3(H['n'][i, ::st]) for i in range(6)], 'f': [r3(H['f'][i, ::st]) for i in range(6)], 'b': {c: r3(BD[c][::st]) for c in BD}}
txt = json.dumps(mo, separators=(',', ':'))
open(OUT, 'w', encoding='utf-8').write('// movement recorded from real people (mocap.cs.cmu.edu), put on the character\nconst MO=' + txt + ';\n')
print('wrote', OUT, '%.0f kB' % (len(txt) / 1024), 'samples', mo['n'])
