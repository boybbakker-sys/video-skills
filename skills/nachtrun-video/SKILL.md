---
name: nachtrun-video
description: Overnight or batch production of short social videos (Reels/TikTok, 9:16) in Remotion — planning, voice, render, phone-safe export, per-video QA and the morning report. Use when the user says "nachtrun", "maak 20 video's", "ik ga slapen, maak ..." or asks for a series of reels.
---

# Nachtrun video's

De gebruiker slaapt of is weg en wil 's ochtends een reeks bruikbare video's. Je werkt zelfstandig, maar **post, pusht en publiceert niets**. Kwaliteit gaat voor aantal: maak geen bijna-dubbele video's om het aantal te halen.

## 0. Voor je begint
1. Lees de notities van de klant en van de vorige run. Hervat altijd vanuit `VOORTGANG.md` / `LEES-MIJ-EERST.md` als die er al is.
2. Houd de computer wakker voor de duur van de run.
3. Budgetrem: controleer het verbruik elke ~2 video's; stop ruim voor de limiet en schrijf eerst het rapport.
4. Beloof geen getimede updates. Maximaal één zware bouw-agent tegelijk op een zwakke pc.
5. Schrijf een wachtrij in `VOORTGANG.md` (volgorde, vorm, status) en werk die van boven naar beneden af. Maak elke video af en keur hem voor je aan de volgende begint.

## 1. Kwaliteitslat
- Elke video is een **verhaal**, geen formatsjabloon. Wissel per video van vorm, muziek en tempo.
- Echt geluid voorop (ASMR, bar, keuken, foley onder slowmotion, J-cuts).
- Maximaal één redactionele tekstregel per video, en één signature-beweging (tekst met video erin, film burn, handgetekende pijl, match cut).
- Vermijd AI-tells: woord-voor-woord pop-ondertitels met gekleurd woord, cuts strak op de beat, tekstvak op elk shot, whip/glitch-packs.
- Feiten **alleen** uit bronnen van de klant (site, posters). Nooit events, prijzen of claims verzinnen. Fictieve bedrijven heten "Bedrijfsnaam B.V.".
- Leg per klant vast wat niet in beeld mag (bijvoorbeeld alcohol op TikTok) en of personeel toestemming gaf.

## 2. Pijplijn (bestaande code hergebruiken)
- Eén Remotion-project per klant, met formats, een explainer-sjabloon en stem-scripts die je hergebruikt. Stem via ElevenLabs; de sleutel en het stem-id staan in `.env` van het project.
- Ruwe clips: eerst normaliseren (HDR naar SDR), alleen stabiliseren bij zichtbare trilling.
- **Bundel één keer** nadat alle clips klaar zijn (`npx remotion bundle --out-dir=out/<naam>-bundle`) en render vanuit die bundel. Remotion kopieert `public/` bij het bundelen en crasht op `.tmp`-bestanden van lopende jobs.
- Renderlussen: `</dev/null` achter npx, `ffmpeg -nostdin`. Een achtergrondwachtrij wordt na ~2 uur gestopt; herstart de keten dan.

## 3. Export (telefoonveilig)
`yuv420p`, tv-range, H.264 level 4.1, `+faststart`, loudnorm −14 LUFS. Controleer op decodefouten: `ffmpeg -v error -i f.mp4 -f null -`.

Dit staat klaar als script (alleen ffmpeg en numpy nodig, draai met `python -X utf8 -I`):
- `scripts/export_phone.py in.mp4 [uit.mp4]` zet elke video om naar 8-bit H.264 High@4.1 met loudnorm. HDR-bronnen gaan eerst naar SDR. Dit is nodig omdat 10-bit exports (High 10 / Main 10, komt veel uit stem- en videodiensten) op veel telefoons en in WhatsApp niet afspelen.
- `scripts/check_video.py f.mp4` is de keuringspoort: codec, formaat, decodefouten, zwarte begin- of eindbeelden, bevroren stukken, stilstaande laatste seconde en een niet-stille staart. Exitcode 1 bij problemen.

## 4. Verplichte QA per video
- Stem: transcript naast het script, overeenkomst ≥ 0,95; kernwoorden en het CTA-woord apart controleren.
- Geen afgekapte staarten: de laatste 40 ms moeten stil zijn. Fade-in/out + 200 ms pad per clip; ≥ 0,7 s pauze tussen zinnen.
- Geen zwarte opening: het eerste shot mag niet pas op de eerste beat beginnen.
- Alle tekst binnen de safe zone (y 200–1560 op 1080×1920). Ondertitels mogen niet uit beeld lopen.
- Muziek: vraag gegenereerde muziek ≥ 12 s langer aan dan nodig; laag volume, geduckt onder de stem.
- Haal **stills uit het eindbestand** van elk hoofdstuk en bekijk ze echt voor je "klaar" zegt.
- **Eindkeuring met contactvellen** (met `scripts/contact_sheet.py`, of met `sheet.mjs` uit de skill `teardown`; beide werken op elke mp4):
  - elke 0,5 s een beeld geeft het hele verloop;
  - elke 0,1 s rond de snelste overgang laat haperingen en flitsen zien;
  - op 360 px breed is het de telefoontest: is de kerntekst nog leesbaar?
  - Beoordeel **alleen wat er in beeld staat**, niet wat je bedoelde. Geef cijfers van 1 tot 10 voor: hook in 2 s, leesbaar op de telefoon, beweging, afwisseling, sync met de stem, huisstijl. Fix de **3 laagste**, render opnieuw en keur opnieuw.
- Je kunt geen audio horen: schrijf per video "luisterpunten" voor de gebruiker op.

## 5. Oplevering
- Eén map per run, genummerd in postvolgorde, plus covers.
- `LEES-MIJ-EERST.md`: per video de vorm, CTA, luisterpunten en gevoeligheden; daarna een postkalender. Ook `BIJSCHRIFTEN.md`.
- Ruim tijdelijke bestanden op (Chrome-profielen, Remotion-bundels in de temp-map).
