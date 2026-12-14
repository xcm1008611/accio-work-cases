import json,glob,re,os,collections
D=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/content/cases/'
tot=0;miss=[]
for f in glob.glob('in/*/*.txt'):
    s=os.path.basename(f)[:-4]; p=D+s+'.json'
    if not os.path.exists(p): continue
    d=json.load(open(p))
    if d.get('batch')!=2: continue
    src=open(f).read().replace(',','')
    S=set(re.findall(r'\d+(?:\.\d+)?',src)); F={float(x) for x in S}
    body=json.dumps([d['title'],d['summary'],d['metrics'],d['background'],d['steps'],d['output']],ensure_ascii=False).replace(',','')
    for m in re.finditer(r'(\d+(?:\.\d+)?)( ?[万亿])?',body):
        x=float(m.group(1)); u=m.group(2); tot+=1
        if x<=12 and not u: continue
        c={x}
        if u: k=1e4 if '万' in u else 1e8; c={x,x*k,x*k/1e3,x*k/1e6,x*k/1e9}
        if not any(abs(a-b)<=1e-6*max(1,abs(a)) for a in c for b in F): miss.append((s[:38],body[max(0,m.start()-22):m.end()+16]))
print('数字',tot,'原文里找不到',len(miss),'涉及',len({a for a,_ in miss}))
for a in miss: print(a[0],'|',a[1].replace('"',''))
