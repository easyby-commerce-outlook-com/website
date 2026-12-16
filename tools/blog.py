#!/usr/bin/env python3
"""Maakt de blog: blog/index.html, een pagina per artikel en blog/feed.xml.

Nieuw artikel: zet de tekst (alleen de HTML van het artikel zelf) in
tools/blog-artikelen/<slug>.html, voeg een blok toe aan ARTIKELEN hieronder en draai
    python3 tools/blog.py
Voeg het adres daarna toe aan sitemap.xml en llms.txt."""
import re,os,json,html
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'blog-artikelen')+'/'
t=open('over-ons.html').read()
head_end=t.index('</head>'); body_start=t.index('<main>')
main_end=t.index('</main>')+len('</main>'); footer_start=t.index('  <footer')
def prefix(s,p):
    return re.sub(r'((?:href|src)=")(?!https?:|/|mailto:|tel:|#)([^"]+)"', lambda m: m.group(1)+p+m.group(2)+'"', s) \
           .replace('srcset="', 'srcset="')  # geen srcset in hergebruikte delen
def pagina(p, titel, ogtitel, desc, url, ogtype, ld, main, current_blog=True):
    head=t[:head_end]
    head=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%html.escape(titel,quote=False),head)
    head=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+html.escape(desc),head)
    head=re.sub(r'(og:description" content=")[^"]*',lambda m:m.group(1)+html.escape(desc),head)
    head=re.sub(r'(og:title" content=")[^"]*',lambda m:m.group(1)+html.escape(ogtitel),head)
    head=head.replace('https://easy-by.nl/over-ons.html',url)
    head=head.replace('content="website"','content="%s"'%ogtype)
    head=prefix(head,p)
    head+='  <link rel="alternate" type="application/rss+xml" title="Blog van EasyBY" href="https://easy-by.nl/blog/feed.xml">\n'
    head+='  <script type="application/ld+json">\n'+json.dumps(ld,ensure_ascii=False,indent=2)+'\n  </script>\n'
    nav=t[head_end:body_start].replace(' aria-current="page"','')
    nav=prefix(nav,p)
    if current_blog: nav=nav.replace('<a href="%sblog/index.html">'%p,'<a href="%sblog/index.html" aria-current="page">'%p)
    rest=prefix(t[main_end:],p)
    return head+nav+main+rest

ORG={"@id":"https://easy-by.nl/#organisatie"}
bc=lambda items:{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(items)]}

ARTIKELEN=[dict(
  slug='ai-vindbaarheid', titel='AI-vindbaarheid: zo vinden klanten je winkel via ChatGPT, Gemini en Google',
  kort='Wat AI-vindbaarheid is, hoe AI kiest welke bedrijven het noemt, en zeven dingen die je vandaag kunt doen.',
  desc='Wat is AI-vindbaarheid? Uitleg voor ondernemers: hoe ChatGPT, Gemini en het AI-overzicht in Google bepalen welke winkels ze noemen, en wat je zelf kunt doen.',
  onderwerp='AI-vindbaarheid', datum='2026-12-16', datumtekst='16 december 2026', leestijd=None,
  bronnen=[('CBS (2026), AI in de samenleving: ervaringen en opinies','https://www.cbs.nl/nl-nl/longread/diversen/2026/ai-in-de-samenleving-ervaringen-en-opinies'),
           ('Google (2025), Googelen is nu nog eenvoudiger met AI-overzichten in het Nederlands','https://blog.google/intl/nl-nl/product/zoeken-kijken/googlen-is-nu-nog-eenvoudiger-met-ai-overzichten-in-het-nederlands/'),
           ('Google (oktober 2025), De AI-modus komt naar Google Zoeken in Nederland','https://blog.google/intl/nl-nl/product/zoeken-kijken/de-ai-modus-komt-naar-google-zoeken-in-nederland/'),
           ('Google Search Central (mei 2025), Top ways to ensure your content performs well in Google\'s AI experiences on Search','https://developers.google.com/search/blog/2025/05/succeeding-in-ai-search')],
  cta=('Benieuwd of AI jouw winkel noemt?','Met de gratis mini-scan zie je binnen 3 werkdagen of AI je noemt, en of klopt wat het vertelt.','Gratis mini-scan aanvragen','mini-scan.html'),
)]

for a in ARTIKELEN:
    body=open(S+a['slug']+'.html').read()
    woorden=len(re.sub(r'<[^>]+>',' ',body).split()); a['leestijd']=max(1,round(woorden/200))
    toc=re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>',body)
    p='../../'
    url='https://easy-by.nl/blog/%s/'%a['slug']
    body=prefix(body,'') # links in tekst al met ../../
    bronnen='\n'.join('            <li><a href="%s" rel="noopener">%s</a></li>'%(u,html.escape(n)) for n,u in a['bronnen'])
    ct=a['cta']
    main='''<main>
    <section class="intro">
      <div class="container">
        <nav class="kruimelpad" aria-label="Kruimelpad"><ol><li><a href="%(p)sindex.html">Home</a></li><li><a href="%(p)sblog/index.html">Blog</a></li><li aria-current="page">%(onderwerp)s</li></ol></nav>
        <span class="label label--green eyebrow">%(onderwerp)s</span>
        <h1>%(titel)s</h1>
        <p class="lead">%(kort)s</p>
        <p class="artikel__meta"><time datetime="%(datum)s">%(datumtekst)s</time> · %(leestijd)s min lezen · De vennoten van EasyBY</p>
      </div>
    </section>
    <!-- CONCEPT: nalezen voordat het live gaat. Zet bij publicatie de datum hierboven, in de gestructureerde gegevens, in blog/index.html, blog/feed.xml en sitemap.xml gelijk. -->
    <section class="section">
      <div class="container artikel">
        <article class="artikel__tekst">
%(body)s
          <aside class="artikel__cta">
            <h2>%(c0)s</h2>
            <p>%(c1)s</p>
            <a class="btn btn--light" href="%(p)s%(c3)s">%(c2)s</a>
          </aside>
          <div class="artikel__bronnen">
            <h2>Bronnen</h2>
            <ol>
%(bronnen)s
            </ol>
          </div>
        </article>
        <nav class="inhoud" aria-label="Inhoud van dit artikel">
          <span class="label">In dit artikel</span>
          <ol>
%(toc)s
          </ol>
        </nav>
      </div>
    </section>
  </main>''' % dict(a, p=p, body=body, bronnen=bronnen, c0=ct[0],c1=ct[1],c2=ct[2],c3=ct[3],
         toc='\n'.join('            <li><a href="#%s">%s</a></li>'%x for x in toc))
    ld={"@context":"https://schema.org","@graph":[
      {"@type":"BlogPosting","@id":url+"#artikel","headline":a['titel'],"description":a['desc'],"inLanguage":"nl-NL",
       "datePublished":a['datum'],"dateModified":a['datum'],"mainEntityOfPage":url,"url":url,
       "image":"https://easy-by.nl/og.png","author":ORG,"publisher":ORG,"about":a['onderwerp'],
       "isPartOf":{"@id":"https://easy-by.nl/blog/#blog"}},
      bc([("Home","https://easy-by.nl/"),("Blog","https://easy-by.nl/blog/"),(a['onderwerp'],url)])]}
    os.makedirs('blog/'+a['slug'],exist_ok=True)
    open('blog/%s/index.html'%a['slug'],'w').write(pagina(p,a['titel']+' · EasyBY',a['titel'],a['desc'],url,'article',ld,main))

# overzicht
p='../'
kaarten='\n'.join('''          <li class="tile blogkaart">
            <span class="label label--green">%(onderwerp)s</span>
            <h2><a href="%(slug)s/index.html">%(titel)s</a></h2>
            <p>%(kort)s</p>
            <p class="blogkaart__meta"><time datetime="%(datum)s">%(datumtekst)s</time> · %(leestijd)s min lezen</p>
          </li>'''%a for a in sorted(ARTIKELEN,key=lambda a:a['datum'],reverse=True))
main='''<main>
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
  </main>'''%(kaarten,p)
ld={"@context":"https://schema.org","@graph":[
  {"@type":"Blog","@id":"https://easy-by.nl/blog/#blog","name":"Blog van EasyBY","url":"https://easy-by.nl/blog/","inLanguage":"nl-NL","publisher":ORG,
   "blogPost":[{"@id":"https://easy-by.nl/blog/%s/#artikel"%a['slug']} for a in ARTIKELEN]},
  bc([("Home","https://easy-by.nl/"),("Blog","https://easy-by.nl/blog/")])]}
desc='Praktische uitleg voor ondernemers over AI-vindbaarheid (gevonden worden in ChatGPT, Gemini en Google) en over werk automatiseren.'
open('blog/index.html','w').write(pagina(p,'Blog over AI-vindbaarheid en automatisering · EasyBY','Blog over AI-vindbaarheid en automatisering',desc,'https://easy-by.nl/blog/','website',ld,main))

# RSS
from email.utils import format_datetime
from datetime import datetime,timezone
items='\n'.join('''    <item>
      <title>%s</title>
      <link>https://easy-by.nl/blog/%s/</link>
      <guid>https://easy-by.nl/blog/%s/</guid>
      <pubDate>%s</pubDate>
      <description>%s</description>
    </item>'''%(html.escape(a['titel']),a['slug'],a['slug'],format_datetime(datetime.fromisoformat(a['datum']+'T09:00:00+01:00')),html.escape(a['kort'])) for a in ARTIKELEN)
open('blog/feed.xml','w').write('''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Blog van EasyBY</title>
    <link>https://easy-by.nl/blog/</link>
    <atom:link href="https://easy-by.nl/blog/feed.xml" rel="self" type="application/rss+xml"/>
    <description>%s</description>
    <language>nl-nl</language>
%s
  </channel>
</rss>
'''%(html.escape(desc),items))
print('klaar')
