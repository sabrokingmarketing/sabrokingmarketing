"""Builds the whole website into public/. Run: python3 src/build.py"""
import re,os,sys,shutil,json,hashlib,html
SRC=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(SRC); sys.path.insert(0,SRC)
from content import *
import seo
OUT=ROOT+'/public'; ART=os.environ.get('ART')   # ART is only used for the single-file preview
I=dict(
arrow='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
check='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
ig='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.4" cy="6.6" r=".7" fill="currentColor"/></svg>',
li='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4 9h3.6v11H4zM5.8 3.6a2.1 2.1 0 110 4.2 2.1 2.1 0 010-4.2zM10 9h3.4v1.5c.6-1 1.8-1.8 3.5-1.8 3.4 0 4.1 2.2 4.1 5.2V20h-3.6v-5.4c0-1.400-.1-2.900-1.800-2.900-1.900 0-2.100 1.400-2.100 2.800V20H10z"/></svg>',
mail='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.500"/><path d="M4 7l8 6 8-6"/></svg>',
tel='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linejoin="round" aria-hidden="true"><path d="M6.500 3.500h3l1.600 4.300-2 1.700a12 12 0 005.400 5.400l1.700-2 4.300 1.600v3a2 2 0 01-2.200 2A17 17 0 014.500 5.700a2 2 0 012-2.200z"/></svg>',
play='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.500v15l13-7.500z"/></svg>')
IG='https://www.instagram.com/sa_broking_marketing/'; LI='https://www.linkedin.com/in/kelvin-van-wyk-1b53132ab'
pages=[('home','Home'),('work','Work'),('services','Services'),('packages','Packages'),('about','About'),('contact','Contact')]
PATH={'home':'/','work':'/work','services':'/services','packages':'/packages','about':'/about','contact':'/contact','privacy':'/privacy','terms':'/terms-and-conditions',**{k:v['url'] for k,v in SERVICES.items()}}
BYOLD={v['old']:k for k,v in SERVICES.items()}   # old service id -> its own page
def btn(t,href,cls=''): return f'<a class="btn {cls}" href="{href}">{t}<i>{I["arrow"]}</i></a>'
def pill(t,href=None,cls='',attrs=''):
    x=f'{t}<i>{I["arrow"]}</i>'
    return f'<a class="pill {cls}" href="{href}" {attrs}>{x}</a>' if href else f'<span class="pill {cls}">{x}</span>'
W=[('sabroking','SA Broking Services','sabroking.co.za','Web + App','Insurance, medical aid and wealth brokerage'),
('firematic','Firematic Africa','firematicafrica.co.za','Website','Fire detection and suppression for industry'),
('hino','The HiNoterBook','thehinoterbook.com','Website','Leather folio with an AI note taker inside'),
('one','ONE Property Holdings','oneholdings.co.za','Website','Retail centres and mixed-use property'),
('pocketca','The Pocket CA','thepocketca.com','Website','Accounting, audit and tax platform'),
('fwpb','Fairland Walk Sports Hub','fwpb.co.za','Website','Indoor pickleball, multiball and skyball'),
('vandlovu','Vandlovu Group','vandlovu.co.za','Website','PPE, workwear and safety supply'),
('proplan','Pro-Plan Consulting Engineers','proplansa.co.za','Website','Multi-disciplinary engineering')]
URL={'sabroking':'https://sabroking.co.za','firematic':'https://firematicafrica.co.za','hino':'https://www.thehinoterbook.com','one':'https://oneholdings.co.za','pocketca':'https://thepocketca.com','fwpb':'https://fwpb.co.za','vandlovu':'https://www.vandlovu.co.za','proplan':'https://proplansa.co.za'}
def pic(k,n,sizes,eager=False):
    return f'<img src="img/work-{k}.webp" srcset="img/work-{k}-900.webp 1000w, img/work-{k}.webp 2000w" sizes="{sizes}" width="2000" height="1333" alt="{n} website on a laptop" {"" if eager else "loading=lazy"} decoding="async">'
def case(w,desc=False):
    k,n,u,t,d=w
    return f'''<article class="case"><a class="live" href="{URL[k]}" target="_blank" rel="noopener"><div><small>Type</small><b>{t}</b></div><div><small>Live site</small><b>{u}</b></div></a>
<figure><a href="{URL[k]}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{pic(k,n,"(min-width:1000px) 680px, 92vw")}</a></figure>
<div class="r">{pill("View",URL[k],"",f'target="_blank" rel="noopener" aria-label="View the {n} website"')}<div><p>{d if desc else "Project"}</p><h3 class="h3">{n}</h3></div></div></article>'''
def mini(w):
    k,n,u,t,d=w
    return f'<a class="mini" href="{URL[k]}" target="_blank" rel="noopener"><figure>{pic(k,n,"(min-width:760px) 600px, 92vw")}</figure><div><span><small>{u}</small><b class="h4">{n}</b></span><span class="pill" aria-hidden="true" style="padding:9px"><i>{I["arrow"]}</i></span></div></a>'
S=[('websites','Websites & Stores','work-firematic','Designed from scratch around your brand, fast on every phone, and built to turn visitors into enquiries.',['Business websites and landing pages','Online stores','Booking and quote systems','Sales funnels','Google-ready setup']),
('branding','Branding','brand','A look people recognise before they read your name. Logo, colours, type and everything your team needs to stay consistent.',['Logo design','Colour and type system','Business cards and stationery','Company profiles and presentations','Printing, handled in-house']),
('social','Social Media','phone','Posts planned, designed, written and scheduled for you every month, so your business keeps showing up while you work.',['Monthly content calendar','Poster and carousel design','Captions and hashtags','Scheduling and posting','Ad campaigns']),
('motion','Motion Videos','camera','Launch films, reels, logo animations and brand videos that make people stop scrolling.',['Motion design films','Reels and shorts','Logo animation','Voice and sound','AI brand ambassadors']),
('drone','Drone Shoots','drone','Aerial photos and cinematic 4K video for property, events and brands, edited and ready to publish.',['High-resolution aerial photos','4K cinematic video','Colour grading','Editing and delivery']),
('ai','AI & Systems','ai','Chat assistants that answer your customers, and one system that runs your posts, leads, follow-ups and invoices.',['AI chat assistants','Marketing automation','Lead capture and follow-up','Custom apps and dashboards'])]
WEB=[('launch','Launch','A sharp website of 1 to 5 pages that gets your business online properly.','R3,000','once-off',['1 to 5 custom designed pages','Built for mobile, tablet and desktop','Contact form and click-to-call','Basic Google search setup','Domain and hosting connected','Help and support at launch']),
('business','Business','For companies that need more pages, more trust and more enquiries.','R7,500','once-off',['Everything in Launch','6 to 10 designed pages','Premium stock photography','Website copy written with you','Search setup on every page','Analytics so you see your visitors']),
('premium','Premium','For brands that want a store, a system or something nobody else has.','R20,000','once-off',['Everything in Business','Online store or booking system','Custom animation and motion','Lead funnel and follow-ups','Connected to your business tools','Training for you and your team'])]
MKT=[('starter','Starter','Show up every single day without lifting a finger.','R3,500','per month',['<b>Website included</b>','2 designed posts a day','Captions and hashtags written','2 social platforms','Monthly content calendar','Scheduling and posting','Monthly results report']),
('growth','Growth','More posts every day, plus videos that make people stop.','R5,500','per month',['<b>Website included</b>','Everything in Starter','2 to 3 designed posts a day','Videos and reels every month','3 social platforms','Stories every week','Monthly strategy call']),
('scale','Scale','The full package: brochures, videos, posters and more.','R8,500','per month',['<b>Website included</b>','Everything in Growth','Brochures and company profiles','Posters and flyers','More videos and reels','All your social platforms','Ad campaigns and landing page'])]
def ticks(l): return '<ul class="ticks">'+''.join(f'<li>{I["check"]}{x}</li>' for x in l)+'</ul>'
def plans(P):
    o=''
    for (s,n,d,p,per,f),c in zip(P,['','k','u']):
        o+=f'<article class="plan {c}"><div><h3 class="h3">{n}</h3><p class="d">{d}</p></div><p class="price">{"" if s=="launch" else "From "}<b>{p}</b> {per}</p>{btn("Get started","{{contact:"+s+"}}","full")}<div><p class="mono">What’s included</p>{ticks(f)}</div></article>'
    return f'<div class="plans">{o}</div>'
def seg(a,b,label): return f'<div class="seg" role="tablist" aria-label="{label}"><button role="tab" aria-selected="true" aria-controls="{a}" id="t-{a}">Websites</button><button role="tab" aria-selected="false" tabindex="-1" aria-controls="{b}" id="t-{b}">Marketing</button></div>'
AD='Ad spend is paid directly to Google or Meta and is not part of the package price.'
FAQ=[('What services do you offer?','Web design, UI/UX, branding, social media, motion videos, drone shoots, apps, funnels and business systems. Everything you need to build, launch and grow your brand under one roof.'),
('How much does a website cost?','Our Launch website is R3,000 once-off for 1 to 5 pages. Bigger sites, stores and custom systems are quoted after a quick call, so you know the full price before we start.'),
('How much does marketing cost?','Monthly marketing starts from R3,500 and covers planning, design, captions and posting. Every marketing package includes a website. You can move up or down a package as your business changes.'),
('How long does a project take?','Most websites and brand projects are ready within 2 to 6 weeks, depending on size. You will always know exactly where your project stands.'),
('Do you work with clients outside South Africa?','Yes. We are based in Krugersdorp and work with clients across South Africa and internationally.'),
('Who will I be working with?','Directly with Kelvin and the team. No layers and no middlemen, from the first call to the day you launch.')]
def faqs(L): return '<div class="qa">'+''.join(f'<details><summary>{q}<i aria-hidden="true"></i></summary><p>{a}</p></details>' for q,a in L)+'</div>'
CUT=''
STATS=[('120+','Projects completed in 2026'),('40+','Websites managed and hosted'),('7+','Brands we do marketing for'),('5+','Years in marketing')]
stats='<ul class="stats">'+''.join(f'<li><b data-to="{a[:-1]}">{a}</b><span>{b}</span></li>' for a,b in STATS)+'</ul>'
def film(src,poster,label): return f'<div class="film"><video src="video/{src}.mp4" poster="img/{poster}.webp" preload="none" playsinline></video><button class="play" aria-label="Play: {label}"><span>{I["play"]}</span><em>{label}</em></button></div>'
LOGOS=[('firematic','Firematic Africa'),('proplan','Pro-Plan Consulting Engineers'),('njm','NJ Middleton Attorneys'),('1eighty','1Eighty'),('ibuntu','ibuntu'),('milubaby','Milu Baby')]

SBL='role="img" aria-label="SA Broking Services"'
def logo_set(copy=False,z=.78,flip=False):
    L=[('one','ONE Property Holdings',44),('pocketca','The Pocket CA',38),('enyuka','Enyuka Property Holdings',58),('vandlovu','Vandlovu Group',56),('firematic','Firematic Africa',56),('proplan','Pro-Plan Consulting Engineers',58),('njm','NJ Middleton Attorneys',58),('1eighty','1Eighty',34),('ibuntu','ibuntu',46),('milubaby','Milu Baby',58)]
    if flip: L=L[::-1]
    alt=lambda n:'' if copy else n
    return f'<ul{" aria-hidden=true" if copy else ""}><li><span class="mk" {"" if copy else SBL}></span></li>'+''.join(f'<li><img src="img/logo-{k}.webp" alt="{alt(n)}" style="height:{round(h*z)}px"></li>' for k,n,h in L)+'</ul>'
TILES='<div class="loop tiles"><div>'+logo_set(False,.92,True)+logo_set(True,.92,True)+'</div></div>'
LOOP='<div class="loop"><div>'+logo_set()+logo_set(True)+'</div></div>'

RV=[('calvin','The Pocket CA','logo-pocketca','SA Broking Marketing has played an integral role in helping us start, shape, and scale our business.','Calvin De Bruin','Founder/Co-Founder'),
('selwyn','ONE Property Holdings','logo-one','The service was professional, effective, and reliable from start to finish, with innovative thinking that truly added value throughout the process.','Selwyn Smith','Group Chairman'),
('NM','NJ Middleton Attorneys','logo-njm','SA Broking Marketing assisted us at NJ Middleton Attorneys with our website, and the experience was excellent from start to finish.','Nicole Middleton','CEO'),
('GW','','','The presentation was well prepared, professional, and included all the necessary information for us to make an informed decision.','Gert van Wyk','CEO')]
QM='<svg class="qm" viewBox="0 0 34 28" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M4 1.500h7a3 3 0 013 3V17c0 5-3 8.500-8.500 9.500V21C8 20.300 9 18.800 9 16H4a3 3 0 01-3-3V4.500a3 3 0 013-3zM23 1.500h7a3 3 0 013 3V17c0 5-3 8.500-8.500 9.500V21c2.500-.7 3.500-2.200 3.500-5h-5a3 3 0 01-3-3V4.500a3 3 0 013-3z"/></svg>'
BURST='<svg viewBox="0 0 100 100" aria-hidden="true">'+''.join(f'<rect x="46" y="2" width="8" height="36" rx="1.500" transform="rotate({r} 50 50)"/>' for r in range(0,360,30))+'</svg>'
def review(r):
    p,co,lg,q,n,ro=r
    face=f'<img src="img/{p}.webp" alt="">' if p.islower() else f'<i aria-hidden="true">{p}</i>'
    brand=f'<img class="lg2" src="img/{lg}.webp" alt="{co}">' if lg else '<b>Client review</b>'
    return f'<li class="rcard"><span class="who">{face}{brand}</span><blockquote>{QM}<p>{q}</p></blockquote><p class="by"><b class="mono">{n}</b><span>{ro}</span></p></li>'
WORD=f'<span>Client Reviews{BURST}</span>'
REVIEWS=f'''<section class="reviews" aria-label="Client reviews"><h2 class="shout" aria-label="Client reviews"><span class="run" aria-hidden="true">{WORD*4}</span></h2>
<div class="wrap rhead"><div><p>Real words from the businesses we have built websites, brands and marketing for.</p><div class="rnav"><button type="button" data-go="-1" aria-label="Previous review"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.500 6l-6 6 6 6"/></svg></button><button type="button" data-go="1" aria-label="Next review"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.500 6l6 6-6 6"/></svg></button></div></div></div>
<ul class="rail" tabindex="0" aria-label="Reviews, scroll sideways">{"".join(review(r) for r in RV)}</ul></section>'''

STEPS=[('discover','Discover','We meet, get to know your business and find out what the work needs to do for you.'),('plan','Plan','You get a clear plan, an honest timeline and an upfront price before anything starts.'),('create','Create','We design and build it, show you as we go and refine it until it looks right.'),('grow','Grow','We launch, stay on for support and keep improving what brings you customers.')]
PROCESS='<section class="proc dark" aria-label="Our process"><div class="wrap"><div class="ph"><h2 class="lg">Our<br>process</h2><p>Four clear steps from first call to launch day, and we stay on after that.</p></div><ol>'+''.join(f'<li class="st s{i}"><img src="img/step-{k}.webp" width="1000" height="1000" alt="" loading="lazy" decoding="async"><b aria-hidden="true">{i:02d}</b><h3>{t}</h3><p>{d}</p></li>' for i,(k,t,d) in enumerate(STEPS,1))+'</ol></div></section>'
home=f'''<section class="hero"><picture><source srcset="img/hero-m.webp" media="(max-width:700px)"><img src="img/hero.webp" alt="" width="1920" height="1080" fetchpriority="high"></picture><video autoplay muted loop playsinline aria-hidden="true"><source src="video/hero-m.mp4" type="video/mp4" media="(max-width:700px)"><source src="video/hero.mp4" type="video/mp4"></video>
<div class="wrap"><h1 class="xl">Built to<br>grow loud</h1>
<div class="hcard"><p><b>SA Broking Marketing</b> is building the <b>next big company</b></p>{btn("Let’s Work","{{contact}}")}</div>
<p class="stmt">Websites, branding, social media and video for businesses that want to be seen.</p>
<nav class="chips" aria-label="Get in touch"><a href="{IG}" target="_blank" rel="noopener">{I["ig"]}Instagram</a><a href="{LI}" target="_blank" rel="noopener">{I["li"]}LinkedIn</a><a href="mailto:kelvin@sabroking.co.za">{I["mail"]}Email</a><a href="tel:+27662202498">{I["tel"]}Call</a></nav></div></section>
<section class="blk"><div class="wrap"><div class="panel"><div class="intro"><p class="tag">About us</p><h2 class="lead">We turn ambitious ideas into work people remember, <span>in South Africa and beyond.</span></h2></div>{LOOP}</div></div></section>
<section class="sec"><div class="wrap"><div class="deck"><div class="head c"><p class="tag">Portfolio</p><h2 class="xl">Our<br>work</h2></div>
{''.join(case(w) for w in W[:5])}</div><p class="c more">{btn("View more","{{work}}")}</p></div></section>
<section class="svc dark"><div class="wrap"><h2 class="tag c" style="font-weight:500;margin-bottom:44px">What we do</h2><ul>{''.join(f'<li><a href="{{{{{BYOLD[s[0]]}}}}}"><span class="mono">{i:02d}</span><span class="md">{s[1]}</span><img src="img/{s[2]}{"-900" if s[2].startswith("work") else ""}.webp" alt="" loading="lazy"></a></li>' for i,s in enumerate(S,1))}</ul></div></section>
<section class="blk2 dark"><div class="wrap"><p class="tag">Why us</p><p class="lead">We put strategy, design, marketing and tech under one roof, then partner closely with businesses that are ready to grow. No layers and no middlemen. You get direct access to the team, honest timelines and work that brings in business.</p>{stats}</div>{CUT}</section>
<section class="sec"><div class="wrap"><div class="head c"><p class="tag">Our films</p><h2 class="lg">Made to<br><span class="b">be watched</span></h2></div><div class="films">{film("showreel","poster-showreel","Our 2027 showreel, 30 seconds")}<div class="films f2"><div class="fcard"><div><h3 class="lead">Your brand, in motion.</h3><p>We write it, design it, animate it and add the sound. You get a film that makes people stop, watch and remember your name.</p></div>{btn("Get a video made","{{contact}}","w")}</div>{film("motion","poster-motion","Motion design film, 40 seconds")}</div></div></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><h2 class="lead c" style="font-size:clamp(28px,2.5vw,36px);margin-bottom:44px">BRANDS & <span class="mute">BUSINESSES</span><br>WE’VE WORKED WITH.</h2></div>{TILES}</section>
{REVIEWS}
<section class="sec" style="padding-top:0"><div class="wrap"><div class="head c"><p class="tag">Pricing</p><h2 class="lg">Pick your<br>package</h2>{seg("p-web","p-mkt","Choose a package type")}</div><div id="p-web" role="tabpanel" aria-labelledby="t-p-web">{plans(WEB)}</div><div id="p-mkt" role="tabpanel" aria-labelledby="t-p-mkt" hidden>{plans(MKT)}</div><p class="c" style="margin-top:32px">{pill("Compare all packages","{{packages}}","s")}</p></div></section>
{PROCESS}
<section class="sec" id="faq"><div class="wrap faq"><div><p class="tag" style="margin-bottom:16px">FAQ</p><h2 class="lg">Frequently asked questions</h2></div>{faqs(FAQ)}</div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="hrow" style="margin-bottom:44px"><div class="c"><p class="tag" style="margin-bottom:16px">More from the studio</p><h2 class="lg">Beyond<br><span class="b">the</span> website</h2></div>{pill("All services","{{services}}","s")}</div><div class="three">
<a class="tcard" href="{{{{svdrone}}}}"><figure><img src="img/drone.webp" alt="Camera drone flying over a city at night" loading="lazy"></figure><p class="mute">Drone shoots</p><h3 class="h3">Capture everything from above</h3><p class="p">Aerial photos and 4K video for property, events and brands.</p></a>
<a class="tcard" href="{{{{svsystems}}}}"><figure><img src="img/ai.webp" alt="Woman in clear smart glasses under blue light" loading="lazy"></figure><p class="mute">AI assistants</p><h3 class="h3">Answer customers while you sleep</h3><p class="p">A chat assistant trained on your business, ready day and night.</p></a>
<a class="tcard" href="{{{{packages:diy}}}}"><figure><img src="img/laptop.webp" alt="Woman working on a laptop in blue light" loading="lazy"></figure><p class="mute">Business system</p><h3 class="h3">Run your company from one screen</h3><p class="p">Plan posts, capture leads and follow up from one place, from R780 a month.</p></a></div></div></section>'''

def phead(tag,h,side): return f'<header class="phead"><div class="wrap"><p class="tag">{tag}</p><h1 class="xl">{h}</h1><div class="side">{side}</div></div></header>'
work=phead('Portfolio','Work that<br>gets noticed',f'<p>Eight live websites, designed and built by our team. Click any project to visit it.</p>{btn("Start yours","{{contact}}")}')+f'<section class="wrap" style="padding-bottom:110px"><div class="hosted"><img src="img/step-plan.webp" width="1000" height="962" alt=""><p><b data-to="40">40+</b><span>websites managed and hosted by us</span></p></div><div class="deck">{"".join(case(w,True).replace("<h3","<h2").replace("</h3>","</h2>") for w in W)}</div></section>'
def sv(i,s):
    k,n,img,d,l=s
    src=f'img/{img}.webp'
    return f'<article class="sv" id="{{{{id:{k}}}}}"><p class="num">{i:02d}</p><div><h2 class="h3" style="margin-bottom:22px;text-transform:uppercase;font-weight:800">{n}</h2><figure><img src="{src}" alt="" loading="lazy" decoding="async"></figure></div><div class="txt"><div><p>{d}</p><p class="more2">{pill("Read more","{{"+BYOLD[k]+"}}","",f'aria-label="Read more about {SERVICES[BYOLD[k]]["name"].lower()}"')}</p></div><div><p class="tag">What’s included</p><ul>{"".join(f"<li>{x}</li>" for x in l)}</ul></div></div></article>'
services=phead('Services','Everything<br>your brand needs',f'<p>One team for your website, your marketing and the systems behind it.</p>{btn("See packages","{{packages}}")}')+f'<section class="wrap" style="padding-bottom:110px">{"".join(sv(i,s) for i,s in enumerate(S,1))}</section>'

Y=I['check'].replace('<svg','<svg role="img" aria-label="Included"',1).replace('aria-hidden="true"','')
def cmp(P,rows): return '<table class="cmp"><thead><tr><th scope="col"><span class="mono">Included</span></th>'+''.join(f'<th scope="col">{p[1]}</th>' for p in P)+'</tr></thead><tbody>'+''.join('<tr><th scope="row">'+r[0]+'</th>'+''.join(f'<td>{Y if x is True else ("<span class=no>No</span>" if x is False else x)}</td>' for x in r[1:])+'</tr>' for r in rows)+'</tbody></table>'
CW=[('Price','R3,000','From R7,500','From R20,000'),('Pages','1 to 5','6 to 10','Custom'),('Custom design',True,True,True),('Mobile, tablet and desktop',True,True,True),('Contact form and click-to-call',True,True,True),('Google search setup','Basic','Every page','Every page'),('Domain and hosting connected',True,True,True),('Premium stock photography',False,True,True),('Website copy written with you',False,True,True),('Visitor analytics',False,True,True),('Online store or booking system',False,False,True),('Custom animation',False,False,True),('Lead funnel and follow-ups',False,False,True),('Team training',False,False,True)]
CM=[('Price per month from','R3,500','R5,500','R8,500'),('Website included',True,True,True),('Designed posts a day','2','2 to 3','2 to 3'),('Videos and reels',False,'Monthly','More'),('Brochures and company profiles',False,False,True),('Posters and flyers',False,False,True),('Social platforms','2','3','All'),('Captions and hashtags',True,True,True),('Scheduling and posting',True,True,True),('Monthly content calendar',True,True,True),('Results report',True,True,True),('Weekly stories',False,True,True),('Strategy call',False,True,True),('Ad campaigns managed',False,False,True),('Campaign landing page',False,False,True)]
EVERY=[('Direct team access','You speak to the people doing the work.'),('Honest timelines','You know where your project stands at every step.'),('Transparent pricing','A clear, upfront price before anything starts.'),('Unlimited revisions','We keep going until it looks right to you.'),('Long-term support','We stay on after launch day.'),('Built for every screen','Phone, tablet and desktop, all checked before launch.')]
packages=phead('Packages','Pick your<br>package',f'<p>Websites from R3,000 and monthly marketing from R3,500. Start small and move up when you are ready.</p>{btn("Book a call","{{contact}}")}')+f'''
<section class="wrap"><div class="hrow" style="margin-bottom:32px"><h2 class="md">WEBSITE PACKAGES</h2><p class="mute" style="font-size:18px">Once-off, from R3,000</p></div>{plans(WEB)}</section>
<section class="wrap" style="padding-top:clamp(72px,8vw,110px)"><div class="hrow" style="margin-bottom:32px"><h2 class="md">MARKETING PACKAGES</h2><p class="mute" style="font-size:18px">Monthly, from R3,500. Website included.</p></div>{plans(MKT)}<p class="note">{AD}</p></section>
<div class="gapt"></div>{PROCESS}
<section class="sec wrap"><div class="head c"><p class="tag">Side by side</p><h2 class="lg">What’s<br><span class="b">included</span></h2>{seg("c-web","c-mkt","Compare packages")}</div><div id="c-web" role="tabpanel" aria-labelledby="t-c-web">{cmp(WEB,CW)}</div><div id="c-mkt" role="tabpanel" aria-labelledby="t-c-mkt" hidden>{cmp(MKT,CM)}<p class="note">{AD}</p></div></section>
<section class="svc dark" style="padding-block:70px 120px"><div class="wrap"><h2 class="lg c" style="margin-bottom:52px">With every package</h2><ul style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:34px 40px;align-items:start">{"".join(f'<li><b class="h3" style="display:block;margin-bottom:10px;font-size:28px">{a}</b><span style="color:#e3ecff;font-size:18px;line-height:1.4">{b}</span></li>' for a,b in EVERY)}</ul></div></section>
<section class="sec wrap" id="{{{{id:diy}}}}"><div class="head c"><p class="tag">Rather do it yourself?</p><h2 class="lg">Run it<br>from one system</h2></div><div class="two">
<article class="box"><div><h3 class="h3">Marketing Automation</h3><p class="mute" style="margin-top:12px;font-weight:600">Your own system to plan, design and schedule your posts yourself.</p></div><p class="price"><b>R780</b> per month</p>{btn("Get the posting system","{{contact:posting}}")}{ticks(["Content planner and calendar","Poster design tools","AI caption writer","Automated post scheduling","Publishing to all your platforms"])}</article>
<article class="box k"><div><h3 class="h3">Complete Business System</h3><p style="margin-top:12px;font-weight:600">The full system to run your whole company, set up and handed over to you.</p></div><p class="price"><b>R2,500</b> per month</p>{btn("Get the full system","{{contact:system}}")}{ticks(["Everything in Marketing Automation","Your own business website","Sales funnels and landing pages","Business automations","Lead capture and follow-ups"])}</article></div>
<div class="band" style="margin-top:20px"><div><h3 class="lead">SA Broking Services client? Take 20% off.</h3><p style="margin-top:14px;font-size:18px;line-height:1.4">Mention it when you get in touch and we will apply it to your quote.</p></div>{btn("Claim it","{{contact}}")}</div></section>
<section class="sec" style="padding-top:0"><div class="wrap faq"><div><p class="tag" style="margin-bottom:16px">FAQ</p><h2 class="lg">Good to know</h2></div>{faqs([FAQ[1],FAQ[2],FAQ[3],('Can I change packages later?','Yes. Many clients start small and move up when they are ready. Your website or content carries over, so nothing gets thrown away.'),('What do you need from me to start?','Your logo if you have one, a few lines about what you do, and any photos you want to use. If you have none of that yet, we can create it for you.')])}</div></section>'''

about=phead('About','Meet the<br>founder',f'<p>Strategy, marketing, design and tech under one roof, with one person you can always call.</p>{btn("Let’s talk","{{contact}}")}')+f'''
<section class="wrap"><div class="portrait"><img src="img/kelvin.webp" srcset="img/kelvin-900.webp 900w, img/kelvin.webp 1448w" sizes="(min-width:1440px) 1310px, 92vw" fetchpriority="high" width="1448" height="1086" alt="Kelvin van Wyk, founder of SA Broking Marketing" style="aspect-ratio:16/9;object-position:50% 20%"></div></section>
<section class="sec wrap split"><h2 class="lg">Hi, I’m<br><span class="b">Kelvin</span></h2><div><p class="lead" style="font-weight:650;line-height:1.08">I built this agency around a simple idea: combine strategy, marketing, design and digital expertise, then partner closely with businesses ready to grow.</p><p class="mute" style="margin-top:22px;font-size:18px;line-height:1.5">No layers and no middlemen. When you work with us you speak to the people doing the work, and you get direct, high-quality results that move your business forward.</p></div></section>
<section class="blk2 dark" style="margin-top:60px"><div class="wrap"><p class="tag">The numbers</p>{stats.replace('class="stats"','class="stats" style="margin-top:40px"')}</div>{CUT}</section>
<section class="sec wrap"><div class="head c"><p class="tag">Values</p><h2 class="lg">What<br><span class="b">drives us</span></h2></div><ul class="two">{"".join(f'<li class="box"><h3 class="h3">{a}</h3><p class="mute" style="font-size:18px">{b}</p></li>' for a,b in [('Creative excellence','Work that looks beautiful and is built around your brand, your customers and your goals.'),('Client-centred','We listen first and design second, so the result reflects your vision.'),('Efficiency first','Fast turnarounds without cutting corners. We communicate clearly and ship on time.'),('Transparent pricing','No hidden fees and no surprise invoices. You approve the price from day one.')])}</ul></section>
{PROCESS}'''
opts=['A quick question']+[f'Website: {p[1]} ({"" if p[0]=="launch" else "from "}{p[3]})' for p in WEB]+[f'Marketing: {p[1]} (from {p[3]} a month)' for p in MKT]+['Marketing Automation (R780 a month)','Complete Business System (R2,500 a month)','Drone shoot or video']
contact=phead('Contact','Let’s build<br>yours',f'<p>Tell us about your business. We will come back to you with ideas and a clear price.</p>')+f'''
<section class="wrap split" style="padding-bottom:110px"><form class="form" novalidate-off><label for="name">Your name<input id="name" name="name" autocomplete="name" required></label><label for="email">Email<input id="email" name="email" type="email" autocomplete="email" required></label><label for="phone">Phone<input id="phone" name="phone" type="tel" autocomplete="tel"></label><label for="pack">What do you need?<select id="pack" name="pack">{"".join(f"<option>{o}</option>" for o in opts)}</select></label><label for="msg">About your project<textarea id="msg" name="msg" required></textarea></label><button class="btn full" type="submit">Send enquiry<i>{I["arrow"]}</i></button><output aria-live="polite"></output></form>
<div class="cinfo"><a href="mailto:kelvin@sabroking.co.za"><span class="mute">Email</span><b>kelvin@sabroking.co.za</b></a><a href="tel:+27662202498"><span class="mute">Call</span><b>+27 66 220 2498</b></a><div><span class="mute">Office</span><b>282 Voortrekker Road, Krugersdorp</b></div><a href="{IG}" target="_blank" rel="noopener"><span class="mute">Instagram</span><b>@sa_broking_marketing</b></a><a href="{LI}" target="_blank" rel="noopener"><span class="mute">LinkedIn</span><b>Kelvin van Wyk</b></a></div></section>'''.replace(' novalidate-off','')
def service(k):
    v=SERVICES[k]; go,to=v['cta']
    src=f'img/{v["img"]}.webp'
    rel=[w for w in W if w[0] in v['work']]
    others=''.join(f'<li><a href="{{{{{o}}}}}">{SERVICES[o]["name"]}{I["arrow"]}</a></li>' for o in SERVICES if o!=k)
    return phead(AREA,v['h'],f'<p>{v["side"]}</p>{btn(go,"{{"+to+"}}")}')+f'''
<section class="wrap"><div class="portrait wide"><img src="{src}" srcset="img/{v['img']}-900.webp 1000w, {src} 1800w" sizes="(min-width:1440px) 1310px, 92vw" alt="{v['alt']}" width="1600" height="900" fetchpriority="high"></div></section>
<section class="sec wrap split"><h2 class="lead">{v['lead']}</h2><div class="copy">{"".join(f"<p>{x}</p>" for x in v['body'])}</div></section>
<section class="wrap"><div class="hrow left"><h2 class="lg">What<br><span class="b">you get</span></h2></div><ul class="grid6">{"".join(f'<li><h3 class="h4">{a}</h3><p>{b}</p></li>' for a,b in v['boxes'])}</ul>
<div class="cost"><p>{v['price']}</p>{btn(go,"{{"+to+"}}","w")}</div></section>
'''+(f'<section class="sec wrap end0"><div class="head c"><p class="tag">Recent work</p><h2 class="lg">Built by us</h2></div><div class="two">{"".join(mini(w) for w in rel)}</div></section>' if rel else '')+f'''<div class="gapt"></div>{PROCESS}
<section class="sec"><div class="wrap faq"><div><p class="tag" style="margin-bottom:16px">FAQ</p><h2 class="lg">{v['name']} questions</h2></div>{faqs(v['faq'])}</div></section>
<section class="wrap more3"><h2 class="tag">More services</h2><ul>{others}</ul></section>'''
def legal(tag,h,intro,parts):
    o=''
    for t,b in parts:
        o+=f'<section><h2 class="h4">{t}</h2>'+''.join('<ul>'+''.join(f'<li>{y}</li>' for y in x)+'</ul>' if isinstance(x,list) else (f'<h3>{x[2:]}</h3>' if x.startswith('**') else f'<p>{x}</p>') for x in b)+'</section>'
    return f'<header class="phead"><div class="wrap"><p class="tag">{tag}</p><h1 class="xl">{h}</h1></div></header><article class="wrap legal"><p class="lead2">{intro[0]}</p><p class="mute">{intro[1]}</p>{o}</article>'
privacy=legal('POPIA','Privacy<br>policy',PRIVACY_INTRO,PRIVACY)
terms=legal('SA AI Kit','Terms and<br>conditions',TERMS_INTRO,TERMS)
missing=phead('Error 404','Page not<br>found',f'<p>This page has moved or never existed. Everything else is right where you left it.</p>{btn("Back to home","{{home}}")}')+'<div class="gapt"></div>'
BODY=dict(home=home,work=work,services=services,packages=packages,about=about,contact=contact,privacy=privacy,terms=terms,**{k:service(k) for k in SERVICES})
FAQS={'home':FAQ,**{k:v['faq'] for k,v in SERVICES.items()}}

def header(cur):
    nav=''.join(f'<a href="{{{{{k}}}}}" data-v="{k}"{" aria-current=page" if k==cur else ""}>{n}</a>' for k,n in pages)
    return f'''<header class="top"><div class="wrap"><a class="logo" href="{{{{home}}}}" aria-label="SA Broking Marketing, home"><span></span>SA Broking Marketing</a><button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="menu"><svg class="m" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 6.500h16M4 12h16M10 17.500h10"/></svg><svg class="x" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div></header>
<div class="menu" id="menu"><div class="wrap"><nav aria-label="Main">{nav}</nav><p class="info"><a href="mailto:kelvin@sabroking.co.za">kelvin@sabroking.co.za</a><a href="tel:+27662202498">+27 66 220 2498</a><span>282 Voortrekker Road, Krugersdorp</span></p></div></div>'''
footer=f'''<footer class="foot"><div class="in"><a class="big" href="{{{{contact}}}}">Let’s work</a><div class="fcols"><div class="fl"><a class="logo" href="{{{{home}}}}" aria-label="SA Broking Marketing, home"><span></span>SA Broking Marketing</a><p><span class="tag" style="display:block">Location</span><b>282 Voortrekker Road, Krugersdorp</b></p><p><span class="tag" style="display:block">Phone</span><b><a href="tel:+27662202498">+27 66 220 2498</a></b></p><p><span class="tag" style="display:block">Email</span><b><a href="mailto:kelvin@sabroking.co.za">kelvin@sabroking.co.za</a></b></p></div>
<div class="fn"><div><p class="mono" style="margin-bottom:10px">Pages</p><ul>{''.join(f'<li><a href="{{{{{k}}}}}">{n}</a></li>' for k,n in pages)}</ul></div><div><p class="mono" style="margin-bottom:10px">Services</p><ul>{''.join(f'<li><a href="{{{{{BYOLD[s[0]]}}}}}">{s[1]}</a></li>' for s in S)}</ul></div></div></div>
<div class="fbar"><span>© 2026 SA Broking Marketing</span><span><a href="{{{{privacy}}}}">Privacy</a> &nbsp; <a href="{{{{terms}}}}">Terms (SA AI Kit)</a> &nbsp; <a href="https://sabroking.co.za" target="_blank" rel="noopener">SA Broking Services</a></span><span class="soc"><a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{I["ig"]}</a><a href="{LI}" target="_blank" rel="noopener" aria-label="LinkedIn">{I["li"]}</a><a href="mailto:kelvin@sabroking.co.za" aria-label="Email">{I["mail"]}</a></span></div></div></footer>'''
META={'home':('Web Design & Marketing Agency Krugersdorp | SA Broking Marketing','Websites from R3,000 and monthly marketing from R3,500. Web design, branding, social media and motion videos from Krugersdorp for businesses across South Africa.'),
'work':('Website Portfolio | SA Broking Marketing','See live websites designed and built by SA Broking Marketing in Krugersdorp, from fire systems and property to accounting, retail and sport.'),
'services':('Web Design, Branding & Marketing Services | SA Broking Marketing','Websites, online stores, branding, social media, motion videos, drone shoots, AI assistants and business systems from one team in Krugersdorp.'),
'packages':('Website & Marketing Prices from R3,000 | SA Broking Marketing','Website packages from R3,000 once-off and marketing packages from R3,500 a month with a website included. See exactly what you get, side by side.'),
'about':('About Kelvin van Wyk | SA Broking Marketing','Meet Kelvin van Wyk, founder of SA Broking Marketing in Krugersdorp, and see how the agency designs websites, brands and marketing that grow businesses.'),
'contact':('Contact Us in Krugersdorp | SA Broking Marketing','Email kelvin@sabroking.co.za or call +27 66 220 2498 to start your website, branding or marketing project. 282 Voortrekker Road, Krugersdorp.'),
'privacy':('Privacy Policy (POPIA) | SA Broking Marketing','How SA Broking Marketing collects, uses and protects your personal information under POPIA. No tracking cookies and no advertising pixels.'),
'terms':('SA AI Kit Terms and Conditions | SA Broking Marketing','The plain-English terms for buying and using the SA AI Kit, including price, access, refunds, the go-live service and optional hosting.'),
**{k:(v['title'],v['desc']) for k,v in SERVICES.items()}}
def fmulti(m):
    a,_,b=m.group(1).partition(':')
    if a=='id': return b
    return PATH[a]+('#'+b if b else '')
def fsingle(m):
    a,_,b=m.group(1).partition(':')
    return ('' if a=='id' else '#')+(b or a)
R=re.compile(r'\{\{([a-z]+(?::[a-z]+)?)\}\}')
E=lambda t: html.escape(html.unescape(t),quote=True)

# --- stylesheet: every inline style becomes a class, so the security policy can ban inline styles completely
STYLES={}
def unstyle(h):
    def tag(m):
        t=m.group(0); st=re.search(r' style="([^"]*)"',t)
        if not st: return t
        rule=st.group(1).strip().rstrip(';'); n='z'+hashlib.sha256(rule.encode()).hexdigest()[:6]
        STYLES[n]=';'.join(x.strip()+'!important' for x in rule.split(';') if x.strip())
        t=t.replace(st.group(0),'')
        return t.replace(' class="',f' class="{n} ',1) if ' class="' in t else re.sub(r'^<([a-z0-9]+)',rf'<\1 class="{n}"',t)
    return re.sub(r'<[a-z][^<>]*>',tag,h)
def absolute(h):   # clean addresses need asset links that start at the root of the site
    h=re.sub(r'(src|href|poster)="(img|video)/',r'\1="/\2/',h)
    return re.sub(r'srcset="([^"]*)"',lambda m:'srcset="'+re.sub(r'(^|, )img/',r'\1/img/',m.group(1))+'"',h)

lg=open(OUT+'/img/logo.svg').read(); path=re.search(r'<path[^>]* d="([^"]+)"',lg).group(1)
open(OUT+'/img/favicon.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1200"><rect width="1200" height="1200" rx="270" fill="#1f5fe8"/><path transform="translate(188 323) scale(.9)" fill="#fff" fill-rule="evenodd" d="{path}"/></svg>')
def page(k,body):
    return unstyle(f'<a class="skip" href="#main">Skip to content</a>\n{header(k)}\n<main id="main">\n{body}\n</main>\n{footer}')
built={k:R.sub(fmulti,page(k,BODY[k])) for k in PATH}
built['404']=R.sub(fmulti,page('404',missing))
views=''.join(f'\n<div class="view" id="view-{k}"{"" if k=="home" else " hidden"}>\n{BODY[k]}\n</div>' for k in PATH)
single=unstyle(R.sub(fsingle,header('home')+f'\n<main>{views}\n</main>\n'+footer))
css=open(SRC+'/site.css').read()+'\n/* one-off styles collected from the pages */\n'+''.join(f'.{n}{{{r}}}' for n,r in sorted(STYLES.items()))+'\n'
open(OUT+'/site.css','w').write(css)
for f in ('site.js','cursor.js'): shutil.copy(f'{SRC}/{f}',OUT)
V={f:hashlib.sha256(open(f'{OUT}/{f}','rb').read()).hexdigest()[:10] for f in ('site.css','site.js','cursor.js')}

for f in os.listdir(OUT):
    if f.endswith('.html'): os.remove(f'{OUT}/{f}')
shutil.rmtree(OUT+'/services',ignore_errors=True); os.makedirs(OUT+'/services')
for k,b in built.items():
    b=absolute(b)
    if k=='404': t,d,extra='Page not found | SA Broking Marketing','This page could not be found.','<meta name="robots" content="noindex">\n'
    else: (t,d),extra=META[k],seo.head(k,PATH[k],*META[k],FAQS.get(k),SERVICES,W,URL,WEB,MKT)
    pre='<link rel="preload" href="/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>\n'+('<link rel="preload" href="/img/hero-m.webp" as="image" media="(max-width:700px)" fetchpriority="high">\n<link rel="preload" href="/img/hero.webp" as="image" media="(min-width:701px)" fetchpriority="high">\n' if k=='home' else '')
    h=f'''<!DOCTYPE html>
<html lang="en-ZA">
<head>
<meta charset="utf-8">
<title>{E(t)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{E(d)}">
{extra}<meta name="theme-color" content="#101010">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
{pre}<link rel="stylesheet" href="/site.css?v={V["site.css"]}">
</head>
<body>
{b}
<script src="/site.js?v={V["site.js"]}" defer></script>
<script src="/cursor.js?v={V["cursor.js"]}" defer></script>
</body>
</html>
'''
    left=re.findall(r'\{\{.*?\}\}| style="',h); assert not left,(k,left[:3])
    open(f'{OUT}/'+('404' if k=='404' else 'index' if k=='home' else PATH[k][1:])+'.html','w').write(h)
seo.files(OUT,PATH,META,SERVICES,W,URL,WEB,MKT,FAQ)
print('built',len(built),'pages')

# single-file preview, never deployed
if ART:
    shutil.rmtree(ART,ignore_errors=True); os.makedirs(ART)
    for x in ('img','video','fonts'): shutil.copytree(f'{OUT}/{x}',f'{ART}/{x}')
    shutil.rmtree(ART+'/img/share',ignore_errors=True)
    for f in ('site.css','site.js','cursor.js'): shutil.copy(f'{OUT}/{f}',ART)
    search='<meta name="claude:search" content="Website redesign for SA Broking Marketing, a web design and marketing agency in Krugersdorp. Shows portfolio laptop mockups, services, films, website and marketing package pricing, testimonials and a contact form. Bold black, white and blue agency look with very large headings.">'
    keep=open(os.environ['KEEP']).read()
    open(ART+'/index.html','w').write(f'''<!DOCTYPE html>
<html lang="en-ZA">
<head>
<meta charset="utf-8">
<title>SA Broking Marketing website</title>
{search}
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{E(META['home'][1])}">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="site.css">
</head>
<body>
{single}
<script src="views.js"></script>
<script src="site.js"></script>
<script src="cursor.js"></script>
{keep}
</body>
</html>
''')
