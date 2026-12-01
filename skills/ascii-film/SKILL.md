---
name: ascii-film
description: A short film (Reels/TikTok, 9:16) drawn entirely in coloured text characters from a 3D scene that lives in one HTML page — WebGL scene, character pass, frame-by-frame recording with the real graphics card, sound from code, and a frame-by-frame check for frozen pictures. Use when the user wants an "ASCII video", a film "in tekens" or a code-only animation without recordings or purchased assets.
---

# Film in tekens (ASCII) uit één HTML-pagina

Alles komt uit code: geen eigen opnames, geen gekochte beelden. De film is één HTML-pagina die elk moment van de film kan tekenen als je haar de tijd geeft.

## 1. Opbouw van de pagina
- **Scène:** WebGL2, één schermvullende driehoek, de scène als afstandsfuncties (raymarching). Figuren krijgen een skelet in JavaScript (schouders, twee-bots-IK per arm) en de gewrichten gaan als uniforms naar de shader.
- **Tekens:** een tweede pass verdeelt het beeld in cellen, neemt per cel de gemiddelde kleur en helderheid en kiest een teken uit een oplopende reeks zoals `" .':;-=+*oxX#%@W"`. Kleur blijft de kleur van de scène, de achtergrond is zwart.
- **Tekst in beeld** teken je in hetzelfde raster en hetzelfde lettertype, anders oogt hij als een los laagje.
- **Tijd is een parameter.** De houding en de camera zijn een pure functie van de filmtijd: geen `Date.now()`, geen toestand die van het vorige beeld afhangt. Alleen dan kun je losse beelden opvragen en per beeldje opnemen.
- Pagina-modi: `?shots=t1,t2,...` (losse beelden naast elkaar) en `?rec=1&fps=30&dur=18` (alle beelden na elkaar). De pagina stuurt elk beeld als JPEG naar een lokale server.

## 2. Opnemen
`scripts/render.mjs` start een kleine server en headless Chrome **met de echte videokaart** (geen `--disable-gpu`), vangt de beelden op en laat ffmpeg er een mp4 van maken.
- `node render.mjs shots 1.5,2.9,8.8 540 960 1 ascii` → `shots.jpg`, ongeveer een halve minuut. Doe dit na elke wijziging.
- `node render.mjs rec 18 1.25 ascii` → `film-stil.mp4` (1080×1920, zonder geluid), ongeveer 9 minuten voor 18 seconden.
- Geef elke versie een eigen poort en eigen beeldenmap als er meer tegelijk loopt. Ruim na een afgebroken opname het proces op de poort op.

## 3. Geluid uit code
- Kale sinussen en ruis klinken goedkoop. Bouw klanken zoals ze ontstaan: slagen als een som van uitstervende trillingen (ijzer, steen, huid), stemmen als bron plus klinkerfilters, en alles door de galm van één ruimte.
- Leg vast op welke tijden iets moet klinken en meet achteraf: piek, stiltes, en of de klappen op de tel vallen.
- Je kunt het resultaat niet horen. Schrijf op wat de gebruiker moet beluisteren.
- Een nummer van iemand anders eronder: alleen als de gebruiker zegt dat het mag. Leg het zachter onder de effecten en begrens de som.

## 4. Keuren
- **Kijk naar het eindbestand**, niet naar wat je bedoelde: haal een strook beelden uit de mp4 (`ffmpeg -ss A -t B -i film.mp4 -vf "fps=5,scale=300:-1,tile=9x2" -frames:v 1 strook.jpg`).
- **Stilstand meten:** `python scripts/stil.py film.mp4 motion.js` geeft per tiende seconde hoeveel het beeld verandert en waar het helemaal stilstaat. Een zwart begin of einde, een bevroren pauze en een bijna stil eindbeeld voelen op een telefoon als een vastgelopen video.
- In tekens zie je langzame, kleine bewegingen niet. Wat moet leven, moet de camera of een hele arm verplaatsen.

## 5. Lessen uit de praktijk
- **Eén gebaar met een groot gevolg is sterker dan veel gebaren.** Een figuur dat drie seconden met zes armen zwaait, wordt grappig. Laat hem stilstaan en laat de omgeving het werk doen.
- **Laat het gevolg zien.** Na elke actie snijd je naar wat die actie doet. Eerst één ding van dichtbij (één scherm dat aanspringt), dan pas het veld.
- **Een buitenstaander moet het voorwerp herkennen.** Lichtpuntjes zijn geen computers; een monitor op een voet met een knipperende cursor wel.
- **Beweging:** met de hand getypte houdingen ogen generiek. Zet echte bewegingsopnames op het skelet, zie de skill `mocap-beweging`.
- **Telefoonbestand:** H.264, `yuv420p`, `+faststart`, ongeveer 8 Mbit/s; houd het onder de 30 MB.
- Patch-scripts met `\n` of andere backslashes niet via een shell-heredoc schrijven: die worden verminkt. Schrijf het script als bestand.
