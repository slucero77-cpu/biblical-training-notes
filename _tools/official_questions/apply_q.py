import json,re,glob,sys
repo='/tmp/btn'
C={'ot501':'ot501-old-testament','nt502':'nt502-acts-revelation','nt510':'nt510-biblical-hermeneutics','pc501':'pc501-pastoral-care-and-leadership','ot500':'ot500-exploring-old-testament','bs600':'bs600-listen-to-the-land','ot624':'ot624-job'}
NOTE='*From the official course guide (BiblicalTraining.org).*'
skip_lessons={('ot501',1)}  # already done with checked answer key
log=[]
for k,folder in C.items():
    d=json.load(open(f'/tmp/oq/{k}.json'))
    if k=='nt510':
        nums=[int(l.split()[1]) for l in open(f'/tmp/oq/{k}_titles.txt')]
    else: nums=list(range(1,len(d)+1))
    m={n:qs for n,qs in zip(nums,d) if qs}
    fg=f'{repo}/{folder}/full-study-guide.md'; G=open(fg).read()
    for n,qs in m.items():
        if (k,n) in skip_lessons: continue
        lf=glob.glob(f'{repo}/{folder}/lessons/{n:02d}-*.md')[0]
        body='\n'.join(f'{i+1}. {q}' for i,q in enumerate(qs))
        def fix(t,h):
            t2=re.sub(rf'(?s){h} Review questions\n.*?(?={h} So what for my faith\?)',lambda _:f'{h} Review questions\n\n{NOTE}\n\n{body}\n\n',t)
            assert t2!=t,(k,n,'rq')
            t3=re.sub(rf'(?s){h} Answer key\n.*?(?=\n---\n|\n#+ Lesson \d+:|\n## Glossary|\Z)','',t2)
            return t3.rstrip('\n')+'\n' if h=='##' and not t3.rstrip().endswith('---') and '---' not in t3[-400:] else t3
        L=open(lf).read(); open(lf,'w').write(fix(L,'##'))
        sec=re.search(rf'(?ms)^#+ Lesson {n}:.*?(?=^#+ Lesson {n+1}:|^#+ Glossary|\Z)',G).group(0)
        G=G.replace(sec,fix(sec,'###'))
        log.append((k,n,len(qs)))
    open(fg,'w').write(G)
print(len(log))
