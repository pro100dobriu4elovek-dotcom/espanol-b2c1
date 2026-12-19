import json,os
d=os.path.dirname(os.path.abspath(__file__))
data=json.load(open(os.path.join(d,'..','data.json')))
js=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
s=open(os.path.join(d,'src.html')).read().replace('/*DATA*/',js)
open(os.path.join(d,'index.html'),'w').write(s); print(len(s))
