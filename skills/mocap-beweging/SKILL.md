---
name: mocap-beweging
description: Put recorded movement of real people (motion capture, ASF/AMC from the CMU Graphics Lab database) on your own character from code — parse the recordings, find usable strokes automatically, retarget each stroke between your own key poses, preview as stick figures and export a track for a web page. Use when hand-typed or eased movement looks generic or stiff and the user wants a code-only solution.
---

# Echte beweging op een eigen figuur

Zo doen gamemakers het ook: niemand typt beweging met de hand, ze nemen mensen op. Vrije opnames staan in de bewegingsbibliotheek van Carnegie Mellon (mocap.cs.cmu.edu).

## 0. Voorwaarden
- Lees de voorwaarden op de site zelf voor je iets ophaalt. Op het moment van schrijven: vrij te gebruiken, ook in iets wat je verkoopt, maar de opnames zelf niet doorverkopen. Zet de opnames daarom **niet** in een repo die je deelt; verwijs naar de bron.
- Vraag de gebruiker om akkoord voor het downloaden en haal alleen de clips op die je nodig hebt. De site vraagt om niet te crawlen.
- Vermelding: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."

## 1. Lezen (`scripts/asf.py`)
- ASF is het skelet, AMC de beweging. Voorwaartse kinematica: `G[bot] = G[ouder]·C·M·Cᵀ`, positie = ouder + lengte·G·richting, Euler `Rz·Ry·Rx` in graden. De rusthouding is een T-pose.
- De meeste clips zijn 120 beelden per seconde, enkele 60. Vingers zijn niet opgenomen.
- `load(clip, map)` geeft per clip kanalen in het frame van de borst, in eenheden van één armlengte: pols, elleboog en handpalm links en rechts, draai, buiging en zijwaartse buiging van de romp, en het hoofd. Het resultaat wordt als `.npz` bewaard.

## 2. Zoeken
- `scripts/scan.py`: per clip een samenvatting en de momenten waarop handen elkaar raken of beide polsen snel gaan.
- `scripts/moves.py`: losse slagen per hand (rust, reis, rust) met duur, topsnelheid en kromming.
- `scripts/sheet.py`: stokfiguurtjes van een stuk bronclip, om te zien wat de acteur doet.

## 3. Op het figuur zetten (`scripts/voorbeeld_beweging.py`)
- **Slag:** begin- en eindpunt zijn van jou (je eigen sleutelhoudingen), het pad ertussen is van de acteur. De slag van de acteur wordt geschaald en gedraaid tot zijn koorde op die van jou valt: `h = A + s·(w − w0)·Rᵀ`. Zo vallen klappen nog steeds op de tel en blijft het tempo en het uittrillen echt.
- **Rust:** de hand blijft waar hij is plus de drift van een echte hand, bijvoorbeeld uit langzame tai chi. Kies stukken waarin de hand nooit stilvalt.
- **Romp en hoofd:** het verschil ten opzichte van een referentiemoment van dezelfde acteur, in een venster.
- Handen die tegen elkaar liggen, krijgen dezelfde drift, anders drijven ze uit elkaar.
- De houding moet een pure functie van de tijd blijven, dan kun je ook bewegingsecho's en losse beelden maken.
- Uitvoer: 60 monsters per seconde als `const MO = {...}` voor de pagina.

## 4. Controleren
- Het script drukt af: afstand tussen de polsen op elk klapmoment, of een hand door hoofd of borst gaat, of een arm verder reikt dan hij lang is, topsnelheid en de hardste schok.
- `scripts/kijk.py motion.js uit.jpg t0:t1:stap` tekent het figuur als stokfiguurtjes van voren en van opzij, zonder videokaart. Kijk hiernaar voor je een hele film opneemt.

## 5. Lessen
- Echte beweging maakt een figuur niet vanzelf indrukwekkend. Veel echte gebaren achter elkaar oogt druk; kies weinig gebaren en laat het figuur ertussen stilstaan.
- Een acteur beweegt vaak ongelijk met beide handen. Neem voor de andere hand een andere opname als de schaal uit de hand loopt.
- Houd de laagste handen met een zachte ondergrens vrij van het eigen lichaam.
