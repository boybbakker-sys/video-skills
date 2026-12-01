# Video-skills

Claude Code-skills voor het maken van video's uit code.

| Skill | Waarvoor |
|---|---|
| [`nachtrun-video`](skills/nachtrun-video/SKILL.md) | Een hele reeks korte 9:16-video's (Reels/TikTok) in één keer met Remotion: planning, render, telefoonveilige export, keuring per video, ochtendrapport. |
| [`ascii-film`](skills/ascii-film/SKILL.md) | Een korte film die helemaal uit gekleurde tekens bestaat, vanuit een 3D-scène in één HTML-pagina: opnemen per beeldje, geluid uit code, meten op stilstaande beelden. |
| [`mocap-beweging`](skills/mocap-beweging/SKILL.md) | Opnames van echte mensen op een eigen figuur zetten, zodat beweging niet generiek oogt. Met de scripts om te lezen, zoeken, overzetten en controleren. |
| [`mascotte-3d`](skills/mascotte-3d/SKILL.md) | Een 3D-mascotte ontwerpen, riggen, laten bewegen en naar het web brengen. |

## Installeren
Kopieer de mappen uit `skills/` naar `~/.claude/skills/` (op Windows `C:\Users\<naam>\.claude\skills\`).

## Wat er buiten deze repo bij hoort
- **Skills van anderen** staan hier bewust niet in; installeer ze bij de bron: de Remotion-skills van Remotion zelf, de GSAP-skills van GSAP, en `teardown` (voor de contactvellen in de keuring).
- **Bewegingsopnames** haal je zelf op bij mocap.cs.cmu.edu; ze staan niet in deze repo.
- Python met `numpy`, `scipy` en `opencv-python`; Node, Chrome en ffmpeg voor het opnemen.
- Sleutels (bijvoorbeeld voor een stemdienst) staan in `.env` van je eigen project en horen nooit in deze repo.
