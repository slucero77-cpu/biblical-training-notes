import re,sys
t=open(sys.argv[1]).read().split('\n')
cur=None;res=[];pending=False
for i,ln in enumerate(t):
    s=ln.strip()
    if re.fullmatch(r'\d{1,2}',s) and not ln.startswith('   '*6):
        # title = next non-empty lines (up to 2)
        j=i+1;tt=[]
        while j<len(t) and len(tt)<2:
            if t[j].strip():
                if re.match(r'^\s*(I\.|1\.)',t[j]): break
                tt.append(t[j].strip())
            elif tt: break
            j+=1
        cur=s+' '+' '.join(tt)
    if re.fullmatch(r'(?i)(reflection )?questions',s):
        res.append(cur)
for k,r in enumerate(res): print(k+1,r)
