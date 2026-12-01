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

## Nog in te vullen


- Contactgegevens: `hallo@easy-by.nl` en `06 00 00 00 00` zijn voorbeeldwaarden (zoek op `MOCK`).
- Het mini-scanformulier opent het mailprogramma van de bezoeker (mailto); er is geen externe formulierdienst.
- De namen en cijfers in de rapportvoorbeelden zijn voorbeelddata.
