"""Everything search engines, AI assistants and social apps read: tags, structured data, sitemap, robots and feeds."""
import json,html,datetime,os
SITE='https://sabrokingmarketing.co.za'; TODAY=datetime.date.today().isoformat()
NAME='SA Broking Marketing'; EMAIL='kelvin@sabroking.co.za'; TEL='+27662202498'
IG='https://www.instagram.com/sa_broking_marketing/'; LI='https://www.linkedin.com/in/kelvin-van-wyk-1b53132ab'
INDEXNOW='ee4ca10ed36434baa368821b61b91bbb'
E=lambda t: html.escape(html.unescape(t),quote=True)
num=lambda p: p.replace('R','').replace(',','')
areas=[{'@type':'City','name':n} for n in ('Krugersdorp','Johannesburg','Roodepoort','Randfontein')]+[{'@type':'AdministrativeArea','name':'Gauteng'},{'@type':'Country','name':'South Africa'}]
def business(SERVICES):
    return {'@type':['ProfessionalService','Organization'],'@id':SITE+'/#business','name':NAME,'url':SITE+'/','logo':{'@type':'ImageObject','url':SITE+'/img/icon-512.png','width':512,'height':512},'image':SITE+'/img/share/home.jpg',
    'description':'Web design, branding, social media, video and marketing automation agency in Krugersdorp, South Africa.','email':EMAIL,'telephone':TEL,'priceRange':'From R3,000','currenciesAccepted':'ZAR',
    'address':{'@type':'PostalAddress','streetAddress':'282 Voortrekker Road, Noordheuwel','addressLocality':'Krugersdorp','addressRegion':'Gauteng','postalCode':'1739','addressCountry':'ZA'},
    'geo':{'@type':'GeoCoordinates','latitude':-26.0937861,'longitude':27.7913573},'areaServed':areas,'founder':{'@id':SITE+'/#kelvin'},'parentOrganization':{'@type':'Organization','name':'SA Broking Services','url':'https://sabroking.co.za'},'sameAs':[IG,LI],
    'contactPoint':{'@type':'ContactPoint','contactType':'sales','telephone':TEL,'email':EMAIL,'areaServed':'ZA'},
    'knowsAbout':[v['type'] for v in SERVICES.values()]+['Search engine optimisation','User interface design']}
KELVIN={'@type':'Person','@id':SITE+'/#kelvin','name':'Kelvin van Wyk','jobTitle':'Founder','image':SITE+'/img/kelvin.webp','worksFor':{'@id':SITE+'/#business'},'url':SITE+'/about','sameAs':[LI]}
VIDEOS=[('showreel','SA Broking Marketing 2027 showreel','A 30 second showreel of websites, branding, social media and motion design by SA Broking Marketing.','poster-showreel','PT30S'),
('motion','Motion design film by SA Broking Marketing','A 40 second motion design film showing how SA Broking Marketing writes, designs and animates brand videos.','poster-motion','PT40S')]
def offers(P,monthly):
    o=[]
    for s,n,d,p,per,f in P:
        spec={'@type':'UnitPriceSpecification' if monthly else 'PriceSpecification','priceCurrency':'ZAR'}
        spec['price' if s=='launch' else 'minPrice']=num(p)
        if monthly: spec.update(unitCode='MON',referenceQuantity={'@type':'QuantitativeValue','value':1,'unitCode':'MON'})
        x={'@type':'Offer','name':f'{n} {"marketing" if monthly else "website"} package','description':d,'priceSpecification':spec,'url':SITE+'/packages','availability':'https://schema.org/InStock','seller':{'@id':SITE+'/#business'}}
        if s=='launch': x.update(price=num(p),priceCurrency='ZAR')
        o.append(x)
    return o
def head(k,path,title,desc,faq,SERVICES,W,URL,WEB,MKT):
    url=SITE+path; img=f'{SITE}/img/share/{k}.jpg'; ty={'about':'AboutPage','contact':'ContactPage','work':'CollectionPage','services':'CollectionPage'}.get(k,'WebPage')
    g=[business(SERVICES),KELVIN,{'@type':'WebSite','@id':SITE+'/#website','url':SITE+'/','name':NAME,'publisher':{'@id':SITE+'/#business'},'inLanguage':'en-ZA'},
       {'@type':ty,'@id':url+'#page','url':url,'name':html.unescape(title),'description':html.unescape(desc),'isPartOf':{'@id':SITE+'/#website'},'about':{'@id':SITE+'/#business'},'inLanguage':'en-ZA','dateModified':TODAY,'primaryImageOfPage':{'@type':'ImageObject','url':img,'width':1200,'height':630}}]
    if k!='home':
        trail=[('Home','/')]+([('Services','/services'),(SERVICES[k]['name'],path)] if k in SERVICES else [({'work':'Work','services':'Services','packages':'Packages','about':'About','contact':'Contact','privacy':'Privacy policy','terms':'SA AI Kit terms'}[k],path)])
        g.append({'@type':'BreadcrumbList','@id':url+'#trail','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':SITE+p} for i,(n,p) in enumerate(trail,1)]}); g[3]['breadcrumb']={'@id':url+'#trail'}
    if k in SERVICES:
        v=SERVICES[k]; s={'@type':'Service','@id':url+'#service','name':v['name'],'serviceType':v['type'],'description':v['desc'],'url':url,'provider':{'@id':SITE+'/#business'},'areaServed':areas,'image':f"{SITE}/img/{v['img']}.webp"}
        if k=='svweb': s['offers']=offers(WEB,False)
        if k=='svsocial': s['offers']=offers(MKT,True)
        g.append(s); g[3]['mainEntity']={'@id':url+'#service'}
    if k=='packages': g.append({'@type':'OfferCatalog','name':'Website and marketing packages','itemListElement':offers(WEB,False)+offers(MKT,True)})
    if k=='services': g.append({'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'name':v['name'],'url':SITE+v['url']} for i,v in enumerate(SERVICES.values(),1)]})
    if k=='work': g.append({'@type':'ItemList','name':'Websites built by SA Broking Marketing','itemListElement':[{'@type':'ListItem','position':i,'item':{'@type':'WebSite','name':w[1],'url':URL[w[0]],'description':w[4],'creator':{'@id':SITE+'/#business'}}} for i,w in enumerate(W,1)]})
    if faq: g.append({'@type':'FAQPage','@id':url+'#faq','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faq]})
    if k=='home': g+=[{'@type':'VideoObject','name':n,'description':d,'thumbnailUrl':f'{SITE}/img/{p}.webp','contentUrl':f'{SITE}/video/{f}.mp4','uploadDate':'2026-12-25T12:00:00+02:00','duration':t,'publisher':{'@id':SITE+'/#business'}} for f,n,d,p,t in VIDEOS]
    data=json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    return f'''<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
<meta name="author" content="Kelvin van Wyk">
<meta name="geo.region" content="ZA-GP">
<meta name="geo.placename" content="Krugersdorp">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="en_ZA">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{E(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{img}">
<script type="application/ld+json">{data}</script>
'''
def files(OUT,PATH,META,SERVICES,W,URL,WEB,MKT,FAQ):
    w=lambda f,t:(os.makedirs(os.path.dirname(f'{OUT}/{f}') or OUT,exist_ok=True),open(f'{OUT}/{f}','w').write(t))
    imgs={'home':[f'work-{x[0]}' for x in W[:5]]+['drone','ai','laptop'],'work':[f'work-{x[0]}' for x in W],'about':['kelvin'],**{k:[v['img']] for k,v in SERVICES.items()}}
    sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n'
    for k,p in PATH.items():
        sm+=f'<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod>'+''.join(f'<image:image><image:loc>{SITE}/img/{i}.webp</image:loc></image:image>' for i in imgs.get(k,[]))
        if k=='home': sm+=''.join(f'<video:video><video:thumbnail_loc>{SITE}/img/{t}.webp</video:thumbnail_loc><video:title>{E(n)}</video:title><video:description>{E(d)}</video:description><video:content_loc>{SITE}/video/{f}.mp4</video:content_loc><video:duration>{s[2:-1]}</video:duration></video:video>' for f,n,d,t,s in VIDEOS)
        sm+='</url>\n'
    w('sitemap.xml',sm+'</urlset>\n')
    w('robots.txt',f'# Search engines and AI assistants are welcome\nUser-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    w(INDEXNOW+'.txt',INDEXNOW)
    w('site.webmanifest',json.dumps({'name':NAME,'short_name':'SA Broking','description':META['home'][1],'start_url':'/','display':'browser','lang':'en-ZA','background_color':'#ffffff','theme_color':'#101010','icons':[{'src':'/img/icon-192.png','sizes':'192x192','type':'image/png'},{'src':'/img/icon-512.png','sizes':'512x512','type':'image/png','purpose':'any'}]},indent=1)+'\n')
    exp=(datetime.date.today()+datetime.timedelta(days=360)).isoformat()
    w('.well-known/security.txt',f'Contact: mailto:{EMAIL}\nExpires: {exp}T00:00:00.000Z\nPreferred-Languages: en\nCanonical: {SITE}/.well-known/security.txt\n')
    L=[f'# {NAME}','','> Web design, branding, social media, video and marketing automation agency at 282 Voortrekker Road, Krugersdorp, South Africa. Works with businesses across South Africa and internationally. Founded by Kelvin van Wyk. Part of SA Broking Services.','',f'Contact: {EMAIL}, +27 66 220 2498','','## Prices','']
    L+=[f'- {n} website: {"" if s=="launch" else "from "}{p} once-off. {d}' for s,n,d,p,_,_ in WEB]+[f'- {n} marketing: from {p} a month, website included. {d}' for s,n,d,p,_,_ in MKT]+['- Marketing Automation: R780 a month','- Complete Business System: R2,500 a month','','## Services','']
    L+=[f'- [{v["name"]}]({SITE}{v["url"]}): {v["desc"]}' for v in SERVICES.values()]+['','## Pages','']+[f'- [{html.unescape(META[k][0]).split(" | ")[0]}]({SITE}{PATH[k]}): {META[k][1]}' for k in ('home','work','services','packages','about','contact')]
    L+=['','## Websites built','']+[f'- [{x[1]}]({URL[x[0]]}): {x[4]}' for x in W]+['','## Common questions','']+[f'**{q}** {a}\n' for q,a in FAQ]
    w('llms.txt','\n'.join(L)+'\n')
