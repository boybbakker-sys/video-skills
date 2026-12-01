// Rendert film.html met de echte videokaart (headless Chrome).
//   node render.mjs shots 1.5,2.9,8.8 [breedte hoogte rs]   -> shots.jpg (beelden naast elkaar)
//   node render.mjs rec [dur] [rs]                            -> film-stil.mp4 (1080x1920, zonder geluid)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PAGE = 'film.html';
const FRAMES = path.join(HERE, 'frames');
const PORT = 8765, FPS = 30;
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const mode = process.argv[2];
let url, W, H, total = 0;
if (mode === 'shots') {
  W = +(process.argv[4] || 540); H = +(process.argv[5] || 960);
  url = `${PAGE}?shots=${process.argv[3]}&w=${W}&h=${H}&rs=${process.argv[6] || 1}&style=${process.argv[7] || 'ascii'}`;
} else if (mode === 'rec') {
  W = 1080; H = 1920;
  const dur = +(process.argv[3] || 17);
  total = FPS * dur;
  url = `${PAGE}?rec=1&w=${W}&h=${H}&fps=${FPS}&dur=${dur}&rs=${process.argv[4] || .75}&style=${process.argv[5] || 'ascii'}`;
  fs.rmSync(FRAMES, { recursive: true, force: true });
  fs.mkdirSync(FRAMES);
} else { console.log('gebruik: node render.mjs shots t1,t2 | rec'); process.exit(1); }

let got = 0, chrome;
const t0 = Date.now();
const body = req => new Promise(r => { const c = []; req.on('data', x => c.push(x)); req.on('end', () => r(Buffer.concat(c))); });
const server = http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x');
  if (u.pathname === '/' + PAGE) {
    res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
    res.end(fs.readFileSync(path.join(HERE, PAGE)));
  } else if (u.pathname === '/f') {
    fs.writeFileSync(path.join(FRAMES, 'f' + String(u.searchParams.get('i')).padStart(5, '0') + '.jpg'), await body(req));
    got++;
    if (got === 1) console.log('eerste beeld na', Math.round((Date.now() - t0) / 1000), 's');
    if (got % 60 === 0) console.log('beelden:', got, '/', total, 'na', Math.round((Date.now() - t0) / 1000), 's');
    res.writeHead(200); res.end('ok');
  } else if (u.pathname === '/shot') {
    fs.writeFileSync(path.join(HERE, 'shots.jpg'), await body(req));
    console.log('shots.jpg geschreven; ms per beeld:', u.searchParams.get('ms'), '; totaal', Math.round((Date.now() - t0) / 1000), 's');
    res.writeHead(200); res.end('ok');
  } else if (u.pathname === '/err') {
    console.log('FOUT uit de pagina:\n' + (await body(req)).toString());
    res.writeHead(200); res.end('ok');
    stop(3);
  } else if (u.pathname === '/done') {
    res.writeHead(200); res.end('ok');
    if (mode === 'rec') {
      console.log('klaar met opnemen:', got, 'beelden in', Math.round((Date.now() - t0) / 1000), 's');
      try { chrome.kill(); } catch {}
      const out = path.join(HERE, 'film-stil.mp4');
      const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(FRAMES, 'f%05d.jpg'),
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' });
      console.log('ffmpeg exit', r.status);
      stop(r.status || 0);
    } else stop(0);
  } else { res.writeHead(404); res.end(); }
});
function stop(code) { try { chrome.kill(); } catch {} server.close(); setTimeout(() => process.exit(code), 300); }
server.listen(PORT, () => {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'aigod-'));
  chrome = spawn(CHROME, ['--headless=new', '--no-first-run', '--hide-scrollbars', '--ignore-gpu-blocklist', '--enable-gpu-rasterization',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--user-data-dir=' + prof, `--window-size=${W},${H}`,
    `http://localhost:${PORT}/${url}`], { stdio: 'ignore' });
});
setTimeout(() => { console.log('TIMEOUT, beelden:', got); stop(2); }, (mode === 'rec' ? 80 : 8) * 60 * 1000);
