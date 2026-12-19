import json,os,re
d=os.path.dirname(os.path.abspath(__file__))
data=json.load(open(os.path.join(d,'..','data.json')))
nav_p=os.path.join(d,'..','navidad.json')
if os.path.exists(nav_p):
    n=json.load(open(nav_p))
    plain=lambda s: re.sub(r'\*\*','',s)
    exprs=[[es,ru] for es,ru,_ in n['IDIOMS']]+[[es,ru] for es,ru,_ in n['DAILY']]
    exprs+=[[w,plain(tr)] for blk in n['VOCAB'] for w,tag,s,tr in blk[2] if w in ('pedir un deseo','brindar / el brindis','las doce campanadas')]
    ru={'AR':'Праздники: Аргентина','':'Праздники: Россия'}
    tops=[]
    for t in n['TEXTS']:
        tops.append({'title':t['title'],'ru':'Праздники: Аргентина' if t['variant']=='AR' else 'Праздники: Россия',
                     'variant':t['variant'],'expressions':exprs,'vocab':[],'text':t['text'],'note':t['note'],'questions':n['QUESTIONS']})
    data['TOPICS']=tops+data['TOPICS']
    data['NAV']={
      'voc':[{'es':w,'ru':tr,'ex':s} for blk in n['VOCAB'] for w,tag,s,tr in blk[2]],
      'fr':[{'es':es,'ru':r,'ex':''} for g in n['PHRASES'] for es,r in g[1]]+[{'es':es,'ru':r,'ex':x} for es,r,x in n['IDIOMS']],
      'sl':[{'es':w,'ru':r,'ex':x} for w,lv,r,x in n['WORDS']]+[{'es':w,'ru':r,'ex':x} for w,r,x in n['DAILY']],
    }
js=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
s=open(os.path.join(d,'src.html')).read().replace('/*DATA*/',js)
open(os.path.join(d,'index.html'),'w').write(s); print(len(s))
