"""Re-encode any video to a phone/WhatsApp-safe mp4: 8-bit H.264 High@4.1, yuv420p, tv range,
+faststart, ~8 Mbit/s, AAC, loudnorm -14 LUFS. HDR sources are tone-mapped to SDR.
Use: python -X utf8 -I export_phone.py in.mp4 [out.mp4] [--no-loudnorm] [--kbps 8000]"""
import json
import subprocess
import sys

args = [x for x in sys.argv[1:] if not x.startswith('--')]
src = args[0]
dst = args[1] if len(args) > 1 else src.rsplit('.', 1)[0] + '_phone.mp4'
kbps = 8000
if '--kbps' in sys.argv:
    kbps = int(sys.argv[sys.argv.index('--kbps') + 1])
    args = [x for x in args if x != str(kbps)]
    dst = args[1] if len(args) > 1 else src.rsplit('.', 1)[0] + '_phone.mp4'

p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', src],
                              capture_output=True, text=True).stdout)
v = next(s for s in p['streams'] if s['codec_type'] == 'video')
has_audio = any(s['codec_type'] == 'audio' for s in p['streams'])
hdr = v.get('color_transfer') in ('smpte2084', 'arib-std-b67')
vf = []
if hdr:
    vf.append('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p')
else:
    vf.append('format=yuv420p')
cmd = ['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', src, '-vf', ','.join(vf),
       '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-pix_fmt', 'yuv420p',
       '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
       '-b:v', '%dk' % kbps, '-maxrate', '%dk' % int(kbps * 1.5), '-bufsize', '%dk' % (kbps * 2),
       '-movflags', '+faststart']
if has_audio:
    cmd += ['-c:a', 'aac', '-b:a', '192k']
    if '--no-loudnorm' not in sys.argv:
        cmd += ['-af', 'loudnorm=I=-14:TP=-1.5:LRA=11']
cmd.append(dst)
print('source: %s %s %s%s' % (v['codec_name'], v.get('profile'), v.get('pix_fmt'), ' (HDR, tone-mapped)' if hdr else ''))
r = subprocess.run(cmd)
print('written:' if r.returncode == 0 else 'FAILED:', dst)
sys.exit(r.returncode)
