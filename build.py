# Builds index.html and feed.xml from template.html + ratings.json. Run: python3 -I build.py
import json,os
from xml.sax.saxutils import escape
d=os.path.dirname(os.path.abspath(__file__))
SITE='https://concessionreport.github.io/'
t=open(os.path.join(d,'template.html')).read()
rs=json.load(open(os.path.join(d,'ratings.json')))
data=json.dumps(rs,ensure_ascii=False).replace('<','\\u003c')
a=t.index('/*DATA*/');b=t.index('/*END*/')
t=t[:a]+data+t[b+7:]
menus=json.dumps(json.load(open(os.path.join(d,'menus.json'))) if os.path.exists(os.path.join(d,'menus.json')) else {},ensure_ascii=False).replace('<','\\u003c')
a=t.index('/*MENUS*/');b=t.index('/*ENDM*/')
open(os.path.join(d,'index.html'),'w').write(t[:a]+menus+t[b+8:])
schools={}
import re
for m in re.finditer(r'\["([^"]+)","([^"]+)","([^"]+)"\]',t):
    sid=re.sub(r'^-|-$','',re.sub(r'[^a-z0-9]+','-',m.group(1).lower())); schools[sid]=m.group(1)
rs=sorted(rs,key=lambda r:r['at'],reverse=True)
ent=[]
for r in rs:
    name=schools.get(r['school'],r['school'])
    items='; '.join(f"{i['name']} {i['score']}" if i.get('score') is not None else i['name'] for i in r.get('items',[]))
    body=''.join(f"<p><b>{escape(i['name'])}</b>{' '+str(i['score']) if i.get('score') is not None else ''}</p><p>{escape(i.get('note',''))}</p>" for i in r.get('items',[]))
    if r.get('overall') is not None: body=f"<p>Overall: {r['overall']}</p>"+body
    if r.get('note'): body+=f"<p>{escape(r['note'])}</p>"
    ent.append(f"""<entry><id>{SITE}#{escape(r['id'])}</id><title>{escape(name)} ({escape(r['sport'])}): {escape(items)}</title><updated>{r['at']}</updated><link href="{SITE}"/><author><name>{escape(r.get('reviewer','Administration'))}</name></author><content type="html">{escape(body)}</content></entry>""")
feed=f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>The Concessions Report</title><subtitle>New concession stand reviews</subtitle><id>{SITE}</id><link href="{SITE}"/><link rel="self" href="{SITE}feed.xml"/><updated>{rs[0]['at'] if rs else '2026-12-05T00:00:00Z'}</updated>
{''.join(ent)}
</feed>
"""
open(os.path.join(d,'feed.xml'),'w').write(feed)
print('built',len(rs),'reviews')
