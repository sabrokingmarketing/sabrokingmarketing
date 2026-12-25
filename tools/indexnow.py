"""Tells Bing and other IndexNow search engines about every page. Run after going live: python3 tools/indexnow.py"""
import json,os,re,sys,urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/src'); import seo
urls=re.findall(r'<url><loc>([^<]+)',open(ROOT+'/public/sitemap.xml').read())
body=json.dumps({'host':seo.SITE[8:],'key':seo.INDEXNOW,'keyLocation':f'{seo.SITE}/{seo.INDEXNOW}.txt','urlList':urls}).encode()
print(urllib.request.urlopen(urllib.request.Request('https://api.indexnow.org/indexnow',body,{'Content-Type':'application/json; charset=utf-8'})).status,len(urls),'pages sent')
