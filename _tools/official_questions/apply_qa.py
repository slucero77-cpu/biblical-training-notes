import json,re,glob,sys
repo='/tmp/btn'
C={'ot501':'ot501-old-testament','nt502':'nt502-acts-revelation','nt510':'nt510-biblical-hermeneutics','pc501':'pc501-pastoral-care-and-leadership','ot500':'ot500-exploring-old-testament','bs600':'bs600-listen-to-the-land','ot624':'ot624-job'}
QNOTE='*From the official Student Guide (BiblicalTraining.org).*'
ANOTE='*Answers checked against the lecture. Personal-reflection parts of the questions have no set answer.*'
log=[]
for k in sys.argv[1:]:
    folder=C[k]
    d=json.load(open(f'/tmp/oq/{k}.json')); A=json.load(open(f'/tmp/oq/ans_{k}.json'))
    nums=[int(l.split()[1]) for l in open(f'/tmp/oq/{k}_titles.txt')] if k=='nt510' else list(range(1,len(d)+1))
    m={n:qs for n,qs in zip(nums,d) if qs}
    fg=f'{repo}/{folder}/full-study-guide.md'; G=open(fg).read()
    for n,qs in m.items():
        ans=A[str(n)]; assert len(ans)==len(qs),(k,n)
        qb='\n'.join(f'{i+1}. {q}' for i,q in enumerate(qs))
        ab='\n'.join(f'{i+1}. {a}' for i,a in enumerate(ans))
        def fix(t,h):
            nxt=rf'(?=^{h} |^#{{1,{len(h)-1}}} |^---\s*$|\Z)'
            t,c1=re.subn(rf'(?ms)^{h} Review questions\n.*?{nxt}',lambda _:f'{h} Review questions\n\n{QNOTE}\n\n{qb}\n\n',t); assert c1==1,(k,n,'rq')
            t=re.sub(rf'(?ms)^{h} For discussion\n.*?{nxt}','',t)
            t,c2=re.subn(rf'(?ms)^{h} Answer key\n.*?{nxt}',lambda _:f'{h} Answer key\n\n{ANOTE}\n\n{ab}\n\n',t); assert c2==1,(k,n,'ak')
            return t
        lf=glob.glob(f'{repo}/{folder}/lessons/{n:02d}-*.md')[0]
        L=open(lf).read(); open(lf,'w').write(fix(L,'##'))
        sec=re.search(rf'(?ms)^## Lesson {n}:.*?(?=^## Lesson {n+1}:|^## Glossary|\Z)',G).group(0)
        G=G.replace(sec,fix(sec,'###'))
        log.append((k,n,len(qs)))
    open(fg,'w').write(G)
print(len(log))
