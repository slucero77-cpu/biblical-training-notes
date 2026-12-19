import sys
tpl,css,out=sys.argv[1:4]
t=open(tpl,encoding='utf-8').read();c=open(css,encoding='utf-8').read()
open(out,'w',encoding='utf-8').write(t.replace('/*SERMON_CSS*/',c,1))
