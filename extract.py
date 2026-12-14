import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'common.py'),encoding='utf-8').read())
S={}; skipped=set()
def add(s):
    s=norm(s)
    if not s or not re.search('[A-Za-z]',s): return
    if translatable(s): S.setdefault(s,len(S))
    else: skipped.add(s)
def ld(o,k=None):
    if isinstance(o,dict):
        for a,b in o.items(): ld(b,a)
    elif isinstance(o,list):
        for b in o: ld(b,k)
    elif isinstance(o,str) and k in LDKEYS: add(o)
for p in PAGES:
    s=load(p); add(s.title.string)
    for u in units(s.body): add(serialize(u)[0] if isinstance(u,Tag) else str(u))
    for t in s.find_all(True):
        if t.find_parent(class_='langsw') or 'langsw' in t.get('class',[]): continue
        for a in ATTRS:
            if t.get(a): add(t[a])
        if t.name=='meta' and (t.get('name') or t.get('property')) in METAS: add(t['content'])
    for sc in s.find_all('script',type='application/ld+json'): ld(json.loads(sc.string))
n=load('about/index.html')
idn=BeautifulSoup(open(SRC+'/id/about/index.html').read(),'html.parser').find(class_='tr-note')
add('This translation is for your convenience. Quotes, specifications and binding terms are answered in English or Chinese; where they differ, the English page prevails.')
add('Read the English page'); add('Language')
src={str(i):s for s,i in S.items()}
json.dump(src,open(W+'/source.json','w'),ensure_ascii=False,indent=0)
# chunks
chunks=[[]];size=0
for k,v in src.items():
    if size>14000: chunks.append([]);size=0
    chunks[-1].append(k);size+=len(v)
for i,c in enumerate(chunks):
    json.dump({k:src[k] for k in c},open(W+'/source_%d.json'%(i+1),'w'),ensure_ascii=False,indent=0)
print(len(src),sum(map(len,src.values())),len(chunks))
print('SKIPPED',len(skipped),sorted(x for x in skipped if re.search('[a-z]{4}',x))[:60])
print(idn)
