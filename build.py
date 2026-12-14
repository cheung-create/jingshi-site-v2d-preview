import sys,os,shutil,html,posixpath
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'common.py'),encoding='utf-8').read())
OUT=W+'/site_out'; BASE='https://touchigh.github.io/jingshi/'
# order as requested: code(folder), hreflang, label, button, og locale
LANGS=[('zh-cn','zh-CN','简体中文','简','zh_CN'),('','en','English','EN','en_US'),('zh-tw','zh-TW','繁體中文','繁','zh_TW'),('ja','ja','日本語','JA','ja_JP'),('ko','ko','한국어','KO','ko_KR'),('th','th','ไทย','TH','th_TH'),('vi','vi','Tiếng Việt','VI','vi_VN'),('id','id','Bahasa Indonesia','ID','id_ID'),('ms','ms','Bahasa Melayu','MS','ms_MY'),('hi','hi','हिन्दी','HI','hi_IN'),('fil','tl','Filipino','FIL','fil_PH'),('es','es','Español','ES','es_ES'),('fr','fr','Français','FR','fr_FR'),('de','de','Deutsch','DE','de_DE'),('pt','pt','Português','PT','pt_BR'),('ar','ar','العربية','AR','ar_AR'),('ru','ru','Русский','RU','ru_RU')]
OLD={'','id','fil'}
NEW=[l for l in LANGS if l[0] not in OLD]
def pdir(p): return posixpath.dirname(p)            # '' or 'a/b'
def url(code,d): return BASE+(code+'/' if code else '')+(d+'/' if d else '')
def rel(fromdir,todir): 
    r=posixpath.relpath(todir or '.',fromdir or '.'); return './' if r=='.' else r+'/'
def menu(code,d):
    here=posixpath.join(code,d) if code else d
    out=''
    for c,h,label,_,_ in LANGS:
        href=rel(here,posixpath.join(c,d) if c else d)
        cur=' aria-current="true"' if c==code else ''
        out+=f'<li><a{cur} href="{href}" hreflang="{h}" lang="{h}">{label}</a></li>'
    return '<ul>'+out+'</ul>'
def alts(d,attr_sorted=False):
    return [(h,url(c,d)) for c,h,*_ in LANGS]+[('x-default',url('',d))]
CSS='''
/* 17-language switcher */
.langsw ul{max-height:min(70vh,520px);overflow-y:auto;overscroll-behavior:contain}
.langsw li a{padding-top:7px;padding-bottom:7px;white-space:nowrap}
html:lang(zh-CN) body{font-family:Archivo,"PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif}
html:lang(zh-TW) body{font-family:Archivo,"PingFang TC","Microsoft JhengHei","Noto Sans TC",sans-serif}
html:lang(ja) body{font-family:Archivo,"Hiragino Sans","Yu Gothic UI",Meiryo,"Noto Sans JP",sans-serif}
html:lang(ko) body{font-family:Archivo,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
html:lang(th) body{font-family:Archivo,Thonburi,"Leelawadee UI","Noto Sans Thai",sans-serif}
html:lang(hi) body{font-family:Archivo,"Kohinoor Devanagari","Nirmala UI","Noto Sans Devanagari",sans-serif}
html:lang(ru) body{font-family:"Helvetica Neue",Arial,"Noto Sans",sans-serif}
html:lang(ar) body{font-family:"Geeza Pro","Segoe UI",Tahoma,"Noto Sans Arabic",Arial,sans-serif}
html:lang(th) h1,html:lang(th) h2,html:lang(hi) h1,html:lang(hi) h2,html:lang(vi) h1,html:lang(vi) h2{line-height:1.3}
html:lang(de) h1,html:lang(de) h2,html:lang(de) h3,html:lang(ru) h1,html:lang(ru) h2,html:lang(ru) h3{hyphens:auto;overflow-wrap:anywhere}
html:lang(de) p,html:lang(de) li,html:lang(de) figcaption{hyphens:auto}
html[dir=rtl] .skip:not(:focus){left:auto;right:-999px}
html[dir=rtl] .skip:focus{left:auto;right:16px}
html:lang(zh-CN) h1,html:lang(zh-CN) h2,html:lang(zh-TW) h1,html:lang(zh-TW) h2,html:lang(ja) h1,html:lang(ja) h2,html:lang(ko) h1,html:lang(ko) h2{line-height:1.25;text-wrap:balance}
html:lang(ar) h1,html:lang(ar) h2,html:lang(ar) main h2{line-height:1.35!important}
html[dir=rtl] *{letter-spacing:0!important}
html[dir=rtl] .tbl th,html[dir=rtl] .tbl td,html[dir=rtl] .tbl caption{text-align:right}
html[dir=rtl] .plate td:last-child{text-align:left}
html[dir=rtl] .tr-note a{margin-left:0;margin-right:4px}
'''
def add_css(s): 
    assert '</style>' in s
    i=s.rfind('</style>'); return s[:i]+CSS+s[i:]
TOK=r'[+≤<]?[A-Za-z0-9°][A-Za-z0-9.,/+×–\-°%@_’\']*'
ISO=re.compile(TOK+r'(?: (?:[×–\-/+≤<] ?)?'+TOK+r')*')
def isolate(t):
    def f(m):
        x=m.group(0); core=x.rstrip('.,'); return '⁦'+core+'⁩'+x[len(core):]
    return ISO.sub(f,t)

def fill(el,translated,tags):
    """rebuild element content from a placeholder string"""
    el.clear(); stack=[el]
    for tok in re.split(r'(\{/?(?:\d+|br)\})',translated):
        if not tok: continue
        m=re.fullmatch(r'\{(/?)(\d+|br)\}',tok)
        if not m: stack[-1].append(NavigableString(tok)); continue
        close,n=m.groups()
        if n=='br': stack[-1].append(BeautifulSoup('<br/>','html.parser').br); continue
        orig=tags[int(n)-1]
        if close: stack.pop(); continue
        if orig.name=='svg': new=copy.copy(orig)
        else:
            new=copy.copy(orig); new.clear()
        stack[-1].append(new); stack.append(new)
    assert len(stack)==1

def build_page(code,hl,short,ogloc,T,p,missing):
    d=pdir(p); s=load(p)
    def tr(x):
        k=norm(x)
        if k in T: return T[k]
        if translatable(k) and re.search('[A-Za-z]',k): missing.add(k)
        return None
    def keep_ws(orig,new):
        lead=orig[:len(orig)-len(orig.lstrip())]; tail=orig[len(orig.rstrip()):]
        return (' ' if lead else '')+new+(' ' if tail else '')
    # text units (collect first: the tree is modified afterwards)
    for u in list(units(s.body)):
        if isinstance(u,Tag):
            ser,tags=serialize(u); n=tr(ser)
            if n is not None: fill(u,n,[copy.copy(t) for t in tags])
        else:
            n=tr(str(u))
            if n is not None: u.replace_with(NavigableString(keep_ws(str(u),n)))
    n=tr(s.title.string)
    if n: s.title.string=n
    for t in s.find_all(True):
        if 'langsw' in t.get('class',[]) or t.find_parent(class_='langsw'): continue
        for a in ATTRS:
            if t.get(a):
                n=tr(t[a])
                if n: t[a]=re.sub(r'\{/?(\d+|br)\}','',n)
        if t.name=='meta' and (t.get('name') or t.get('property')) in METAS:
            n=tr(t['content'])
            if n: t['content']=n
    # JSON-LD
    def ld(o,k=None):
        if isinstance(o,dict):
            if o.get('@type') in ('Organization','WebSite'):
                r={a:(ld(b,a) if a in ('description','knowsAbout','address') else b) for a,b in o.items()}
                if o['@type']=='WebSite': r['inLanguage']=hl
                return r
            r={a:ld(b,a) for a,b in o.items()}
            if o.get('@type') in ('WebPage','AboutPage','FAQPage','Article','TechArticle','CollectionPage','ContactPage','HowTo'): r['inLanguage']=hl
            return r
        if isinstance(o,list): return [ld(b,k) for b in o]
        if isinstance(o,str):
            if o.startswith(BASE) and not o.startswith(BASE+'assets/') and not re.search(r'#(org|site)$',o):
                return BASE+code+'/'+o[len(BASE):]
            if k in LDKEYS:
                n=tr(o)
                if n: return re.sub(r'\{/?(\d+|br)\}','',n)
        return o
    for sc in s.find_all('script',type='application/ld+json'):
        sc.string=json.dumps(ld(json.loads(sc.string)),ensure_ascii=False).replace('</','<\\/')
    # relative links: pages stay inside the language folder, shared files move one level up
    for t in s.find_all(True):
        if 'langsw' in t.get('class',[]) or t.find_parent(class_='langsw'): continue
        for a in ('href','src'):
            v=t.get(a)
            if not v or re.match(r'([a-z]+:|//|#|/)',v): continue
            target=posixpath.normpath(posixpath.join(d or '.',v.split('#')[0].split('?')[0] or '.'))
            if target.startswith('assets/') or re.search(r'\.(png|jpg|svg|webp|ico|xml|txt|pdf|css|js)$',target): t[a]='../'+v
    # head
    s.html['lang']=hl
    for x in s.body.find_all(string=re.compile(r'Hello Jingshi Energy,')):
        x.parent['lang']='en'; x.parent['dir']='ltr'
    if code=='ar':
        s.html['dir']='rtl'
        for x in list(s.body.find_all(string=True)):
            if isinstance(x,Comment) or x.parent.name in ('script','style') or x.find_parent('svg'): continue
            if re.search(r'[A-Za-z0-9]',x) and not x.find_parent(attrs={'dir':'ltr'}): x.replace_with(NavigableString(isolate(str(x))))
    s.find('link',rel='canonical')['href']=url(code,d)
    olds=s.find_all('link',rel='alternate',hreflang=True)
    anchor=olds[0]
    for h,u in alts(d):
        anchor.insert_before(s.new_tag('link',rel='alternate',hreflang=h,href=u))
    for o in olds: o.decompose()
    og=s.find('meta',property='og:url'); og['content']=url(code,d)
    for o in s.find_all('meta',property='og:locale:alternate'): o.decompose()
    loc=s.find('meta',property='og:locale'); loc['content']=ogloc
    for c,h,l,b,o in reversed(LANGS):
        if c!=code: loc.insert_after(s.new_tag('meta',attrs={'property':'og:locale:alternate','content':o}))
    # switcher
    sw=s.find('details',class_='langsw')
    label=[x for x in LANGS if x[0]==code][0][2]
    sw.summary['aria-label']=f"{T.get('Language','Language')}: {label}"
    sw.summary.span.string=short
    sw.ul.replace_with(BeautifulSoup(menu(code,d),'html.parser'))
    # translation note
    note=T['This translation is for your convenience. Quotes, specifications and binding terms are answered in English or Chinese; where they differ, the English page prevails.']
    link=T['Read the English page']
    enh=rel(posixpath.join(code,d) if d else code,d)
    frag=BeautifulSoup(f'<div class="wrap"><p class="tr-note" lang="{hl}">{html.escape(note,quote=False)} <a href="{enh}" hreflang="en" lang="en">{html.escape(link,quote=False)}</a></p></div>','html.parser')
    s.main.insert(0,frag)
    return add_css(str(s))

def patch_existing(code,p):
    d=pdir(p); f=(code+'/' if code else '')+p
    s=open(SRC+'/'+f,encoding='utf-8').read()
    s,n=re.subn(r'(<details class="langsw">.*?)<ul>.*?</ul>',lambda m:m.group(1)+menu(code,d),s,count=1,flags=re.S); assert n==1,f
    tags=list(re.finditer(r'<link[^>]*rel="alternate"[^>]*hreflang=[^>]*>\n?|<link[^>]*hreflang=[^>]*rel="alternate"[^>]*>\n?',s))
    assert len(tags)==4,(f,len(tags))
    new=''.join(f'<link rel="alternate" hreflang="{h}" href="{u}">\n' for h,u in alts(d))
    for i,m in reversed(list(enumerate(tags))): s=s[:m.start()]+(new if i==0 else '')+s[m.end():]
    return add_css(s)

def sitemap():
    s=open(SRC+'/sitemap.xml',encoding='utf-8').read()
    head=s[:s.index('<url>')]; urls=re.findall(r'<url>.*?</url>',s,re.S)
    out=[]
    def retag(u,loc,d):
        u=re.sub(r'<loc>[^<]*</loc>',f'<loc>{loc}</loc>',u,count=1)
        links=''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{x}"/>' for h,x in alts(d))
        u=re.sub(r'(?:<xhtml:link[^>]*/>)+',lambda m:links,u,count=1); return u
    for u in urls:
        loc=re.search(r'<loc>([^<]*)</loc>',u).group(1); path=loc[len(BASE):]
        code=''
        if path.split('/')[0] in ('id','fil'): code=path.split('/')[0]; path=path[len(code)+1:]
        d=path.rstrip('/')
        out.append(retag(u,loc,d))
        if code=='': out+= [retag(u,url(c,d),d) for c,*_ in NEW]
    return head+'\n'.join('  '+u for u in out)+'\n</urlset>\n', len(out)

if __name__=='__main__':
    only=sys.argv[1:] 
    shutil.rmtree(OUT,ignore_errors=True); shutil.copytree(SRC,OUT)
    for code,hl,label,short,ogloc in NEW:
        if only and code not in only: continue
        T={}
        src=json.load(open(W+'/source.json'))
        for i in range(1,6):
            for k,v in json.load(open(f'{W}/translations/{code}_{i}.json',encoding='utf-8')).items(): T[src[k]]=v
        missing=set()
        for k in list(T):
            if k.startswith('Hello Jingshi Energy,'): T[k]=k   # WhatsApp/email template stays English, as on id/fil
        for p in PAGES:
            f=f'{OUT}/{code}/{p}'; os.makedirs(os.path.dirname(f),exist_ok=True)
            open(f,'w',encoding='utf-8').write(build_page(code,hl,short,ogloc,T,p,missing))
        print(code,'pages',len(PAGES),'missing',len(missing),list(missing)[:5])
    for code in ('','id','fil'):
        for p in PAGES:
            open(f'{OUT}/{code+"/" if code else ""}{p}','w',encoding='utf-8').write(patch_existing(code,p))
    sm,n=sitemap(); open(OUT+'/sitemap.xml','w',encoding='utf-8').write(sm)
    l=open(OUT+'/llms.txt',encoding='utf-8').read().rstrip('\n')
    l=re.sub(r'\n## Languages\n.*?(?=\n## |\Z)','',l,flags=re.S)
    l+='\n\n## Languages\nThe site is available in 17 languages; English is the reference version.\n'+''.join(f'- [{lab}]({url(c,"")}): {h}\n' for c,h,lab,*_ in LANGS)
    l=re.sub(r'Pages are available in English.*?(?=Translations are)','Pages are available in 17 languages, listed under Languages. ',l)
    open(OUT+'/llms.txt','w',encoding='utf-8').write(l)
    print('sitemap urls',n)
