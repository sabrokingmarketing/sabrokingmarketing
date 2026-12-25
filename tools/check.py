"""Safety and SEO checks. Fails if a change breaks a link, a page title, the structured data or the security rules. Run: python3 tools/check.py"""
import re,os,json,sys,html
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PUB=ROOT+'/public'; SITE='https://sabrokingmarketing.co.za'; bad=[]
cfg=json.load(open(ROOT+'/vercel.json')); H={h['key']:h['value'] for h in cfg['headers'][0]['headers']}
csp=H['Content-Security-Policy']
for need in ("default-src 'none'","script-src 'self'","style-src 'self'","frame-ancestors 'none'","base-uri 'none'","object-src 'none'"):
    if need not in csp: bad.append('security policy lost: '+need)
if 'unsafe' in csp or '*' in csp: bad.append('security policy has an unsafe exception')
for k in ('Strict-Transport-Security','X-Content-Type-Options','X-Frame-Options','Referrer-Policy','Permissions-Policy'):
    if k not in H: bad.append('missing header '+k)
class P(HTMLParser):
    def __init__(s): super().__init__(); s.h1=0; s.links=[]; s.ids=[]; s.meta={}; s.ld=[]; s.t=''; s.cur=''; s.can=None
    def handle_starttag(s,t,a):
        d=dict(a); s.cur=t
        if t=='h1': s.h1+=1
        if d.get('id'): s.ids.append(d['id'])
        if t=='meta': s.meta[d.get('name') or d.get('property')]=d.get('content')
        if t=='link' and d.get('rel')=='canonical': s.can=d['href']
        for k in ('href','src','poster'):
            if d.get(k): s.links.append(d[k])
        if d.get('srcset'): s.links+=[x.strip().split(' ')[0] for x in d['srcset'].split(',')]
        if 'style' in d or any(k.startswith('on') for k in d): bad.append(f'{s.f}: inline style or script on <{t}>')
        if t=='script':
            if d.get('type')=='application/ld+json': s.cur='ld'
            elif not d.get('src','').startswith('/'): bad.append(f'{s.f}: script not from this site')
        if t=='img' and 'alt' not in d: bad.append(f'{s.f}: image without alt {d.get("src")}')
        if t=='a' and d.get('target')=='_blank' and 'noopener' not in d.get('rel',''): bad.append(f'{s.f}: unsafe new-tab link {d["href"]}')
    def handle_data(s,x):
        if s.cur=='title': s.t+=x
        if s.cur=='ld': s.ld.append(x)
    def handle_endtag(s,t): s.cur=''
pages={}
for r,_,fs in os.walk(PUB):
    for f in fs:
        if f.endswith('.html'):
            p=P(); p.f=os.path.relpath(r+'/'+f,PUB); p.feed(open(r+'/'+f).read()); pages['/' if p.f=='index.html' else '/'+p.f[:-5]]=p
seen={}
for u,p in pages.items():
    if p.h1!=1: bad.append(f'{u}: {p.h1} main headings')
    dup={i for i in p.ids if p.ids.count(i)>1}
    if dup: bad.append(f'{u}: repeated ids {dup}')
    if u=='/404': continue
    d=p.meta.get('description') or ''
    if not 25<=len(p.t)<=70: bad.append(f'{u}: title is {len(p.t)} letters')
    if not 70<=len(d)<=165: bad.append(f'{u}: description is {len(d)} letters')
    for x in (p.t,d):
        if x in seen: bad.append(f'{u}: same title or description as {seen[x]}')
        seen[x]=u
    if p.can!=SITE+u: bad.append(f'{u}: wrong canonical {p.can}')
    for x in p.ld:
        g=json.loads(x)['@graph']; ids={y.get('@id') for y in g}
        for m in re.findall(r'\{"@id":"([^"]+)"\}',x):
            if m not in ids: bad.append(f'{u}: structured data points to missing {m}')
    if not p.ld: bad.append(u+': no structured data')
    if not os.path.isfile(PUB+(p.meta.get('og:image') or '').replace(SITE,'')): bad.append(u+': sharing image missing')
for u,p in pages.items():
    for l in p.links:
        l=html.unescape(l)
        if re.match(r'(mailto:|tel:|https://)',l): continue
        if l.startswith('http:'): bad.append(f'{u}: insecure link {l}'); continue
        a,_,h=l.partition('#'); a=a.split('?')[0]; tgt=a or u
        if tgt in pages:
            if h and h not in pages[tgt].ids and h not in ('launch','business','premium','starter','growth','scale','posting','system','drone'): bad.append(f'{u}: broken jump link {l}')
        elif not os.path.isfile(PUB+tgt): bad.append(f'{u}: broken link {l}')
sm=set(re.findall(r'<url><loc>([^<]+)',open(PUB+'/sitemap.xml').read())); want={SITE+u for u in pages if u!='/404'}
if sm!=want: bad.append(f'sitemap does not match pages: {sm^want}')
for r in cfg['redirects']:
    d=r['destination']
    if d.startswith('/') and d not in pages: bad.append('redirect to missing page '+d)
for r,_,fs in os.walk(ROOT):
    if '.git' in r.split(os.sep): continue
    for f in fs:
        if re.search(r'(^\.env|\.pem$|\.key$|\.psd$)',f): bad.append('private file in repo: '+f)
        if f!='check.py' and f.endswith(('.py','.js','.json','.md','.html','.yml')) and re.search(r'(sk_live|ghp_[A-Za-z0-9]{20}|AKIA[A-Z0-9]{16}|re_[A-Za-z0-9]{20})',open(os.path.join(r,f),errors='ignore').read()): bad.append('possible secret in '+f)
print(f'{len(pages)} pages checked'); print('\n'.join('FAIL '+b for b in bad) or 'All checks passed'); sys.exit(bool(bad))
