"""Separately expressed exact rational reconstruction of placement rows."""
from fractions import Fraction
from collections import Counter
import math

def rebuild(blocks,books):
    out=[]
    for scope in ('all','en','fi'):
      for arm,target in [('R_6_3',32.51),('K0',-.025)]:
       for selection in ('overall','corner'):
        for deleted in [None]+list(books):
         usable=[b for b in blocks if (scope=='all' or b['language']==scope) and b['book']!=deleted]
         count=Counter((b['language'],b['book']) for b in usable)
         languages=('en','fi') if scope=='all' else (scope,)
         sizes={l:len({k[1] for k in count if k[0]==l}) for l in languages}
         for law in ('allocation','equal'):
          values=[]
          for b in usable:
           if selection=='corner' and not b[arm]['corner']:continue
           weight=Fraction(1) if law=='allocation' else Fraction(1,(2 if scope=='all' else 1)*sizes[b['language']]*count[b['language'],b['book']])
           values.append((b[arm]['value'],weight))
          defined=[x for x in values if x[0] is not None];missing=sum((w for v,w in values if v is None),Fraction());total=sum((w for v,w in defined),Fraction())
          row={'scope':scope,'arm':arm,'selection':selection,'deleted':deleted,'law':law,'n':len(values),'defined':total,'missing':missing}
          if not total:row.update(q=None,band=None,inside=None,ties=Fraction())
          else:
           tally=Counter()
           for v,w in defined:tally[v]+=w
           less=sum((w for v,w in tally.items() if v<target),Fraction());ties=Fraction(tally[target])
           def quant(k):
            acc=Fraction()
            for val in sorted(tally):
             acc+=tally[val]
             if acc*40>=k*total:return val
           band=[quant(1),quant(39)]
           row.update(q=(2*less+ties)/(2*total),band=band,inside=band[0]<=target<=band[1],ties=ties,less=less,infinite=sum((w for v,w in defined if math.isinf(v)),Fraction()))
          out.append(row)
    return out

def bootstrap_rebuild(m,blocks,scope,arm,corner,deleted,law):
    from collections import defaultdict
    groups=defaultdict(list)
    for i,b in enumerate(blocks):
        if (scope=='all' or scope==b['language']) and b['book']!=deleted:groups[(b['language'],b['book'])].append(i)
    sizes=Counter(l for l,b in groups);target=32.51 if arm=='R_6_3' else -.025
    defined=[];less=[];tie=[]
    for i,b in enumerate(blocks):
        v=b[arm]['value'];valid=(b['language'],b['book']) in groups and (not corner or b[arm]['corner']) and v is not None
        defined.append(valid);less.append(valid and v<target);tie.append(valid and v==target)
    result=[]
    for draw in m:
        den=num=Fraction()
        for (l,b),ix in groups.items():
            c=sum(int(draw[i]) for i in ix if defined[i]);lo=sum(int(draw[i]) for i in ix if less[i]);eq=sum(int(draw[i]) for i in ix if tie[i]);w=Fraction(1) if law=='allocation' else Fraction(1,(2 if scope=='all' else 1)*sizes[l]*len(ix))
            den+=w*c;num+=w*Fraction(2*lo+eq,2)
        result.append(None if not den else num/den)
    return result

def rebuild_books(blocks,books):
    rows=[]
    # Build each book as its own temporary language scope, then retain placement columns.
    for book in books:
        subset=[b for b in blocks if b['book']==book]
        subset=[dict(b,language='en') for b in subset]
        z=rebuild(subset,[])
        for arm in ('R_6_3','K0'):
            for selection in ('overall','corner'):
                row=next(x for x in z if x['scope']=='en' and x['arm']==arm and x['selection']==selection and x['law']=='allocation')
                rows.append({'book':book,'arm':arm,'selection':selection,**{k:v for k,v in row.items() if k not in ('scope','arm','selection','deleted','law')}})
    return rows
