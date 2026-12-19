import re, sys, pathlib
src = pathlib.Path(sys.argv[1]).read_text()
out = pathlib.Path(sys.argv[2]); import json; cfg=json.load(open(sys.argv[3])); course = out/cfg["folder"]; (course/"lessons").mkdir(parents=True, exist_ok=True)
parts = re.split(r'(?m)^(?=## )', src)
head = parts[0]; sections = parts[1:]
roadmap = [s for s in sections if s.startswith("## Course roadmap")][0]
lessons = [s for s in sections if s.startswith("## Lesson ")]
gloss = [s for s in sections if s.startswith("## Glossary")][0]
def slug(t): return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-')
files=[]
for s in lessons:
    m = re.match(r'## Lesson (\d+): (.+)', s); n=int(m.group(1)); title=m.group(2).strip()
    fn=f"{n:02d}-{slug(title)}.md"; files.append((n,title,fn))
for i,(s,(n,title,fn)) in enumerate(zip(lessons,files)):
    body = s.replace(f"## Lesson {n}:", f"# Lesson {n}:",1).replace("\n### ","\n## ")
    nav=[]
    if i>0: nav.append(f"[← Lesson {files[i-1][0]}]({files[i-1][2]})")
    nav.append("[Course home](../README.md)")
    if i<len(files)-1: nav.append(f"[Lesson {files[i+1][0]} →]({files[i+1][2]})")
    navl=" · ".join(nav)
    (course/"lessons"/fn).write_text(f"{navl}\n\n{body.rstrip()}\n\n---\n\n{navl}\n")
# one-liners from roadmap table
lines={}
for row in roadmap.splitlines():
    m=re.match(r'\|\s*(\d+)\s*\|.*\|\s*(.+?)\s*\|\s*$',row)
    if m: lines[int(m.group(1))]=m.group(2)
units=[tuple(u) for u in cfg["units"]]
intro = re.sub(r'^# .*\n','',head).strip()
for a,b in cfg.get('replace',[]): intro=intro.replace(a,b)
src2=src
for a,b in cfg.get('replace',[]): src2=src2.replace(a,b)
rd=[f"# {cfg['title']} — Study Guide","",intro,"","Each lesson has a big idea, outline, key terms, Scripture references, review questions, a short \"So what for my faith?\" application and an answer key.","","- [Glossary](glossary.md)","- [Whole guide on one page](full-study-guide.md) (good for printing or searching)",""]
for a,b,name in units:
    rd += [f"## {name}",""]
    for n,title,fn in files:
        if a<=n<=b: rd.append(f"{n}. [{title}](lessons/{fn}) — {lines.get(n,'')}")
    rd.append("")
(course/"README.md").write_text("\n".join(rd))
(course/"glossary.md").write_text("[Course home](README.md)\n\n"+gloss.replace("## Glossary","# Glossary",1))
(course/"full-study-guide.md").write_text(src2)
print(len(files), "lessons")
