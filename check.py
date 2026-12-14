import os,re,json,glob,posixpath,collections
from bs4 import BeautifulSoup,Comment
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build.py'),encoding='utf-8').read().split("if __name__")[0])
errs=collections.defaultdict(list); pages={}
for f in glob.glob(OUT+'/**/index.html',recursive=True):
    r=os.path.relpath(f,OUT); pages[r]=BeautifulSoup(open(f,encoding='utf-8').read(),'html.parser')
print('pages',len(pages))
ids={r:{t['id'] for t in s.find_all(id=True)} for r,s in pages.items()}
def to_file(u):
    p=u[len(BASE):]; return posixpath.join(p,'index.html') if (p=='' or p.endswith('/')) else p
def tagsig(s):
    return collections.Counter(t.name for t in s.body.find_all(True) if not t.find_parent(class_='langsw') and not t.find_parent(class_='tr-note') and 'tr-note' not in t.get('class',[]) and t.name!='script' and not (t.name=='div' and t.find(class_='tr-note',recursive=False)))
for r,s in pages.items():
    d=posixpath.dirname(r)
    for t in s.find_all(True):
        for a in ('href','src'):
            v=t.get(a)
            if not v or re.match(r'([a-z]+:|//)',v): continue
            path,_,frag=v.partition('#'); path=path.split('?')[0]
            tgt=posixpath.normpath(posixpath.join(d or '.',path)) if path else r
            if path and (path.endswith('/') or path in ('.','..')): tgt=posixpath.normpath(posixpath.join(tgt,'index.html'))
            if not os.path.isfile(OUT+'/'+tgt): errs['link'].append((r,v))
            elif frag and tgt in ids and frag not in ids[tgt]: errs['anchor'].append((r,v))
    can=s.find('link',rel='canonical')['href']
    if to_file(can)!=r: errs['canonical'].append(r)
    al={l['hreflang']:l['href'] for l in s.find_all('link',rel='alternate',hreflang=True)}
    if len(al)!=18: errs['hreflang-count'].append((r,len(al)))
    for h,u in al.items():
        o=pages.get(to_file(u))
        if o is None: errs['hreflang-target'].append((r,u)); continue
        if can not in [l['href'] for l in o.find_all('link',rel='alternate',hreflang=True)]: errs['hreflang-return'].append((r,u))
    if len(s.select('details.langsw li a'))!=17 or len(s.select('details.langsw a[aria-current]'))!=1: errs['menu'].append(r)
    for sc in s.find_all('script',type='application/ld+json'):
        try: json.loads(sc.string)
        except Exception as e: errs['ld'].append((r,str(e)))
    txt=s.body.get_text()
    if re.search(r'\{/?(\d+|br)\}',str(s.body)+str(s.head.title)): errs['placeholder'].append(r)
    seg=r.split('/')[0]
    if seg in [c for c,*_ in NEW]:
        base=pages[r[len(seg)+1:]]
        a,b=tagsig(base),tagsig(s)
        if a!=b: errs['structure'].append((r,dict(a-b),dict(b-a)))
        nums=lambda x: collections.Counter(re.findall(r'\b(?:JS[A-Z]{2}\d+|HTT\w+)\b',x.body.get_text()))
        if nums(base)!=nums(s): errs['codes'].append(r)
for k,v in errs.items(): print(k,len(v),v[:4])
print('errors',sum(map(len,errs.values())))
sm=open(OUT+'/sitemap.xml').read()
import xml.dom.minidom; xml.dom.minidom.parseString(sm)
print('sitemap ok', sm.count('<url>'), all(os.path.isfile(OUT+'/'+to_file(u)) for u in re.findall(r'<loc>([^<]*/)</loc>',sm) if 'image:' not in u))
for code in ('','id','fil'):
    for p in PAGES:
        f=(code+'/' if code else '')+p
        strip=lambda t: re.sub(r'<ul><li><a[^<]*hreflang.*?</ul>|<link[^>]*hreflang[^>]*>\n?|\n/\* 17-language.*?(?=</style>)','',t,flags=re.S)
        a=strip(open(SRC+'/'+f).read()); b=strip(open(OUT+'/'+f).read())
        if a!=b: print('old page changed beyond menu:',f); break
