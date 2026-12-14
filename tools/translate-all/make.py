# 把抓下来的页面整理成给 Haiku 的输入批次：in/<批次号>/<slug>.txt
import json,re,os,glob,sys
B=os.path.dirname(os.path.abspath(__file__))
C=os.path.dirname(os.path.dirname(B))+'/'   # 项目根目录
A={x['s']:x for x in json.load(open(C+'content/official/all.json'))}
have={os.path.basename(f)[:-5] for f in glob.glob(C+'content/cases/*.json')}
DROP={'Copy','Run this session →','Try Accio Work','A representative scene from this Accio Work session.','Run this session free →','View original chat','Explore cases →','💬 Chat','◇ Accio'}
def clean(t):
    i=t.find('On this page'); j=t.find('The Situation')
    if j<0: j=max(i,0)
    k=t.find('Real Accio Work session'); head=t[k:i] if k>=0 and i>k else t[:max(i,0)]
    b=t[j:]
    for cut in ('© 20','Run this exact session in Accio Work'):
        k=b.find(cut)
        if k>0: b=b[:k]
    b=re.sub(r'Stay ahead with Accio.*?unsubscribe anytime\.','',b,flags=re.S)
    return '\n'.join(l.strip() for l in (head+'\n'+b).split('\n') if l.strip() and l.strip() not in DROP)
OLD=json.load(open(B+'/batches.json')) if os.path.exists(B+'/batches.json') else []
done={s for b in OLD for s in b}  # 已经分过批的不再动，新抓到的接在后面
R=[]
for f in sorted(glob.glob(B+'/page2/*.json')):
    try: d=json.load(open(f))
    except Exception: continue
    s=d['s']
    if s in have or s not in A or s in done: continue
    body=clean(d['t']); steps=len(re.findall(r'(?m)^Prompt \d+ ',body)) or len(re.findall(r'\n ?Prompt \d+ ',d['t']))
    R.append((A[s],d,body,min(steps,6)))
# 同一环节、长短相近的放一批；长案例一批 12 个，短案例一批 24 个
R.sort(key=lambda r:(r[3]>=3,r[0]['st'],r[0]['s']))
batches=[];cur=[];w=0;key=None
for r in R:
    k=(r[3]>=3); x=1 if k else .5
    if cur and (w+x>12 or k!=key): batches.append(cur);cur=[];w=0
    cur.append(r);w+=x;key=k
if cur: batches.append(cur)
if '--write' in sys.argv:
    for n,b in enumerate(batches,len(OLD)):
        os.makedirs(f'{B}/in/{n:03d}',exist_ok=True)
        for x,d,body,steps in b:
            m={'slug':x['s'],'stage':x['st'],'source_url':x['h'],'share_url':d['sh'],'updated':d['up'],'prompt_count':d['pc'],'images':d['imgs'][:6]}
            open(f"{B}/in/{n:03d}/{x['s']}.txt",'w').write(f'=== 页面步骤数：{max(steps,1)} ===\n=== META（原样写入输出 JSON；images 的 alt 需译成中文）===\n'+json.dumps(m,ensure_ascii=False,indent=1)+'\n=== 参考 ===\n已有中文短标题：'+x['t']+'\n=== 页面正文 ===\n'+body+'\n')
    json.dump(OLD+[[r[0]['s'] for r in b] for b in batches],open(B+'/batches.json','w'))
import collections
print('已有批次',len(OLD),'新案例',len(R),'新批次',len(batches),'长案例',sum(r[3]>=3 for r in R),'步骤数',sorted(collections.Counter(r[3] for r in R).items()))
print('正文平均字符 长',sum(len(r[2]) for r in R if r[3]>=3)//max(1,sum(r[3]>=3 for r in R)),'短',sum(len(r[2]) for r in R if r[3]<3)//max(1,sum(r[3]<3 for r in R)),'没有正文的',sum(len(r[2])<1500 for r in R))
