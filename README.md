# EasyBY-website

De website van easy-by.nl: de twee diensten van EasyBY (Tijdwinst en de AI-scan), het aanbod met prijzen, een voorbeeldrapport en een inlogpagina die doorstuurt naar het klantenservicebord van een winkel (`<winkel>.easy-by.nl`).

Statische HTML en CSS, zonder build-stap of server-code.

| Bestand | Wat |
|---|---|
| `index.html` | Voorpagina: kernbelofte, onze diensten, aanbod met prijzen, vragen |
| `mini-scan.html` | Gratis mini-scan aanvragen (formulier dat een mail opstelt) |
| `over-ons.html` | Over EasyBY en contact |
| `tijdwinst.html` | Dienst Tijdwinst (automatisering): werkwijze in vier stappen, wat in het Tijdwinstrapport staat |
| `ai-scan.html` | Dienst AI-scan (AI-vindbaarheid): wat we meten, werkwijze in vijf stappen, prijzen |
| `klantenservice.html` | De klantenservice-automatisering, als voorbeeld van Tijdwinst |
| `voorbeeldrapport.html` | Voorblad en samenvatting van een AI-scanrapport en een Tijdwinstrapport, gevuld met voorbeelddata |
| `blog/` | De blog: `blog/index.html` (overzicht), een map per artikel (`blog/<slug>/index.html`) en `blog/feed.xml` (RSS). Gemaakt door `tools/blog.py`: niet met de hand aanpassen |
| `tools/blog-artikelen/` | De artikelen: één bestand per artikel, met bovenaan een gegevensblok (titel, samenvatting, onderwerp, publicatiedatum, verwante artikelen, bronnen, afbeelding). Uitleg bovenin `tools/blog.py` |
| `tools/blog.py` | Maakt de blogpagina's, "Lees ook" per artikel, de RSS-feed en het blogdeel van `sitemap.xml` en `llms.txt`. Artikelen met een datum in de toekomst slaat het over |
| `tools/afbeelding.py` | Maakt van één foto de blogafbeeldingen in `beeld/blog/` (16:9 in twee formaten, plus 1200 × 630 voor het delen) |
| `.github/workflows/blog-planning.yml` | Draait `tools/blog.py` elke ochtend om 06:17 (en na elke wijziging in de artikelen) en zet het resultaat op `main`. Zo verschijnt een gepland artikel vanzelf op de publicatiedatum |
| `privacy.html` | Privacyverklaring (concept, laten nakijken) |
| `inloggen.html` | Naam van de winkel invullen, door naar het bord. Het inloggen zelf gebeurt op het bord |
| `archief/` | Weggehaalde blokken om later terug te zetten (geen pagina's van de site). Nu: `waarom-nu.html` |
| `404.html` | Pagina voor adressen die niet bestaan (absolute paden, want GitHub Pages toont hem op elk adres) |
| `beeld/` | Foto's voor de site (WebP, in twee formaten) |
| `beeldmerk.svg` | Het beeldmerk: "BY" in wit op een groene tegel (letters als paden, geen lettertype nodig). Gebruikt in de footer en op Over ons |
| `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-512.png`, `og.png` | Het beeldmerk als icoon in het tabblad en op het beginscherm, en de afbeelding bij het delen van een link |
| Meting | GoatCounter zonder cookies, dashboard op easyby.goatcounter.com. De naam staat in `<meta name="goatcounter">` op elke pagina; leeg maken zet de meting uit |
| `sitemap.xml`, `robots.txt`, `llms.txt` | Voor zoekmachines en AI-assistenten: welke pagina's er zijn, wat ze mogen lezen, en een korte uitleg over EasyBY |
| `tokens.css` | De EasyBY-huisstijl (kleuren, lettertype, vormen). Pas de huisstijl alleen hier aan |
| `site.js` | Carrousel "Wist je dat?" (wisselt automatisch, pauzeert bij muis, focus of pauzeknop). Beweging: rapportbladen komen op, cijfers tellen op, balken, streepjes en de tijdlijn lopen vol, één keer, de eerste keer dat ze in beeld komen. Niets bij voorkeur voor minder beweging |
| `base.css`, `site.css` | Basisregels en de opmaak van de pagina's. De rapportonderdelen (`.r-…`) volgen de pdf-huisstijl uit tool-notion-automatisering |
| `fonts/` | Public Sans (SIL Open Font License, zie `fonts/OFL.txt`) |

Bekijken: open `index.html` in de browser.

## Een blogartikel toevoegen of plannen

1. Kopieer een bestand uit `tools/blog-artikelen/` naar `tools/blog-artikelen/<slug>.html` (de slug wordt het adres: `easy-by.nl/blog/<slug>/`).
2. Vul het gegevensblok in. `datum` is de publicatiedatum: ligt die in de toekomst, dan is het artikel gepland.
3. Link in de tekst naar andere artikelen met `../<slug>/index.html` en naar pagina's van de site met `../../<pagina>.html`. Een link naar een artikel dat nog niet verschenen is, laat het script weg tot het verschijnt.
4. Afbeelding (optioneel): `python3 tools/afbeelding.py <foto> <slug>` en zet `"afbeelding": "<omschrijving>"` in het gegevensblok.
5. Draai `python3 tools/blog.py` en maak een pull request. Na de merge verschijnt het artikel op de publicatiedatum.

## Nog in te vullen


- Contactgegevens: `hallo@easy-by.nl` en `06 00 00 00 00` zijn voorbeeldwaarden (zoek op `MOCK`).
- Het mini-scanformulier opent het mailprogramma van de bezoeker (mailto); er is geen externe formulierdienst. Opent er niets, dan kan de bezoeker de aanvraag kopiëren en zelf mailen.
- De privacyverklaring en het eerste blogartikel zijn concepten (zoek op `CONCEPT`).
- De namen en cijfers in de rapportvoorbeelden zijn voorbeelddata.
