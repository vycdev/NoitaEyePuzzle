"""Rebuild comparisons from published sequences, reduce GF(2) equations directly."""
import json
from itertools import combinations
from replay import OUT,SRC
from clock_check import A,B,inconsistent,relations

def eliminate(events):
    # Equate every occurrence to the first of its unordered type.
    basis={}
    first={}
    for n,j,x,y in events:
        k=frozenset([x,y])
        term=(2<<j) | (x>y)
        row=term^first.setdefault(k,term)
        while row>1:
            p=row.bit_length()
            if p not in basis:
                basis[p]=row
                break
            row^=basis[p]
        if row==1: return True
    return False


def verify(chain,rows):
    if not chain: return
    parity=0
    for i,j,d,u,v in chain:
        assert i==u[1] and j==v[1] and u[2:]==(v[2:][::-1] if d else v[2:])
        for n,t,a,b in (u,v):
            assert rows[n][t:t+2]==[a,b]
        parity^=(2<<i)^(2<<j)^d
    assert parity==1


def main():
    published={k.replace('-',''):v for k,v in json.loads((SRC/'seq.json').read_text()).items()}
    report=json.loads((OUT/'clock.json').read_text())
    summary={}
    for o,r in report.items():
        w=published['east3']
        s=w[104:130]
        t=w[:104]+w[130:]
        i=o.index('5')*26
        rows=dict(published,east3=t[:i]+s+t[i:])
        events=[(n,j,v[j],v[j+1]) for n,v in rows.items() for j in range(len(v)-1)]
        for scope in ('A','B','union','incident','all'):
            for mode in ('shortest','without_self'):
                verify(r[scope][mode],rows)
        for u,ids in zip(r['external_reverses'],r['physical_replay']):
            for (n,j,x,y),(p,q) in zip(u[3:],ids):
                assert [published[n][p],published[n][q]]==rows[n][j:j+2]==[x,y]
        triple={}
        for g,names in [('A',A),('B',B)]:
            triple[g]=[(u,v) for u,v in combinations([e for e in events if e[0] in names],2)
                       if u[2:]==v[2:][::-1]]
            assert len(triple[g])==r[g]['reverse']
        bad={('east2',109),('east5',109)}
        kept=[e for e in events if e[:2] not in bad]
        all_rel=[c for c in relations(rows) if all(t[:2] not in bad for t in c[3:])]
        minimal=[]
        totals={}
        for k in range(1,len(rows)+1):
            count=0
            for names in combinations(rows,k):
                hit=eliminate(e for e in kept if e[0] in names)
                assert hit==inconsistent([c for c in all_rel if c[3][0] in names and c[4][0] in names])
                if hit:
                    count+=1
                    if not any(set(m)<=set(names) for m in minimal): minimal.append(names)
            totals[k]=count
        ablations={}
        for omit_e3 in (False,True):
            for omit_runs in (False,True):
                subset=[e for e in kept if not(omit_e3 and e[0]=='east3') and
                        not(omit_runs and (e[0] in A and 1<=e[1]<=23 or e[0] in B and 1<=e[1]<=19))]
                ablations[f'omit_E3_{omit_e3}_omit_runs_{omit_runs}']=[len(subset),eliminate(subset)]
        summary[o]=dict(triple=triple,minimal=minimal,failed_by_size=totals,ablations=ablations)
        print(o,totals,len(minimal),minimal[:3],ablations)
    print(triple)
    (OUT/'recheck.json').write_text(json.dumps(summary,indent=1)+'\n')

if __name__=='__main__': main()
