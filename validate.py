import json,re,sys,collections
import os; W=os.path.dirname(os.path.abspath(__file__)); code=sys.argv[1]
src=json.load(open(W+'/source.json')); out={}; bad=[]
for i in range(1,6):
    try: out.update(json.load(open(f'{W}/translations/{code}_{i}.json',encoding='utf-8')))
    except Exception as e: bad.append(f'chunk {i}: {e}')
def ph(s): return collections.Counter(re.findall(r'\{/?(?:\d+|br)\}',s))
def nested(s):
    st=[]
    for close,n in re.findall(r'\{(/?)(\d+)\}',s):
        if not close: st.append(n)
        elif not st or st.pop()!=n: return False
    return not st
CODES=r'JS[A-Z]{2}\d*|HTT\w+|LiFePO4|DEYE|Growatt|MEGAREVO|LUXPOWER|Victron|\+86[\d ]+\d|[\w.]+@[\w.]+\w'
MONTH=r'January|February|March|April|May|June|July|August|September|October|November|December'
for k,s in src.items():
    t=out.get(k)
    if not isinstance(t,str) or not t.strip(): bad.append(f'{k}: missing'); continue
    if ph(s)!=ph(t): bad.append(f'{k}: placeholders differ: {dict(ph(s))} vs {dict(ph(t))}')
    elif not nested(t): bad.append(f'{k}: bad nesting')
    for c in set(re.findall(CODES,s)):
        if c not in t: bad.append(f'{k}: lost token {c!r}')
    strip=lambda x: re.sub(r'\{/?(\d+|br)\}',' ',x)
    nums=lambda x: collections.Counter(re.findall(r'\d+(?:[.,]\d+)*',strip(x)))
    a,b=nums(s),nums(t)
    lost=a-b
    if re.search(MONTH,s): lost.pop('17',None) if '17' in t else None
    if lost: bad.append(f'{k}: numbers missing {list(lost)} | {s[:80]!r}')
    if len(s)>40 and t==s: bad.append(f'{k}: untranslated {s[:60]!r}')
for k in out:
    if k not in src: bad.append(f'{k}: extra id')
print('OK' if not bad else '\n'.join(bad[:80])+f'\n{len(bad)} problems')
