#!/usr/bin/env python3
"""Maakt de blog van easy-by.nl uit de artikelen in tools/blog-artikelen/.

Elk artikel is één bestand, tools/blog-artikelen/<slug>.html. Bovenaan staat een
blok met gegevens tussen <!--- en --->, daaronder de HTML van het artikel zelf:

    <!---
    {
      "titel": "…",                 kop en paginatitel
      "kort": "…",                  samenvatting op de overzichtspagina en onder de kop
      "beschrijving": "…",          meta description voor Google (± 150 tekens)
      "onderwerp": "AI-vindbaarheid",  label; artikelen met hetzelfde onderwerp linken naar elkaar
      "datum": "2026-12-17",        publicatiedatum: vóór die dag staat het artikel nergens
      "bijgewerkt": "2026-12-20",   (optioneel) laatst bijgewerkt
      "afbeelding": "Een winkeleigenaar kijkt op zijn telefoon",  (optioneel) alt-tekst; de
                                    afbeelding zelf maak je met tools/afbeelding.py
      "verwant": ["ai-vindbaarheid"],  (optioneel) artikelen voor "Lees ook", vóór die met hetzelfde onderwerp
      "bronnen": [["Naam van de bron", "https://…"]],
      "cta": "ai-scan"              blokken halverwege en onderaan: "ai-scan" of "tijdwinst".
                                    Halverwege komt het blok vóór het middelste tussenkopje; zet
                                    <!-- cta --> in de tekst voor een eigen plek, of <!-- geen cta -->
    }
    --->

Op de gewone pagina's (zoals tijdwinst.html) kan een blok met een link naar een artikel
pas verschijnen als het artikel er is: zie schakel_paginablokken hieronder.

Draaien:  python3 tools/blog.py
Het script maakt blog/index.html, blog/<slug>/index.html, blog/feed.xml en werkt het
blogdeel van sitemap.xml en llms.txt bij. Artikelen met een datum in de toekomst
worden overgeslagen; .github/workflows/blog-planning.yml draait het script elke
ochtend, zodat een gepland artikel vanzelf verschijnt. Menu en footer komen uit
over-ons.html: draai het script opnieuw als die veranderen.
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BRON = os.path.join(ROOT, 'tools', 'blog-artikelen')
SITE = 'https://easy-by.nl'
MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus',
           'september', 'oktober', 'november', 'december']
ORG = {'@id': SITE + '/#organisatie'}

CTA = {
    'ai-scan': ('Benieuwd of AI jouw winkel noemt?',
                'Met de gratis mini-scan zie je binnen 3 werkdagen of AI je noemt, en of klopt wat het vertelt.',
                'Gratis mini-scan aanvragen', 'mini-scan.html'),
    'tijdwinst': ('Waar verlies jij tijd?',
                  'In een gratis bedrijfsbezoek, op locatie of online, zoeken we uit welk werk je kunt automatiseren en wat het oplevert.',
                  'Meer over Tijdwinst', 'tijdwinst.html'),
}


# Blok halverwege de tekst: (label, kop, tekst, knop, doel, tweede link, tweede doel)
TUSSEN_CTA = {
    'ai-scan': ('Gratis mini-scan', 'Noemt AI jouw winkel al?',
                'Vraag de gratis mini-scan aan. Binnen 3 werkdagen weet je of AI je noemt, en of klopt wat het over je vertelt.',
                'Check het gratis', 'mini-scan.html', 'Bekijk een voorbeeldrapport', 'voorbeeldrapport.html'),
    'tijdwinst': ('Gratis bedrijfsbezoek', 'Wat kosten jouw tijdlekken?',
                  'In een gratis bedrijfsbezoek, op locatie of online, zetten we je tijdlekken op een rij, met wat ze je per jaar kosten.',
                  'Plan een bedrijfsbezoek', 'tijdwinst.html', 'Bekijk een voorbeeldrapport', 'voorbeeldrapport.html'),
}


def tussen_cta(tekst, soort, p):
    """Zet een blok halverwege de tekst: op de plek van <!-- cta --> als die er staat,
    anders vóór het tussenkopje (h2) dat het dichtst bij het midden van de tekst ligt.
    Met <!-- geen cta --> in de tekst komt er geen blok."""
    if '<!-- geen cta -->' in tekst:
        return tekst.replace('<!-- geen cta -->', '')
    c = TUSSEN_CTA[soort]
    blok = ('<aside class="tussen-cta" aria-label="%s">\n'
            '  <div class="streepjes" aria-hidden="true"><i></i><i></i><i></i><i></i></div>\n'
            '  <span class="label label--green">%s</span>\n'
            '  <p class="tussen-cta__kop">%s</p>\n'
            '  <p>%s</p>\n'
            '  <p class="tussen-cta__knoppen"><a class="btn btn--ink" href="%s%s">%s</a> <a class="tussen-cta__link" href="%s%s">%s</a></p>\n'
            '</aside>\n') % (c[0], c[0], c[1], c[2], p, c[4], c[3], p, c[6], c[5])
    if '<!-- cta -->' in tekst:
        return tekst.replace('<!-- cta -->', blok, 1)
    koppen = [m.start() for m in re.finditer(r'<h2 id=', tekst)][1:]
    if not koppen:
        return tekst
    midden = len(tekst) / 2
    plek = min(koppen, key=lambda i: abs(i - midden))
    return tekst[:plek] + blok + '\n' + tekst[plek:]


def vandaag():
    """De datum in Nederland (CET/CEST), ook als het script in UTC draait."""
    if len(sys.argv) > 2 and sys.argv[1] == '--datum':
        return date.fromisoformat(sys.argv[2])
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo('Europe/Amsterdam')).date()
    except Exception:
        return (datetime.now(timezone.utc) + timedelta(hours=1)).date()


def datumtekst(d):
    d = date.fromisoformat(d)
    return '%d %s %d' % (d.day, MAANDEN[d.month - 1], d.year)


def lees_artikelen():
    artikelen = []
    for naam in sorted(os.listdir(BRON)):
        if not naam.endswith('.html'):
            continue
        tekst = open(os.path.join(BRON, naam), encoding='utf-8').read()
        m = re.match(r'\s*<!---(.*?)--->\s*', tekst, re.S)
        if not m:
            sys.exit('Geen gegevensblok bovenaan %s' % naam)
        a = json.loads(m.group(1))
        a['slug'] = naam[:-5]
        a['tekst'] = tekst[m.end():].strip()
        a.setdefault('bijgewerkt', a['datum'])
        a.setdefault('verwant', [])
        a.setdefault('bronnen', [])
        a.setdefault('cta', 'ai-scan')
        a['url'] = '%s/blog/%s/' % (SITE, a['slug'])
        woorden = len(re.sub(r'<[^>]+>', ' ', a['tekst']).split())
        a['leestijd'] = max(1, round(woorden / 200))
        basis = os.path.join(ROOT, 'beeld', 'blog', a['slug'])
        a['heeft_beeld'] = bool(a.get('afbeelding')) and os.path.exists(basis + '-800.webp')
        artikelen.append(a)
    return artikelen


# ── Sjabloon: kop, menu en footer uit over-ons.html ──
SJABLOON = open(os.path.join(ROOT, 'over-ons.html'), encoding='utf-8').read()
_kop_eind = SJABLOON.index('</head>')
# Versie van site.css in de link, zodat browsers na een stijlwijziging niet de oude versie tonen.
CSS_VERSIE = hashlib.sha1(open(os.path.join(ROOT, 'site.css'), 'rb').read()).hexdigest()[:8]
_main_begin = SJABLOON.index('<main>')
_main_eind = SJABLOON.index('</main>') + len('</main>')


def met_prefix(s, p):
    """Maakt relatieve verwijzingen goed vanuit een submap (p = '../' of '../../')."""
    return re.sub(r'((?:href|src)=")(?!https?:|/|mailto:|tel:|#)([^"]+)"',
                  lambda m: m.group(1) + p + m.group(2) + '"', s)


def pagina(p, titel, ogtitel, beschrijving, url, ogtype, ld, main, ogbeeld=None, extra_kop=''):
    kop = SJABLOON[:_kop_eind]
    kop = re.sub(r'<title>[^<]*</title>', lambda m: '<title>%s</title>' % html.escape(titel, quote=False), kop)
    for veld in ('name="description"', 'property="og:description"'):
        kop = re.sub(r'(%s content=")[^"]*' % re.escape(veld), lambda m: m.group(1) + html.escape(beschrijving), kop)
    kop = re.sub(r'(property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(ogtitel), kop)
    kop = kop.replace(SITE + '/over-ons.html', url)
    kop = kop.replace('og:type" content="website"', 'og:type" content="%s"' % ogtype)
    if ogbeeld:
        kop = kop.replace(SITE + '/og.png', ogbeeld)
    kop = met_prefix(kop, p).replace('site.css"', 'site.css?v=%s"' % CSS_VERSIE)
    kop += '  <link rel="alternate" type="application/rss+xml" title="Blog van EasyBY" href="%s/blog/feed.xml">\n' % SITE
    kop += extra_kop
    kop += '  <script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=2) + '\n  </script>\n'
    menu = SJABLOON[_kop_eind:_main_begin].replace(' aria-current="page"', '')
    menu = met_prefix(menu, p).replace('<a href="%sblog/index.html">' % p, '<a href="%sblog/index.html" aria-current="page">' % p)
    return kop + menu + main + met_prefix(SJABLOON[_main_eind:], p)


def kruimelpad(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}


def beeld_html(a, p, sizes, klasse, laden='lazy'):
    b = '%sbeeld/blog/%s' % (p, a['slug'])
    return ('<img class="%s" src="%s-800.webp" srcset="%s-800.webp 800w, %s-1536.webp 1536w" sizes="%s" '
            'width="1536" height="864" alt="%s" loading="%s">' % (klasse, b, b, b, sizes, html.escape(a['afbeelding']), laden))


def kaart(a, p, kop='h2'):
    beeld = beeld_html(a, p, '(max-width: 40rem) 100vw, 26rem', 'blogkaart__beeld') if a['heeft_beeld'] else ''
    return ('<li class="tile blogkaart%s">%s\n'
            '            <span class="label label--green">%s</span>\n'
            '            <%s><a href="%sblog/%s/index.html">%s</a></%s>\n'
            '            <p>%s</p>\n'
            '            <p class="blogkaart__meta"><time datetime="%s">%s</time> · %s min lezen</p>\n'
            '          </li>') % (' blogkaart--beeld' if beeld else '', beeld, html.escape(a['onderwerp']), kop, p, a['slug'],
                                  html.escape(a['titel']), kop, html.escape(a['kort']), a['datum'], datumtekst(a['datum']), a['leestijd'])


def lees_ook(a, gepubliceerd):
    andere = [x for x in gepubliceerd if x['slug'] != a['slug']]
    gekozen = [x for s in a['verwant'] for x in andere if x['slug'] == s]
    gekozen += [x for x in andere if x['onderwerp'] == a['onderwerp'] and x not in gekozen]
    gekozen += [x for x in andere if x not in gekozen]
    return gekozen[:3]


def zonder_geplande_links(tekst, gepubliceerd):
    """Haalt links naar artikelen die nog niet verschenen zijn weg (de tekst blijft staan)."""
    klaar = {a['slug'] for a in gepubliceerd}
    return re.sub(r'<a href="\.\./([a-z0-9-]+)/index\.html[^"]*">(.*?)</a>',
                  lambda m: m.group(0) if m.group(1) in klaar else m.group(2), tekst, flags=re.S)


def maak_artikel(a, gepubliceerd):
    p = '../../'
    a = dict(a, tekst=zonder_geplande_links(a['tekst'], gepubliceerd))
    inhoud = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', a['tekst'])
    a['tekst'] = tussen_cta(a['tekst'], a['cta'], p)
    c = CTA[a['cta']]
    bronnen = ''
    if a['bronnen']:
        bronnen = ('          <div class="artikel__bronnen">\n            <h2>Bronnen</h2>\n            <ol>\n%s\n            </ol>\n          </div>\n'
                   % '\n'.join('              <li><a href="%s" rel="noopener">%s</a></li>' % (html.escape(u), html.escape(n)) for n, u in a['bronnen']))
    verder = lees_ook(a, gepubliceerd)
    verder_html = ''
    if verder:
        verder_html = ('    <section class="section section--kalk lees-ook">\n      <div class="container">\n'
                       '        <h2>Lees ook</h2>\n        <ul class="blogkaarten">\n          %s\n        </ul>\n      </div>\n    </section>\n'
                       % '\n          '.join(kaart(x, p, 'h3') for x in verder))
    bijgewerkt = ''
    if a['bijgewerkt'] != a['datum']:
        bijgewerkt = ' · bijgewerkt <time datetime="%s">%s</time>' % (a['bijgewerkt'], datumtekst(a['bijgewerkt']))
    beeld = ''
    if a['heeft_beeld']:
        beeld = '\n        <figure class="artikel__beeld">%s</figure>' % beeld_html(a, p, '(max-width: 64rem) 100vw, 512px', '', 'eager')
    main = '''<main>
    <section class="intro">
      <div class="container{kopklasse}">
        <div class="artikel-kop__tekst">
        <nav class="kruimelpad" aria-label="Kruimelpad"><ol><li><a href="{p}index.html">Home</a></li><li><a href="{p}blog/index.html">Blog</a></li><li aria-current="page">{onderwerp}</li></ol></nav>
        <span class="label label--green eyebrow">{onderwerp}</span>
        <h1>{titel}</h1>
        <p class="lead">{kort}</p>
        <p class="artikel__meta"><time datetime="{datum}">{datumtekst}</time>{bijgewerkt} · {leestijd} min lezen · De vennoten van EasyBY</p>
        </div>{beeld}
      </div>
    </section>
    <section class="section">
      <div class="container artikel">
        <article class="artikel__tekst">
{tekst}
          <aside class="artikel__cta">
            <h2>{c0}</h2>
            <p>{c1}</p>
            <a class="btn btn--light" href="{p}{c3}">{c2}</a>
          </aside>
{bronnen}        </article>
        <nav class="inhoud" aria-label="Inhoud van dit artikel">
          <span class="label">In dit artikel</span>
          <ol>
{inhoud}
          </ol>
        </nav>
      </div>
    </section>
{verder}  </main>'''.format(p=p, onderwerp=html.escape(a['onderwerp']), titel=html.escape(a['titel']), kort=html.escape(a['kort']),
                            datum=a['datum'], datumtekst=datumtekst(a['datum']), bijgewerkt=bijgewerkt, leestijd=a['leestijd'],
                            beeld=beeld, kopklasse=' artikel artikel-kop' if a['heeft_beeld'] else '', tekst=a['tekst'], c0=c[0], c1=c[1], c2=c[2], c3=c[3], bronnen=bronnen,
                            inhoud='\n'.join('            <li><a href="#%s">%s</a></li>' % x for x in inhoud), verder=verder_html)
    ogbeeld = '%s/beeld/blog/%s-og.jpg' % (SITE, a['slug']) if a['heeft_beeld'] else SITE + '/og.png'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BlogPosting', '@id': a['url'] + '#artikel', 'headline': a['titel'], 'description': a['beschrijving'],
         'inLanguage': 'nl-NL', 'datePublished': a['datum'], 'dateModified': a['bijgewerkt'], 'mainEntityOfPage': a['url'],
         'url': a['url'], 'image': ogbeeld, 'author': ORG, 'publisher': ORG, 'about': a['onderwerp'],
         'wordCount': len(re.sub(r'<[^>]+>', ' ', a['tekst']).split()), 'isPartOf': {'@id': SITE + '/blog/#blog'}},
        kruimelpad([('Home', SITE + '/'), ('Blog', SITE + '/blog/'), (a['onderwerp'], a['url'])])]}
    extra = ('  <meta property="article:published_time" content="%s">\n  <meta property="article:modified_time" content="%s">\n'
             % (a['datum'], a['bijgewerkt']))
    if a['heeft_beeld']:
        extra += '  <link rel="preload" as="image" href="%sbeeld/blog/%s-800.webp" imagesrcset="%sbeeld/blog/%s-800.webp 800w, %sbeeld/blog/%s-1536.webp 1536w" imagesizes="(max-width: 64rem) 100vw, 512px">\n' % ((p, a['slug']) * 3)
    doel = os.path.join(ROOT, 'blog', a['slug'])
    os.makedirs(doel, exist_ok=True)
    open(os.path.join(doel, 'index.html'), 'w', encoding='utf-8').write(
        pagina(p, a['titel'] + ' · EasyBY', a['titel'], a['beschrijving'], a['url'], 'article', ld, main, ogbeeld, extra))


def maak_overzicht(gepubliceerd):
    p = '../'
    beschrijving = 'Praktische uitleg voor ondernemers over AI-vindbaarheid (gevonden worden in ChatGPT, Gemini en Google) en over werk automatiseren.'
    main = '''<main>
    <section class="intro">
      <div class="container">
        <span class="label label--green eyebrow">Blog</span>
        <h1>Over AI-vindbaarheid en tijd winnen</h1>
        <p class="lead">Praktische uitleg voor ondernemers: hoe klanten je vinden als ze AI om advies vragen, en hoe je terugkerend werk automatiseert.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <ul class="blogkaarten">
          %s
        </ul>
      </div>
    </section>
    <section class="band">
      <div class="container">
        <div class="band__in">
          <h2>Benieuwd wat AI over jouw winkel zegt?</h2>
          <a class="btn btn--ink" href="%smini-scan.html">Gratis mini-scan</a>
        </div>
      </div>
    </section>
  </main>''' % ('\n          '.join(kaart(a, p) for a in gepubliceerd), p)
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Blog', '@id': SITE + '/blog/#blog', 'name': 'Blog van EasyBY', 'url': SITE + '/blog/', 'inLanguage': 'nl-NL',
         'publisher': ORG, 'blogPost': [{'@id': a['url'] + '#artikel'} for a in gepubliceerd]},
        kruimelpad([('Home', SITE + '/'), ('Blog', SITE + '/blog/')])]}
    open(os.path.join(ROOT, 'blog', 'index.html'), 'w', encoding='utf-8').write(
        pagina(p, 'Blog over AI-vindbaarheid en automatisering · EasyBY', 'Blog over AI-vindbaarheid en automatisering',
               beschrijving, SITE + '/blog/', 'website', ld, main))
    return beschrijving


def maak_feed(gepubliceerd, beschrijving):
    items = '\n'.join('''    <item>
      <title>%s</title>
      <link>%s</link>
      <guid>%s</guid>
      <pubDate>%s</pubDate>
      <description>%s</description>
    </item>''' % (html.escape(a['titel']), a['url'], a['url'],
                  format_datetime(datetime.fromisoformat(a['datum'] + 'T07:00:00+01:00')), html.escape(a['kort']))
        for a in gepubliceerd)
    open(os.path.join(ROOT, 'blog', 'feed.xml'), 'w', encoding='utf-8').write('''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Blog van EasyBY</title>
    <link>%s/blog/</link>
    <atom:link href="%s/blog/feed.xml" rel="self" type="application/rss+xml"/>
    <description>%s</description>
    <language>nl-nl</language>
%s
  </channel>
</rss>
''' % (SITE, SITE, html.escape(beschrijving), items))


def vervang_blok(bestand, nieuw, begin, eind):
    pad = os.path.join(ROOT, bestand)
    t = open(pad, encoding='utf-8').read()
    i, j = t.index(begin) + len(begin), t.index(eind)
    open(pad, 'w', encoding='utf-8').write(t[:i] + '\n' + nieuw + t[j:])


def schakel_paginablokken(gepubliceerd):
    """Zet blokken op de gewone pagina's aan of uit, afhankelijk van of een artikel al verschenen is.

    Een blok dat naar een artikel linkt, staat in de pagina als
        <!-- artikel:<slug>
        ...HTML...
        -->
    zolang het artikel nog niet verschenen is (dan staat het als commentaar, zonder link),
    en als
        <!-- artikel:<slug> -->
        ...HTML...
        <!-- /artikel:<slug> -->
    zodra het verschenen is. Schrijf zelf de eerste vorm; het script wisselt."""
    klaar = {a['slug'] for a in gepubliceerd}
    aan = re.compile(r'<!-- artikel:([a-z0-9-]+) -->(.*?)<!-- /artikel:\1 -->', re.S)
    uit = re.compile(r'<!-- artikel:([a-z0-9-]+)\n(.*?)-->', re.S)
    for naam in sorted(os.listdir(ROOT)):
        if not naam.endswith('.html'):
            continue
        pad = os.path.join(ROOT, naam)
        t = open(pad, encoding='utf-8').read()
        n = aan.sub(lambda m: m.group(0) if m.group(1) in klaar else '<!-- artikel:%s\n%s-->' % (m.group(1), m.group(2).lstrip('\n')), t)
        n = uit.sub(lambda m: '<!-- artikel:%s -->\n%s<!-- /artikel:%s -->' % (m.group(1), m.group(2), m.group(1)) if m.group(1) in klaar else m.group(0), n)
        if n != t:
            open(pad, 'w', encoding='utf-8').write(n)


def main():
    nu = vandaag()
    alle = lees_artikelen()
    gepubliceerd = sorted([a for a in alle if date.fromisoformat(a['datum']) <= nu], key=lambda a: a['datum'], reverse=True)
    for a in alle:
        if a not in gepubliceerd:  # gepland: (nog) nergens tonen
            shutil.rmtree(os.path.join(ROOT, 'blog', a['slug']), ignore_errors=True)
    for a in gepubliceerd:
        maak_artikel(a, gepubliceerd)
    schakel_paginablokken(gepubliceerd)
    beschrijving = maak_overzicht(gepubliceerd)
    maak_feed(gepubliceerd, beschrijving)
    laatste = max([a['bijgewerkt'] for a in gepubliceerd] or [nu.isoformat()])
    vervang_blok('sitemap.xml', '\n'.join(
        ['  <url><loc>%s/blog/</loc><lastmod>%s</lastmod></url>' % (SITE, laatste)] +
        ['  <url><loc>%s</loc><lastmod>%s</lastmod></url>' % (a['url'], a['bijgewerkt']) for a in gepubliceerd]) + '\n  ',
        '<!-- blog: begin (tools/blog.py) -->', '<!-- blog: eind -->')
    vervang_blok('llms.txt', '\n'.join(
        ['- [%s](%s): %s' % (a['titel'], a['url'], a['kort']) for a in gepubliceerd] +
        ['- [Alle artikelen](%s/blog/)' % SITE]) + '\n',
        '<!-- blog: begin (tools/blog.py) -->', '<!-- blog: eind -->')
    gepland = [a for a in alle if a not in gepubliceerd]
    print('Gepubliceerd: %s' % ', '.join(a['slug'] for a in gepubliceerd))
    print('Gepland: %s' % (', '.join('%s (%s)' % (a['slug'], a['datum']) for a in gepland) or 'geen'))


if __name__ == '__main__':
    main()
