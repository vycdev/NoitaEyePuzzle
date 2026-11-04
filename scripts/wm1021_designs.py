"""Finite positional permutations, with emission and aligned end processing."""
from wm1021_common import *

def menu():
    rows=[dict(id='REV',family='REV',kind='reverse')]
    rows += [dict(id=f'COL{w}_{o}',family='COL',kind='column',width=w,order=o)
             for w in [3,5,7]for o in ['forward','reverse']]
    rows += [dict(id=f'RAIL{r}',family='RAIL',kind='rail',rails=r)for r in range(2,6)]
    rows += [dict(id=f'BLK{n}_{o}',family='BLK',kind='block',size=n,order=o)
             for n in [4,8]for o in ['reverse','pair_swap']]
    rows += [dict(id=f'IL_{o}',family='IL',kind='interleave',order=o)for o in ['left','right']]
    rows += [dict(id='ENDKEY_emit',family='ENDKEY',kind='reverse',wire='emission'),
             dict(id='ENDKEY_aligned',family='ENDKEY',kind='reverse',wire='aligned')]
    return rows

def permutation(n,s):
    k=s['kind']
    if k=='reverse':p=list(reversed(range(n)))
    elif k=='column':
        w=s['width'];cols=list(range(w))
        if s['order']=='reverse':cols.reverse()
        p=[i for c in cols for i in range(c,n,w)]
    elif k=='rail':
        r=s['rails'];period=2*r-2
        p=sorted(range(n),key=lambda i:(min(i%period,period-i%period),i))
    elif k=='block':
        bs=[list(range(i,min(i+s['size'],n)))for i in range(0,n,s['size'])]
        if s['order']=='reverse':p=[i for b in bs for i in reversed(b)]
        else:
            p=[]
            for j in range(0,len(bs),2):
                p+=sum(bs[j:j+2][::-1],[])
    elif k=='interleave':
        h=(n+1)//2;x=list(range(h));y=list(range(h,n))
        if s['order']=='right':x,y=y,x
        p=[a for pair in itertools.zip_longest(x,y)for a in pair if a is not None]
    else:raise ValueError(k)
    assert sorted(p)==list(range(n));return p
def transform(row,s):return [row[i]for i in permutation(len(row),s)]
def invert(row,s):
    out=[None]*len(row)
    for t,p in enumerate(permutation(len(row),s)):out[p]=row[t]
    return out
def cipher_to_emission(ct,s):return [list(reversed(r))for r in ct]if s.get('wire')=='aligned'else [r[:]for r in ct]
def cipher_from_emission(ct,s):return cipher_to_emission(ct,s)
def known(original,shape,s):
    out=[]
    for row,n in zip(original,shape):
        cr=transform([a if i<n else -1 for i,a in enumerate(row)],s)
        while cr and cr[-1]<0:cr.pop()
        out.append(cr)
    return out

def main():
    clock('stage1_design_freeze_before')
    designs=menu();cells=[]
    for s in designs:
        for c in ['A4_188_e1','RELATION','LDS151','ANNEAL151','B2']:
            category=('DIFFERENT_CIPHER'if s.get('wire')=='aligned'else
                      'TRANSPARENT'if c=='B2'else
                      'LANGUAGE_BLIND'if c in ['LDS151','ANNEAL151']else'CRIB_SCATTERED')
            cells.append(dict(design=s['id'],consumer=c,class_=category,
                physical_set='same'if s.get('wire')!='aligned'else'reverse ciphertext before base cipher',
                adaptation='invert complete plaintext; transport original-position crib by pi; aligned mode also reverses ciphertext'))
    write(R/'DESIGNS1021.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
          framing=read(R/'PINS1021.json')['c0'],designs=designs,cells=cells,lengths=L,
          order_convention='T(p)[t]=p[pi[t]]; inverse restores original positions; no padding; ragged blocks retained',
          ENDKEY='emit: encipher original end to beginning, store emission order (=REV). aligned: store each emission in its original source slot (=R E R). No extra end-derived key function is silently added.',
          conditional_copy_law='18 isomorphs imply no unconditional plaintext copies. Equal copied plaintext is a separate test source prior.',
          selected_pilots=['REV','COL3_forward','RAIL2','BLK4_reverse'],
          primary_cap=60,secondary_cap=60,whole_body_cap=120,
          pilot_rule='At least2/4 owner-rule successes; all4wrong-parameter and4null calls exhaustive EMPTY; cap unresolved',
          gate_rule='At most one arm, separate frozen4freshplants+8nulls, >=3/4 at98%+1011certificate, exact reencryption',
          finite_rule='12 complete key-set comparisons for each of5consumer arms; 3 design fault types caught for every arm',
          natural_rate_rule='200 disjoint-book pairs total:100 per alphabet. Exact required original-position equalities; also common24-prefix conditioned comparison. Any implausibility is conditional on this declared source law, never universal.'))
    write(R/'STAGE0.json',dict(pins=sha(R/'PINS1021.json'),freshness=sha(R/'FRESHNESS1021.json'),
          reservation=sha(R/'RESERVATIONS1021.json')if(R/'RESERVATIONS1021.json').exists()else'pending source reservation',
          sources_complete=(R/'SOURCES1021.json').exists(),before_plants=True))
    clock('stage1_design_freeze_checkpoint',families=6,parameters=len(designs),cells=len(cells))
if __name__=='__main__':main()
