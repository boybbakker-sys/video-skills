---
name: mascotte-3d
description: Create, rig and animate a 3D mascot character — A-pose turnaround, multiview-to-3D GLB, Blender rig with range-of-motion test, logo decals, mocap retarget and web export. Use when the user wants a new 3D mascot or character, or a rig/animation fix on an existing one.
---

# 3D-mascotte (game-designer werkwijze)

**Nooit** een fixlus in code starten voor vervormingsfouten: ga terug naar rig of weights in Blender. Laat nooit iets zien zonder contactsheet.

## 1. Ontwerp
1. Eerst een stijlbeeld, dan een **A-pose-turnaround**: armen ±45°, overal ruimte tussen ledematen, open handen, neutraal gezicht, vlak licht. Controleer dat niets elkaar raakt.
2. Geen losse lichaamsdelen genereren (maten en stijl kloppen dan niet, naden).
3. Zet het **echte logo** van de klant er meteen op, ook in de eerste preview.
4. Vraag akkoord voor betaalde generaties en stel geen betaalde shortcuts voor als bestaande bestanden volstaan.

## 2. 3D-model
- Multiview-naar-3D met 4 bijgesneden aanzichten. "Left" = camera aan de linkerkant van het personage, dus het gezicht kijkt in het beeld naar links.
- Kijk of de armen los zijn en de benen ruimte hebben; anders kun je niet riggen.
- Logo's gaan vaak verloren bij het genereren: plaats ze als **decals** (raycast-conform vlak 2,5 mm boven het oppervlak, alpha-clip).

## 3. Rig en controle (Blender, headless)
- Standaardskelet, harde onderdelen 100% aan één bot, automatische of geschilderde weights op zachte gewrichten, gewrichtslimieten.
- **Range-of-Motion-test** van 4 kanten + contactsheet (8 momenten, voor + achter) voor je iets laat zien.
- Wis custom split normals na bewerkingen. Strijk nooit vertexposities glad over UV-naden (ogen scheuren); maak normals glad.
- QA-hulpmiddelen: clay-weergave, close-ups van elke naad en elk logo, een glitchvanger op maximale versnelling per clip.

## 4. Bewegingen
- Gebruik **mocap**, geen met de hand ingetikte gebaren (die ogen houterig). Zie de skill `mocap-beweging`. Kalibreer op de rust-idle van de bron.
- Per personage afstemmen: een kostuum is trager en zachter, vinyl harder. Bijbeweging voor oren, kuif of capuchon.
- Wijzen naar iets: IK per frame op arm en stok. Lussen gebruiken hele sinus-veelvouden, zodat er geen sprong op de lusnaad zit.

## 5. Web
- Export: glTF-Transform resize 2048 → webp → meshopt/Draco; clips in een apart bestand. Budget: web ±3 MB, mini <1,5 MB.
- Test met een headless script op de echte GPU (een verborgen browservenster pauzeert rAF).
- Laat zien wat de gebruiker op **zijn eigen toestel** ziet (telefoon, standaardkwaliteit), niet de beste render.

## 6. Afronden
Contactsheet + korte video naar de gebruiker, commit in een privé repo (Git LFS voor glb/mp4) en de projectnotities bijwerken.
