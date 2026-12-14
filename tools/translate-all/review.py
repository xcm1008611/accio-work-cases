# 汇总已写出的译稿：检查通过数、数字是否都在原文里、备注、换算类可疑说法
import json,glob,re,os,sys,collections
B=os.path.dirname(os.path.abspath(__file__))
src={}
for f in glob.glob(B+'/in/*/*.txt'): src[os.path.basename(f)[:-4]]=f
tot=0;miss=[];notes=[];zhe=[];n=0;L=collections.Counter()
for f in sorted(glob.glob(B+'/out/*.json')):
    s=os.path.basename(f)[:-5]
    if s not in src: continue
    try: d=json.load(open(f))
    except Exception: continue
    if not isinstance(d,dict): continue
    n+=1; t=open(src[s]).read().replace(',',''); F={float(x) for x in re.findall(r'\d+(?:\.\d+)?',t)}
    body=json.dumps([d.get(k) for k in('title','summary','metrics','background','before','after','steps','output','takeaways','pitfalls','faq')],ensure_ascii=False).replace(',','')
    for m in re.finditer(r'(\d+(?:\.\d+)?)( ?[万亿])?',body):
        x=float(m.group(1));u=m.group(2);tot+=1
        if x<=12 and not u: continue
        c={x}
        if u: k=1e4 if '万' in u else 1e8; c={x,x*k,x*k/1e3,x*k/1e6,x*k/1e9}
        if not any(abs(a-b)<=1e-6*max(1,abs(a)) for a in c for b in F): miss.append((s,body[max(0,m.start()-22):m.end()+16].replace('"','')))
    for m in re.finditer(r'.{0,14}\d(?:\.\d)? ?折.{0,10}',body): zhe.append((s,m.group(0).replace('"','')))
    if d.get('note'): notes.append((s,d['note']))
    L['长' if '页面步骤数：1 ' not in t[:30] and '页面步骤数：2 ' not in t[:30] else '短']+=1
print('译稿',n,dict(L),'| 数字',tot,'原文里找不到',len(miss),'涉及',len({a for a,_ in miss}),'篇 | 写了“几折”',len(zhe),'| 有备注',len(notes))
if '-v' in sys.argv:
    for a,b in miss[:60]: print('  数字?',a[:40],'|',b)
    for a,b in zhe[:40]: print('  折?',a[:40],'|',b)
    for a,b in notes[:80]: print('  备注',a[:40],'|',b[:150])
json.dump({'miss':miss,'zhe':zhe,'notes':notes},open(B+'/review.json','w'),ensure_ascii=False,indent=1)
