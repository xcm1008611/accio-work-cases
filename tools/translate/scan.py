# 找出译文里残留的英文专名（按出现的篇数从少到多），供人工判断
import json,glob,re,collections,sys
src=sys.argv[1] if len(sys.argv)>1 else 'out/*.json'
W=collections.defaultdict(set)
for f in glob.glob(src):
    d=json.load(open(f)); s=d['slug']
    body=json.dumps({k:v for k,v in d.items() if k not in('slug','source_url','share_url')},ensure_ascii=False)
    body=re.sub(r'"src": "[^"]*"','',body); body=re.sub(r'"(\w+)":','',body)
    for w in re.findall(r"[A-Za-z][A-Za-z0-9&'\-]*(?: [A-Z][A-Za-z0-9&'\-]*)*",body):
        if re.match(r'[A-Z]',w) and len(w)>2: W[w].add(s)
for w,s in sorted(W.items(),key=lambda x:(len(x[1]),x[0])):
    if len(s)<=3: print(w,'|',','.join(x[:38] for x in s))
