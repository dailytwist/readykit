"""Builds the home page in every language (/es/, /fr/ ...) from index.html and i18n.txt,
and keeps hreflang links, the language menu and the sitemap in step. Safe to run again."""
import re,json,html
from pathlib import Path
H=Path(__file__).parent;R=H.parent;U='https://readykitshop.com';e=html.escape
L={};cur=None
for l in (H/'i18n.txt').read_text().splitlines():
    if l.startswith('@'):c,n=l[1:].split('|');cur=L[c]=dict(name=n)
    elif l:k,v=l.split('=',1);cur[k]=v
home=(R/'index.html').read_text()
ORDER=['hoppy','moto-blaze-flip','petal','courier','honey','night','prism','moto-blaze-3d','who','cozy','tower','odd','scorpion']
G=json.loads((H/'games.json').read_text())
alt=f'<link rel="alternate" hreflang="en" href="{U}/">'+''.join(f'<link rel="alternate" hreflang="{"zh-Hans" if c=="zh" else c}" href="{U}/{c}/">' for c in L)+f'<link rel="alternate" hreflang="x-default" href="{U}/">'
GLOBE='<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3.5 6 3.5 9s-.5 6-3.5 9c-3-3-3.5-6-3.5-9S9 6 12 3z"/></svg>'
def menu(cur):
    a=''.join(f'<a href="/{"" if c=="en" else c+"/"}" lang="{c}" hreflang="{c}"{" aria-current=true" if c==cur else ""}>{n}</a>' for c,n in [('en','English')]+[(c,x['name']) for c,x in L.items()])
    return f'<!--lang--><details class="lang"><summary aria-label="Language">{GLOBE}<span>{cur.upper()}</span></summary><div>{a}</div></details><!--/lang-->'
def setmenu(s,c):
    s=re.sub(r'<!--lang-->.*?<!--/lang-->','',s,flags=re.S)
    return s.replace('<button class="menu-btn"',menu(c)+'<button class="menu-btn"',1)
for p in R.glob('*.html'):
    s=p.read_text()
    if '<header class="top">' in s:
        s2=setmenu(s,re.search(r'<html lang="(\w+)',s).group(1))
        if p.name=='index.html':
            s2=re.sub(r'<!--alt-->.*?<!--/alt-->','',s2,flags=re.S).replace('<meta property="og:title"',f'<!--alt-->{alt}<!--/alt--><meta property="og:title"',1)
            sug=json.dumps({c:x['v'] for c,x in L.items()},ensure_ascii=False)
            s2=re.sub(r'<script id="suggest".*?</script>','',s2,flags=re.S).replace('</body>',f'<script id="suggest" type="application/json">{sug}</script></body>')
            home=s2
        if s2!=s:p.write_text(s2)
LOCAL={'fr':'/agenda-2027-francais.html','es':'/agenda-2027-espanol.html','de':'/planer-2027-deutsch.html'}
chipk=['all','racing','tycoon','puzzle','scary','cozy','arcade']
for c,x in L.items():
    s=home;o='zh-Hans' if c=='zh' else c
    s=re.sub(r'<html lang="en"[^>]*>',f'<html lang="{o}"'+(' dir="rtl"' if c=='ar' else '')+'>',s)
    s=re.sub(r'<script>if\(/\^#.*?</script>\n?','',s)
    s=re.sub(r'<script id="suggest".*?</script>','',s,flags=re.S)
    s=re.sub(r'<div class="promo" id="promo">.*?</div></div>','',s,flags=re.S)
    s=re.sub(r'<meta name="p:domain_verify"[^>]*>','',s).replace('<meta name="google" content="notranslate">','')
    s=re.sub(r'<title>.*?</title>',f'<title>{e(x["t"])}</title>',s)
    s=re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*',lambda m:m[1]+e(x['d']),s)
    s=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda m:m[1]+e(x['t']),s)
    s=s.replace(f'<link rel="canonical" href="{U}/">',f'<link rel="canonical" href="{U}/{c}/">').replace(f'property="og:url" content="{U}/"',f'property="og:url" content="{U}/{c}/"')
    # structured data in this language
    gs=[next(g for g in G if g['url'].startswith(k)) for k in ORDER]
    ld=[{"@context":"https://schema.org","@type":"ItemList","name":x['a'],"inLanguage":o,"itemListElement":[{"@type":"ListItem","position":i+1,"item":{"@type":"VideoGame","name":g['name'],"description":x[str(i+1)],"image":f"{U}/{g['img']}","url":f"{U}/{c}/#g{i+1}","gamePlatform":"Web browser","applicationCategory":"Game","operatingSystem":"Any","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}} for i,g in enumerate(gs)]},
        {"@context":"https://schema.org","@type":"FAQPage","inLanguage":o,"mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in (x[k].split('|') for k in('q1','q2','q3'))]}]
    s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S).replace('</head>',''.join(f'<script type="application/ld+json">{json.dumps(j,ensure_ascii=False)}</script>' for j in ld)+'</head>',1)
    n=x['n'].split('|')
    s=re.sub(r'<nav id="mainnav".*?</nav>',f'<nav id="mainnav" aria-label="Main"><a href="/{c}/" aria-current="page">{n[0]}</a><a href="/shop.html" hreflang="en">{n[1]}</a><a href="/guides.html" hreflang="en">{n[2]}</a></nav>',s,flags=re.S)
    s=setmenu(s,c)
    s=re.sub(r'placeholder="[^"]*" aria-label="[^"]*"',f'placeholder="{e(x["s"])}" aria-label="{e(x["s"])}"',s,count=1)
    s=re.sub(r'<h1>.*?</h1>',f'<h1>{x["h"]}</h1>',s,count=1)
    for k,v in zip(chipk,x['c'].split('|')):s=re.sub(rf'(data-f="{k}" aria-pressed="\w+">)[^<]*',lambda m:m[1]+v,s)
    a,b=x['r'].split('|');s=re.sub(r'<b>Surprise me</b><span>[^<]*',f'<b>{a}</b><span>{b}',s)
    a,b=x['p'].split('|');s=re.sub(r'<a href="shop.html">(<svg.*?</svg>)<b>Print and play</b><span>[^<]*',lambda m:f'<a href="{LOCAL.get(c,"/shop.html")}">{m[1]}<b>{a}</b><span>{b}',s,flags=re.S)
    for i,g in enumerate(gs):
        s=re.sub(rf'data-name="[^"]*"><a href="{re.escape(g["url"])}">',lambda m:f'data-name="{e((g["name"]+" "+x[str(i+1)]).lower())}"><a href="{g["play"]}" target="_blank" rel="noopener">',s,count=1)
    a,b=x['x'].split('|');s=re.sub(r'(id="none" hidden>).*?</p>',lambda m:f'{m[1]}{a} <button type="button" id="reset">{b}</button></p>',s)
    cards=''.join(f'<article id="g{i+1}"><img src="{g["img"]}" alt="" loading="lazy" width="800" height="450"><div><h3>{e(g["name"])}</h3><p>{x[str(i+1)]}</p><a class="btn" href="{g["play"]}" target="_blank" rel="noopener" aria-label="{e(x["g"]+": "+g["name"])}">{x["g"]}</a></div></article>' for i,g in enumerate(gs))
    faq=''.join(f'<details{" open" if k=="q1" else ""}><summary>{q}</summary><p>{a}</p></details>' for k in('q1','q2','q3') for q,a in [x[k].split('|')])
    s=re.sub(r'<section class="also">.*?</main>',lambda m:f'<section class="gl"><div class="wrap"><h2>{x["a"]}</h2><p class="sub">{x["b"]}</p><div class="glrow">{cards}</div></div></section><section class="about"><div class="wrap prose"><h2>{x["f"]}</h2>{faq}</div></section></main>',s,flags=re.S)
    links=''.join(f'<a href="/{"" if q=="en" else q+"/"}" lang="{q}" hreflang="{q}">{w}</a>' for q,w in [('en','English')]+[(q,w['name']) for q,w in L.items() if q!=c])
    s=re.sub(r'<footer class="site">.*?</footer>',f'<footer class="site mini"><div class="wrap"><nav class="langs" aria-label="Languages">{links}</nav></div><div class="wrap fbase"><span>© 2026 ReadyKit</span><span dir="ltr"><a href="/about.html">About</a> <a href="/shop.html#contact">Contact</a> <a href="/privacy.html">Privacy</a> <a href="/terms.html">Terms</a></span></div></footer>',s,flags=re.S)
    s=re.sub(r'((?:href|src)=")(?!https?:|/|#|data:|mailto:)',r'\1/',s).replace('href="/index.html"',f'href="/{c}/"').replace('action="index.html"',f'action="/{c}/"')
    s=re.sub(r'(srcset=")([^"]*)',lambda m:m[1]+re.sub(r'(^|, )(?=img/)',r'\1/',m[2]),s)
    (R/c).mkdir(exist_ok=True);(R/c/'index.html').write_text(s)
sm=(R/'sitemap.xml').read_text();today=__import__('datetime').date.today().isoformat()
add=''.join(f'<url><loc>{U}/{c}/</loc><lastmod>{today}</lastmod></url>' for c in L if f'<loc>{U}/{c}/</loc>' not in sm)
if add:(R/'sitemap.xml').write_text(sm.replace('</urlset>',add+'</urlset>'))
print(len(L)+1,'languages')
