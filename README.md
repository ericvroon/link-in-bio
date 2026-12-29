# link-in-bio

De inhoud van de link-in-bio pagina's van Mezzogiorno. GitHub Pages publiceert de branch `main` op https://ericvroon.github.io/link-in-bio/ en de website toont die pagina's in een venster (iframe).

- `posts/`: de laatste posts bovenaan, dan eerdere posts en producten.
- `nl/` en `en/`: de vorige versie, met vaste tegels. Laat deze staan zolang de website ze nog gebruikt.

Een nieuwe post toevoegen:

1. Zet een liggende uitsnede van het beeld (900 pixels breed) in `posts/fotos/`.
2. Voeg de post toe aan `posts/posts.json`, met datum, titel, tekst, knop en link in het Nederlands en Engels.
3. Draai `python3 posts/bouw.py`. De nieuwste post komt groot bovenaan, de vier daarvoor eronder. Zijn er nog geen vijf posts, dan vullen boeren de lege plekken.

Let op:

- Voeg een post pas toe als hij echt online staat.
- Het venster heeft een vaste hoogte en geen schuifbalk. Houd titels en teksten kort en controleer op telefoonformaat of alles past.
- Deze repository is openbaar: zet hier alleen inhoud in die op de pagina mag staan.

De lettertypes Newsreader en Hanken Grotesk zijn vrij te gebruiken (zie `fonts/`).
