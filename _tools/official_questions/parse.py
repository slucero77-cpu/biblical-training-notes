import re,sys,json
# usage: parse.py guide.txt course_title_footer
t=open(sys.argv[1]).read().split('\n')
foot=re.compile(r'^\s*(\d+\s+)?('+sys.argv[2]+r')\s*(\d+)?\s*$|^\s*Lesson \d+\.\s.*\s\d+\s*$|^\s*\d+\s*$')
out=[];cur=None;inq=False;item=None
for ln in t:
    s=ln.strip()
    if re.fullmatch(r'(?i)(reflection )?questions',s):
        if item and cur is not None: cur.append(item)
        cur=[];out.append(cur);inq=True;item=None;continue
    if not inq: continue
    if re.fullmatch(r'\d{1,2}',s):
        if item: cur.append(item); item=None
        inq=False; continue
    if foot.match(ln) or not s or re.match(r'^\s*\S.*\S\s{3,}\d{1,3}\s*$',ln) or re.match(r'^\s*\d{1,3}\s{3,}\S',ln) or s.startswith('\ufeff'): 
        continue
    if len(ln)-len(ln.lstrip())>10: continue
    m=re.match(r'^(\d+)\.\s+(.*)',s)
    if m:
        if item: cur.append(item)
        item=m.group(2)
    elif item is not None and 2<=len(ln)-len(ln.lstrip())<=10:
        item+=' '+s
    else:
        # non-indented text = end of question block (next lesson content)
        if item: cur.append(item); item=None
        inq=False
if item and cur is not None: cur.append(item)
json.dump(out,open(sys.argv[3],'w'),indent=0,ensure_ascii=False)
print(len(out),[len(x) for x in out])
