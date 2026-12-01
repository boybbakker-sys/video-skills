"""QA gate for a short vertical video.
Use: python -X utf8 -I check_video.py file.mp4
Checks: phone-safe codec, size, audio, decode errors, black start/end, frozen stretches,
static last second, non-silent tail. Exit code 1 when problems are found."""
import json
import subprocess
import sys

import numpy as np


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


path = sys.argv[1]
probe = json.loads(run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', '-show_format', path]).stdout)
v = next(s for s in probe['streams'] if s['codec_type'] == 'video')
a = next((s for s in probe['streams'] if s['codec_type'] == 'audio'), None)
size_mb = int(probe['format']['size']) / 1e6
problems = []
print('file: %s  %.1f MB  %.1f s' % (path, size_mb, float(probe['format']['duration'])))
print('video: %s %s %s %sx%s %s' % (v['codec_name'], v.get('profile'), v.get('pix_fmt'), v['width'], v['height'], v.get('avg_frame_rate')))
if v['codec_name'] != 'h264' or v.get('pix_fmt') != 'yuv420p' or '10' in str(v.get('profile')):
    problems.append('NOT phone-safe: need 8-bit H.264 yuv420p (not High 10 / Main 10); run export_phone.py')
if (v['width'], v['height']) != (1080, 1920):
    problems.append('size is not 1080x1920 (ignore if not a 9:16 deliverable)')
if size_mb > 30:
    problems.append('larger than 30 MB')
print('audio:', (a['codec_name'] + ' ' + a.get('sample_rate', '')) if a else 'NONE')
if not a:
    problems.append('no audio track')

dec = run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-f', 'null', '-']).stderr.strip()
if dec:
    problems.append('decode errors: ' + dec.splitlines()[0])

if a:  # tail should be silent: last 40 ms
    dur = float(probe['format']['duration'])
    r = run(['ffmpeg', '-nostdin', '-v', 'info', '-ss', '%.3f' % max(0, dur - .04), '-i', path, '-af', 'volumedetect', '-vn', '-f', 'null', '-'])
    for line in r.stderr.splitlines():
        if 'max_volume' in line:
            mx = float(line.split('max_volume:')[1].split('dB')[0])
            print('last 40 ms max volume: %.1f dB' % mx)
            if mx > -40:
                problems.append('audio not silent in the last 40 ms (%.1f dB): clipped tail?' % mx)

num, den = (v.get('avg_frame_rate') or '30/1').split('/')
fps = (float(num) / float(den)) if float(den) else 30.0
W, H = 270, 480
proc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-an', '-vf', 'scale=%d:%d' % (W, H), '-pix_fmt', 'gray', '-f', 'rawvideo', '-'],
                        stdout=subprocess.PIPE)
prev, diff, bright = None, [], []
while True:
    buf = proc.stdout.read(W * H)
    if len(buf) < W * H:
        break
    g = np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.float32)
    bright.append(g.mean())
    if prev is not None:
        diff.append((np.abs(g - prev) > 12).mean())
    prev = g
proc.wait()
diff, bright = np.array(diff), np.array(bright)
n = max(1, int(fps * .3))
if len(bright) > n * 2:
    if bright[:n].mean() < 8:
        problems.append('black opening (first 0.3 s)')
    if bright[-n:].mean() < 8:
        problems.append('black ending (last 0.3 s)')
runs, i, z = [], 0, diff < .0005
while i < len(z):
    if z[i]:
        j = i
        while j < len(z) and z[j]:
            j += 1
        if (j - i) / fps > .5:
            runs.append('%.2f-%.2f' % ((i + 1) / fps, (j + 1) / fps))
        i = j
    else:
        i += 1
if runs:
    problems.append('frozen picture >0.5 s: ' + ', '.join(runs))
if len(diff) > fps and diff[-int(fps):].mean() < .002:
    problems.append('almost static last second (feels stuck on a phone)')

print('\nRESULT:', 'CLEAN' if not problems else 'PROBLEMS')
for p in problems:
    print(' -', p)
sys.exit(1 if problems else 0)
