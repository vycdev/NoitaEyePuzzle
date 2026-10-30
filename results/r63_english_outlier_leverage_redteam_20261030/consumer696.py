"""Independent exact weighted placement; input rows carry preconditioned weight."""
from fractions import Fraction
import math,json

def place(rows,target):
    # (value or None, exact weight); retain infinities and exclude undefined mass
    selected=[(v,w) for v,w in rows if v is not None and w>0]
    total=sum((w for v,w in selected),Fraction())
    missing=sum((w for v,w in rows if v is None),Fraction())
    if not total:return {'q':None,'band':None,'inside':None,'defined':total,'missing':missing,'ties':Fraction()}
    selected.sort(key=lambda x:x[0])
    less=sum((w for v,w in selected if v<target),Fraction())
    ties=sum((w for v,w in selected if v==target),Fraction())
    def quantile(p):
        acc=Fraction()
        for v,w in selected:
            acc+=w
            if acc>=p*total:return v
        raise AssertionError('weight sum')
    band=[quantile(Fraction(1,40)),quantile(Fraction(39,40))]
    return {'q':(less+ties/2)/total,'band':band,'inside':band[0]<=target<=band[1], 'defined':total,'missing':missing,'ties':ties,'less':less,'infinite':sum((w for v,w in selected if math.isinf(v)),Fraction())}

def render(obj):
    def normalize(x):
        if isinstance(x,Fraction):return str(x)
        if isinstance(x,float) and math.isinf(x):return 'INF' if x>0 else '-INF'
        if isinstance(x,list):return [normalize(v) for v in x]
        if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
        return x
    return json.dumps(normalize(obj),sort_keys=True,allow_nan=False)

def allocation(rows):return [(v,Fraction(1)) for _,v in rows]
def equal_book(rows):
    from collections import Counter; counts=Counter(b for b,_ in rows)
    return [(v,Fraction(1,len(counts)*counts[b])) for b,v in rows]

def weights(blocks,scope,deleted=None,law='allocation'):
    selected=[b for b in blocks if b['book']!=deleted and (scope=='all' or b['language']==scope)]
    if not selected:return {}
    groups={}
    for b in selected:groups[(b['language'],b['book'])]=groups.get((b['language'],b['book']),0)+1
    langs={k[0] for k in groups};books={l:sum(k[0]==l for k in groups) for l in langs}
    return {b['trial']:Fraction(1) if law=='allocation' else Fraction(1,(2 if scope=='all' else 1)*books[b['language']]*groups[(b['language'],b['book'])]) for b in selected}

def validate_pairs(packets):
    by={}
    for p in packets:
        key=(p['trial'],p['id'])
        if key in by:raise ValueError('duplicate')
        if p['id'] not in ('R_6_3','K0') or p.get('control'):raise ValueError('illegal role')
        if p['key'].get('id') != p['id'] or p['key'].get('kind') != ('RAIL' if p['id']=='R_6_3' else 'K0'):raise ValueError('role/key mismatch')
        by[key]=p
    trials=sorted(set(t for t,_ in by))
    for t in trials:
        if (t,'R_6_3') not in by or (t,'K0') not in by:raise ValueError('missing arm')
        a,b=(by[t,k] for k in ('R_6_3','K0'))
        for k in ('pt','source_hash','language','book'):
            if a[k]!=b[k]:raise ValueError('source mismatch '+k)
        if a['key']['deck']!=b['key']['deck']:raise ValueError('deck mismatch')
    return trials

def report(blocks,books,weight_fn=weights,reducer=place):
    result=[]
    for scope in ('all','en','fi'):
      for arm,target in [('R_6_3',32.51),('K0',-0.025)]:
       for select in ('overall','corner'):
        for deleted in [None]+list(books):
         for law in ('allocation','equal'):
          w=weight_fn(blocks,scope,deleted,law)
          selected=[(b[arm]['value'],w[b['trial']]) for b in blocks if b['trial'] in w and (select=='overall' or b[arm]['corner'])]
          z=reducer(selected,target)
          result.append({'scope':scope,'arm':arm,'selection':select,'deleted':deleted,'law':law,'n':len(selected),**z})
    return result

def markdown(rows):
    def f(x):
        if x is None:return 'missing'
        return str(x)
    lines=['| scope | arm | selection | deleted | law | n | q | band | inside |','|---|---|---|---|---|---:|---|---|---|']
    for r in rows:lines.append('| '+' | '.join(f(r[k]) for k in ('scope','arm','selection','deleted','law','n','q','band','inside'))+' |')
    return '\n'.join(lines)+'\n'

def save_report(rows,directory,renderer=markdown):
    from pathlib import Path
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    (directory/'tables.json').write_text(render(rows)+'\n')
    (directory/'tables.md').write_text(renderer(rows))

def compare_report(left,right):
    from pathlib import Path
    return all((Path(left)/name).read_bytes()==(Path(right)/name).read_bytes() for name in ('tables.json','tables.md'))

def leverage(rows):
    groups={}
    for r in rows:
        if r['deleted'] is None:groups[(r['scope'],r['arm'],r['selection'],r['law'])]=r['q']
    output=[]
    for key,base in groups.items():
        candidates=[r for r in rows if (r['scope'],r['arm'],r['selection'],r['law'])==key and r['deleted'] is not None and r['q'] is not None and base is not None]
        if not candidates:output.append({'key':key,'maximum':None,'books':[]});continue
        maximum=max(abs(r['q']-base) for r in candidates)
        output.append({'key':key,'maximum':maximum,'books':[r['deleted'] for r in candidates if abs(r['q']-base)==maximum]})
    return output

def book_distributions(blocks,books):
    result=[]
    for book in books:
        for arm,target in (('R_6_3',32.51),('K0',-.025)):
            for selection in ('overall','corner'):
                selected=[(b[arm]['value'],Fraction(1)) for b in blocks if b['book']==book and (selection=='overall' or b[arm]['corner'])]
                result.append({'book':book,'arm':arm,'selection':selection,'n':len(selected),**place(selected,target)})
    return result
