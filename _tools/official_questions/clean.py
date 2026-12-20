import json,re,sys
d=json.load(open(sys.argv[1]))
for qs in d:
    if not qs: continue
    q=qs[-1]; i=q.rfind('?')
    if i!=-1 and i<len(q)-1:
        rest=q[i+1:].strip()
        if rest and '.' not in rest and len(rest)<90: qs[-1]=q[:i+1]
    for k,q in enumerate(qs):
        q=re.sub(r'\s+',' ',q).strip()
        q=re.sub(r'\s+\?','?',q)
        qs[k]=q
json.dump(d,open(sys.argv[1],'w'),indent=0,ensure_ascii=False)
