# Builds index.html from template.html + ratings.json. Run: python3 -I build.py (from this folder)
import json,os
d=os.path.dirname(os.path.abspath(__file__))
t=open(os.path.join(d,'template.html')).read()
data=json.dumps(json.load(open(os.path.join(d,'ratings.json'))),ensure_ascii=False).replace('<','\\u003c')
a=t.index('/*DATA*/');b=t.index('/*END*/')
open(os.path.join(d,'index.html'),'w').write(t[:a]+data+t[b+7:])
print('built')
