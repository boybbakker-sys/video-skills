"""Contact sheets from the FINAL video file (judge what is on screen, not what you meant).
Use:
  python -X utf8 -I contact_sheet.py f.mp4                      -> f_sheet_full.jpg (a frame every 0.5 s)
  python -X utf8 -I contact_sheet.py f.mp4 --every 0.25
  python -X utf8 -I contact_sheet.py f.mp4 --around 6.2 --span 1.0 --step 0.1   -> f_sheet_6.2.jpg (stutter/flash check)
  python -X utf8 -I contact_sheet.py f.mp4 --phone              -> add a 360 px wide phone-legibility sheet
Needs ffmpeg on PATH."""
import argparse
import os
import subprocess

ap = argparse.ArgumentParser()
ap.add_argument('video')
ap.add_argument('--every', type=float, default=.5)
ap.add_argument('--around', type=float)
ap.add_argument('--span', type=float, default=1.0)
ap.add_argument('--step', type=float, default=.1)
ap.add_argument('--cols', type=int, default=8)
ap.add_argument('--width', type=int, default=270)
ap.add_argument('--phone', action='store_true')
a = ap.parse_args()
base = os.path.splitext(a.video)[0]


def sheet(out, fps, width, ss=None, t=None, cols=a.cols):
    pre = []
    if ss is not None:
        pre = ['-ss', '%.3f' % ss, '-t', '%.3f' % t]
    vf = 'fps=%s,scale=%d:-1,tile=%dx%d' % (fps, width, cols, 20)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error'] + pre + ['-i', a.video, '-vf', vf, '-frames:v', '1', '-q:v', '3', out], check=True)
    print('written:', out)


if a.around is not None:
    ss = max(0, a.around - a.span / 2)
    sheet('%s_sheet_%s.jpg' % (base, a.around), 1 / a.step, a.width, ss, a.span)
else:
    sheet(base + '_sheet_full.jpg', 1 / a.every, a.width)
if a.phone:
    sheet(base + '_sheet_phone360.jpg', 1, 360, cols=4)
