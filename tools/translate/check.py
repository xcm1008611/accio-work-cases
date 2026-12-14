import json,sys,re,glob,os
B=os.path.dirname(os.path.abspath(__file__))
ROLE={'外贸工厂','贸易公司','外贸SOHO','跨境卖家','品牌出海'}
IND=set('机械设备 五金工具 汽配 消费电子 家居家具 服装鞋包 珠宝饰品 美妆个护 宠物用品 运动户外 建材 包装印刷 食品饮料 医疗健康 礼品玩具 工业材料 其他'.split())
PL=set('阿里国际站 1688 亚马逊 独立站 TikTok 领英 邮件 WhatsApp 海关数据 谷歌'.split())
ST={'research','listing','visual','inquiry','ops','growth','supply'}
ks=[sys.argv[1].zfill(2)] if len(sys.argv)>1 else sorted(os.listdir(B+'/in'))
ok=n=0
for k in ks:
  for f in sorted(glob.glob(f'{B}/in/{k}/*.txt')):
    n+=1; slug=os.path.basename(f)[:-4]; p=f'{B}/out/{slug}.json'; e=[]
    src=open(f,encoding='utf-8').read(); m=json.loads(src[src.index('{'):src.index('=== 参考')])
    if not os.path.exists(p): print('缺',k,slug); continue
    try: d=json.load(open(p,encoding='utf-8'))
    except Exception as x: print('JSON 不合法',slug,x); continue
    for q in ('slug','source_url','share_url','updated','prompt_count'):
        if d.get(q)!=m[q]: e.append(q+' 和 META 不一致')
    if [i.get('src') for i in d.get('images',[])]!=[i['src'] for i in m['images']]: e.append('images 和 META 不一致')
    if d.get('stage') not in ST: e.append('stage')
    if d.get('role') not in ROLE: e.append('role')
    if d.get('industry') not in IND: e.append('industry')
    if not set(d.get('platforms',['x']))<=PL: e.append('platforms')
    if not isinstance(d.get('agent'),str): e.append('agent')
    if not 4<=len(d.get('title',''))<=32: e.append('title 长度')
    for q,a,b in (('metrics',3,4),('before',3,4),('after',3,4),('steps',3,6),('takeaways',3,5),('replay',3,6),('faq',3,4)):
        if not a<=len(d.get(q) or [])<=b: e.append(f'{q} 数量 {len(d.get(q) or [])}，应为 {a} 到 {b}')
    for q in ('summary','background','output'):
        if not d.get(q): e.append('缺 '+q)
    if not isinstance(d.get('pitfalls'),list): e.append('pitfalls')
    for i,s in enumerate(d.get('steps') or []):
        if not s.get('prompt') or not s.get('result') or 'table' not in s: e.append(f'steps[{i}] 缺字段')
        t=s.get('table')
        if t and any(len(r)!=len(t['head']) for r in t['rows']): e.append(f'steps[{i}] 表格列数不齐')
    for q,x in (('metrics','value label'),('takeaways','title text'),('replay','prompt note'),('faq','q a')):
        if any(set(x.split())-set(i) for i in d.get(q) or []): e.append(q+' 缺字段')
    body=json.dumps({q:v for q,v in d.items() if q not in('slug','source_url','share_url','images')},ensure_ascii=False)
    for q,pt in (('长编号',r'\d{10,}'),('邮箱',r'[\w.]+@[\w.]+\.\w+'),('网址',r'https?://|www\.|\b[\w-]+\.(?:com|cn|net|shop|co)\b')):
        h=[z for z in re.findall(pt,body) if not re.fullmatch(r'(?i)(1688|alibaba|amazon|made-in-china)\.com',z)]
        if h: e.append(f'{q} {h[:3]}')
    zh=len(re.findall('[一-鿿]',body))
    if zh<1100: e.append(f'正文太短，只有 {zh} 个汉字')
    if e: print('不合格',k,slug,e)
    else: ok+=1
print(f'通过 {ok}/{n}')
