import json,re,copy,os
from bs4 import BeautifulSoup, NavigableString, Comment, Tag
W=os.path.dirname(os.path.abspath(__file__)); SRC=W+'/base_site'
PAGES=[l.strip() for l in open(W+'/pages.txt')]
INLINE={'a','span','b','strong','em','br','small','sup','sub','abbr','code','i','time','svg'}
ATTRS=['alt','aria-label','title','placeholder']
METAS={'description','og:title','og:description','og:image:alt','twitter:title','twitter:description','twitter:image:alt'}
LDKEYS={'name','description','text','headline','knowsAbout','streetAddress','value','caption'}
def norm(s): return re.sub(r'\s+',' ',s).strip()
def load(p): return BeautifulSoup(open(SRC+'/'+p,encoding='utf-8').read(),'html.parser')
def inline_only(el): return all(c.name in INLINE and inline_only(c) for c in el.find_all(True,recursive=False))
def units(root):
    for c in list(root.children):
        if isinstance(c,Comment): continue
        if isinstance(c,NavigableString):
            if c.strip(): yield c
        elif c.name in ('script','style','svg'): continue
        elif 'langsw' in c.get('class',[]) or 'tr-note' in c.get('class',[]): continue
        elif inline_only(c):
            if c.get_text().strip(): yield c
        else: yield from units(c)
def serialize(el):
    tags=[]
    def rec(e):
        out=''
        for c in e.children:
            if isinstance(c,Comment): continue
            if isinstance(c,NavigableString): out+=re.sub(r'[ \t\r\n]+',' ',str(c))
            elif c.name=='br': out+='{br}'
            else:
                tags.append(c); n=len(tags)
                out+='{%d}'%n+('' if c.name=='svg' else rec(c))+'{/%d}'%n
        return out
    return rec(el).strip(), tags
BRANDS=r'DEYE|Afore|MEGAREVO|SOLIS|Growatt|LUXPOWER|Goodwe|SMA|Victron|SOROTEC|MUST|Facebook|Instagram|TikTok|LiFePO4|Jingshi|JK|JS|EUR-Lex|Shenzhen HTT Technology Co\., Ltd\.|Huizhou Jingshi Energy Technology Co\., Ltd\.'
def translatable(s):
    t=re.sub(r'\{/?(\d+|br)\}',' ',s)
    if re.fullmatch(r'\s*(EN( IEC)? [\d\-:+ A.]+,?\s*)+',t): return False
    t=re.sub(r'\S+@\S+|\b[\w-]+\.(com|cn)\b|\bJS[A-Z]{2}\d+\b|\bHTT\w+\b|\b(EMC|EN|IEC|CE|IP\d+|RS\d+|CAN|MPPT|OEM|ODM)\b|'+BRANDS,' ',t)
    t=re.sub(r'(?<![A-Za-z])(kWh|kW|Wh|W|Ah|A|V|kg|mm|ms|h|C|S\d+P)(?![A-Za-z])',' ',t)
    return bool(re.search(r'[A-Za-z]{2,}',t))
