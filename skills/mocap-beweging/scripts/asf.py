"""Reads motion capture recordings (ASF skeleton + AMC motion, from mocap.cs.cmu.edu) and turns them into
what the character's skeleton needs: both wrists, elbows and palm directions in the frame of the actor's chest
(x = the actor's left, y = up, z = forward), in units of one arm length, plus how the chest and the head turn.

The data used in this project was obtained from mocap.cs.cmu.edu.
The database was created with funding from NSF EIA-0196217.
"""
import os
import numpy as np

FPS60 = {'79', '80', '42', '75', '77', '88'}          # these subjects were recorded at 60 frames a second, the rest at 120


def _R(axis, a):
    a = np.asarray(a, float)
    c, s = np.cos(a), np.sin(a)
    o, z = np.ones_like(a), np.zeros_like(a)
    if axis == 'x':
        m = [[o, z, z], [z, c, -s], [z, s, c]]
    elif axis == 'y':
        m = [[c, z, s], [z, o, z], [-s, z, c]]
    else:
        m = [[c, -s, z], [s, c, z], [z, z, o]]
    return np.stack([np.stack(r, -1) for r in m], -2)


def euler(x, y, z):
    """rotation about x, then y, then z (fixed axes), angles in radians"""
    return _R('z', z) @ _R('y', y) @ _R('x', x)


def read_asf(path):
    sec, bones, hier, root, cur = None, {}, {}, {}, None
    for ln in open(path, encoding='latin-1'):
        s = ln.strip()
        if not s or s.startswith('#'):
            continue
        if s.startswith(':'):
            sec = s.split()[0][1:]
            continue
        w = s.split()
        if sec == 'root':
            root[w[0]] = w[1:]
        elif sec == 'bonedata':
            if w[0] == 'begin':
                cur = {'dof': []}
            elif w[0] == 'end':
                bones[cur['name']] = cur
            elif w[0] == 'name':
                cur['name'] = w[1]
            elif w[0] == 'direction':
                cur['dir'] = np.array(w[1:4], float)
            elif w[0] == 'length':
                cur['length'] = float(w[1])
            elif w[0] == 'axis':
                cur['axis'] = np.array(w[1:4], float)
            elif w[0] == 'dof':
                cur['dof'] = w[1:]
        elif sec == 'hierarchy':
            if w[0] in ('begin', 'end'):
                continue
            for c in w[1:]:
                hier[c] = w[0]
    order, todo = [], [b for b in bones]
    done = {'root'}
    while todo:
        for b in list(todo):
            if hier[b] in done:
                order.append(b)
                done.add(b)
                todo.remove(b)
    return {'bones': bones, 'hier': hier, 'root': root, 'order': order}


def read_amc(path):
    data = {}
    for ln in open(path, encoding='latin-1'):
        w = ln.split()
        if not w or w[0][0] in '#:':
            continue
        if len(w) == 1:
            continue
        data.setdefault(w[0], []).append(w[1:])
    return {k: np.array(v, float) for k, v in data.items()}


def fk(sk, amc):
    """global rotation G[bone] (F,3,3) and the position of the far end of every bone P[bone] (F,3)"""
    d2r = np.pi / 180
    rt = amc['root']
    F = len(rt)
    ro = np.array(sk['root'].get('orientation', [0, 0, 0]), float) * d2r
    C0 = euler(*ro)
    G = {'root': C0 @ euler(rt[:, 3] * d2r, rt[:, 4] * d2r, rt[:, 5] * d2r) @ C0.T}
    P = {'root': rt[:, :3].copy()}
    for b in sk['order']:
        bone, par = sk['bones'][b], sk['hier'][b]
        C = euler(*(bone['axis'] * d2r))
        a = np.zeros((F, 3))
        if b in amc:
            for j, d in enumerate(bone['dof']):
                a[:, 'xyz'.index(d[1])] = amc[b][:, j] * d2r
        G[b] = G[par] @ C @ euler(a[:, 0], a[:, 1], a[:, 2]) @ C.T
        P[b] = P[par] + bone['length'] * (G[b] @ bone['dir'])
    return G, P


def yxz(R):
    """R = Ry(a) Rx(b) Rz(c)  ->  a (turn), b (nod / lean forward), c (tilt sideways)"""
    b = -np.arcsin(np.clip(R[..., 1, 2], -1, 1))
    a = np.arctan2(R[..., 0, 2], R[..., 2, 2])
    c = np.arctan2(R[..., 1, 0], R[..., 1, 1])
    return a, b, c


def smooth(x, sig):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(x, sig, axis=0, mode='nearest')


def load(clip, folder):
    """clip like '12_04'. Returns a dict of channels at the clip's own frame rate."""
    subj = clip.split('_')[0]
    cache = os.path.join(folder, clip + '.npz')
    if os.path.exists(cache):
        z = np.load(cache)
        return {k: z[k] for k in z.files}
    sk = read_asf(os.path.join(folder, subj + '.asf'))
    amc = read_amc(os.path.join(folder, clip + '.amc'))
    G, P = fk(sk, amc)
    B = sk['bones']
    fps = 60.0 if subj.lstrip('0') in FPS60 else 120.0
    Th = G['thorax']
    ThT = np.swapaxes(Th, 1, 2)
    out = {'fps': np.array(fps), 'n': np.array(len(Th))}
    larm = B['lhumerus']['length'] + B['lradius']['length']
    for s in 'lr':
        clav = B[s + 'clavicle']['length'] * B[s + 'clavicle']['dir']          # shoulder, fixed in the chest frame
        S = P['thorax'] + np.einsum('fij,j->fi', Th, clav)
        arm = B[s + 'humerus']['length'] + B[s + 'radius']['length']
        out[s + 'w'] = np.einsum('fij,fj->fi', ThT, P[s + 'radius'] - S) / arm     # wrist
        out[s + 'e'] = np.einsum('fij,fj->fi', ThT, P[s + 'humerus'] - S) / arm    # elbow
        out[s + 's'] = np.einsum('fij,fj->fi', ThT, P[s + 'clavicle'] - S) / arm   # how far the shoulder itself shrugs
        out[s + 'n'] = np.einsum('fij,fjk,k->fi', ThT, G[s + 'hand'], np.array([0, -1.0, 0]))   # palm
        out[s + 'f'] = amc[s + 'fingers'][:, 0] if s + 'fingers' in amc else np.zeros(len(Th))
        out[s + 'clav'] = clav / arm
    # the chest against the direction the actor is facing (slow turning on the spot is taken out)
    f = G['root'] @ np.array([0, 0, 1.0])
    yaw = np.unwrap(np.arctan2(f[:, 0], f[:, 2]))
    H = _R('y', smooth(yaw, fps * 1.5))
    tw, le, si = yxz(np.swapaxes(H, 1, 2) @ Th)
    out['twist'], out['lean'], out['side'] = tw, le, si
    hy, hp, hr = yxz(ThT @ G['head'])
    out['hy'], out['hp'], out['hr'] = hy, hp, hr
    out['ry'] = (P['root'][:, 1] - np.median(P['root'][:, 1])) / larm                 # the hips dipping and rising
    out['headc'] = np.einsum('fij,fj->fi', ThT, P['head'] - P['thorax']) / larm
    np.savez_compressed(cache, **out)
    return out
