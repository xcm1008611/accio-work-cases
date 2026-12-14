# 抓官方案例页，只留正文文字、配图地址和几个字段，原始网页不保存（太大）
import sys,os,re,json,html,subprocess,time
from concurrent.futures import ThreadPoolExecutor
B=os.path.dirname(os.path.abspath(__file__))
def text(h):
    s=re.sub(r'(?is)<(script|style|svg|noscript)\b.*?</\1>',' ',h)
    s=re.sub(r'(?i)</(p|div|li|h\d|tr|section|td|th)>|<br[^>]*>','\n',s)
    s=html.unescape(re.sub(r'<[^>]+>',' ',s))
    return re.sub(r'\n\s*\n+','\n',re.sub(r'[ \t]+',' ',s))
def one(line):
    s,u=line.rstrip('\n').split('\t'); p=f'{B}/page2/{s}.json'
    if os.path.exists(p): return 'have'
    t=f'{B}/tmp/{s}.html'
    for k in range(3):
        r=subprocess.run(['curl','-sL','--compressed','-m','60','-A','Mozilla/5.0','-o',t,'-w','%{http_code}',u],capture_output=True,text=True)
        if r.stdout.strip()=='200' and os.path.getsize(t)>20000: break
        time.sleep(2+3*k)
    else:
        if os.path.exists(t): os.remove(t)
        return 'fail '+s+' '+r.stdout.strip()
    h=open(t,encoding='utf-8',errors='ignore').read(); os.remove(t)
    # 页面中间插的「设计模板」推广区和订阅区不是案例内容，文字和配图都去掉
    h=re.sub(r'(?is)<section class="(?:playbook-section|signup-sec)[^>]*>.*?</section>',' ',h); tx=text(h)
    imgs=[];seen=set()
    for m in re.finditer(r'<img\b[^>]*>',h):
        g=m.group(0); src=re.search(r'src="(https://[^"]*alicdn\.com/kf/[^"]+)"',g); alt=re.search(r'alt="([^"]*)"',g)
        if src and src.group(1) not in seen: seen.add(src.group(1)); imgs.append({'src':src.group(1),'alt':html.unescape(alt.group(1)) if alt else ''})
    sh=re.search(r'https://www\.accio\.com/work/share/\w+',h); up=re.search(r'updated (\d{4}-\d{2}-\d{2})',tx); pc=re.search(r'(\d+) prompts?',tx)
    json.dump({'s':s,'h':u,'t':tx,'imgs':imgs,'sh':sh.group(0) if sh else '','up':up.group(1) if up else '','pc':int(pc.group(1)) if pc else 0},open(p,'w'),ensure_ascii=False)
    time.sleep(0.1); return 'ok'
L=open(f'{B}/urls.txt').read().splitlines(); n=0; c={}
with ThreadPoolExecutor(12) as ex:
    for r in ex.map(one,L):
        n+=1; k=r.split()[0]; c[k]=c.get(k,0)+1
        if k=='fail': print(r,flush=True)
        if n%500==0: print(n,c,flush=True)
print('完成',n,c,flush=True)
