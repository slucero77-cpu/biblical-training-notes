# usage: python3 -I _tools/enrich_apply.py <course-folder> <data.py>   (data defines D={n:[q,...]}, H={n:"markdown"})
import re,glob,sys
folder,data=sys.argv[1],sys.argv[2]
ns={};exec(open(data).read(),ns);D,H=ns['D'],ns.get('H',{})
def block(n,lvl):
    h='#'*lvl; out=''
    if n in H: out+=f"{h} From the course handouts\n\n{H[n]}\n\n"
    if n in D: out+=f"{h} For discussion\n\n"+''.join(f"{i+1}. {q}\n" for i,q in enumerate(D[n]))+"\n"
    return out
for f in sorted(glob.glob(folder+'/lessons/*.md')):
    n=int(re.match(r'(\d+)',f.split('/')[-1]).group(1)); s=open(f,encoding='utf-8').read()
    if 'For discussion' in s or 'From the course handouts' in s: continue
    k=s.index('## So what for my faith?'); s=s[:k]+block(n,2)+s[k:]; open(f,'w',encoding='utf-8').write(s)
p=folder+'/full-study-guide.md'; s=open(p,encoding='utf-8').read()
parts=re.split(r'(?m)^(?=## Lesson \d+:)',s)
for i,pt in enumerate(parts):
    m=re.match(r'## Lesson (\d+):',pt)
    if m and 'For discussion' not in pt:
        n=int(m.group(1)); k=pt.index('### So what for my faith?'); parts[i]=pt[:k]+block(n,3)+pt[k:]
open(p,'w',encoding='utf-8').write(''.join(parts))
print('applied',len(D),'discussion,',len(H),'handouts')
