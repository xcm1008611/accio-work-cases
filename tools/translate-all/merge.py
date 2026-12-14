# 把检查通过的译稿并进网站的 content/cases/。已有的精选和第二批不覆盖。
import json,glob,os,re,subprocess,sys
B=os.path.dirname(os.path.abspath(__file__))
C=os.path.dirname(os.path.dirname(B))+'/'   # 项目根目录
DST=C+'content/cases/'
ST0={x['s']:x['st'] for x in json.load(open(C+'content/official/all.json'))}
HOLD=set(open(B+'/hold.txt').read().split()) if os.path.exists(B+'/hold.txt') else set()   # 先不放进网站的
r=subprocess.run([sys.executable,'-I',B+'/check.py'],capture_output=True,text=True).stdout
bad={l.split()[2] for l in r.splitlines() if l.startswith(('不合格','缺','JSON'))}
NO=re.compile(r'不宜放|不适合放|不适合原样|不建议放|不建议收录|不太适合放|伪造|诈骗|uncensored')
ASK=re.compile(r'斟酌|建议.{0,12}(确认|核实|注明|避免|把关)|请.{0,6}(确认|把关|判断)|拿不准|关系不大|无关，|不是外贸|不是跨境|失败案例|风险')
SRC={os.path.basename(f)[:-4]:f for f in glob.glob(B+'/in/*/*.txt')}
PLS={'1688':r'1688','亚马逊':r'amazon|\bfba\b|\basin\b','TikTok':r'tiktok|douyin|抖音','WhatsApp':r'whatsapp','领英':r'linkedin','谷歌':r'google','海关数据':r'customs|import data|export data|trade data|海关|bill of lading|shipment'}
n=h=skip=0;notes=[];held=0;pl_cut=0
for f in sorted(glob.glob(B+'/out/*.json')):
    s=os.path.basename(f)[:-5]
    if s in bad or s not in ST0: skip+=1; continue
    try: d=json.load(open(f))
    except Exception: skip+=1; continue
    p=DST+s+'.json'
    if os.path.exists(p) and json.load(open(p)).get('batch')!=3: continue
    note=d.pop('note','')
    if note: notes.append((s,d['stage'],note))
    lv='不放' if (s in HOLD or NO.search(note)) else '请斟酌' if ASK.search(note) else '一般'
    if note: notes[-1]=(s,d['stage'],note,lv,d['title'])
    if lv=='不放': held+=1; continue
    # 配图没有逐张看过：询盘、诊断广告、其他这几类多是后台或聊天截图，先不显示
    if ST0[s] in ('inquiry','ops','other') or d['stage'] in ('inquiry','ops'):
        d['images_hidden']=[{**i,'reason':'未逐张审核，按环节先隐藏'} for i in d['images']]; d['images']=[]; h+=len(d['images_hidden'])
    else: d['images_hidden']=[]
    # 平台标签要有出处：原文没提到的平台名去掉
    x=open(SRC[s]).read().lower(); keep=[p for p in d['platforms'] if p not in PLS or re.search(PLS[p],x)]; pl_cut+=len(d['platforms'])-len(keep); d['platforms']=keep
    d['batch']=3
    json.dump(d,open(p,'w'),ensure_ascii=False,indent=2); n+=1
os.makedirs(C+'content/review',exist_ok=True)
import csv
w=csv.writer(open(C+'content/review/Haiku译稿备注.csv','w',newline='',encoding='utf-8-sig')); w.writerow(['级别','中文标题','环节','Haiku 写的备注','是否已放进网站','案例（官网网址里 usecase- 后面那段）'])
for s,st,x,lv,t in sorted(notes,key=lambda r:('不放','请斟酌','一般').index(r[3])): w.writerow([lv,t,st,x,'否' if lv=='不放' else '是',s])
import collections
print('并入',n,'未通过或缺',skip,'隐藏图',h,'有备注',len(notes),collections.Counter(r[3] for r in notes),'不放进网站',held,'去掉没出处的平台标签',pl_cut)
