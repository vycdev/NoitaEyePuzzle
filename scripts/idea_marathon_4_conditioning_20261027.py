"""Additive S1 reverse-endpoint correction; historical result stays preserved."""
import collections as co, importlib.util, itertools as it, random, statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m4',ROOT/'scripts/idea_marathon_4_20261027.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def fixed_positions(S):
    fixed=[set(range(16)) for _ in S]
    for i,j in it.combinations(range(9),2):
        k=next((k for k,(a,b) in enumerate(zip(S[i][1:],S[j][1:]),1) if a!=b),min(len(S[i]),len(S[j])))
        fixed[i].update(range(k+1));fixed[j].update(range(k+1))
    for row in m.maps():
        for n,k in [(row['a'],row['i']),(row['b'],row['j'])]:fixed[m.NAMES.index(n)].update(range(k,k+row['length']))
    # All forward-valid starts, all reverse-valid ends. Unordered interval
    # pairs are represented by i<=j; self-pairs of identical positions omitted.
    found=[0,0]
    for i in range(9):
        m.clock('S1 corrected anchor scan '+m.NAMES[i])
        for j in range(i,9):
            for a in range(16,len(S[i])-11):
                for rev in [False,True]:
                    bounds=range(27,len(S[j])) if rev else range(16,len(S[j])-11)
                    for b in bounds:
                        if i==j and not rev and b<=a:continue
                        if i==j and rev and b==a:continue
                        fwd={};back={};L=0;repeats=0
                        while a+L<len(S[i]) and ((b-L>=16) if rev else (b+L<len(S[j]))):
                            x=S[i][a+L];y=S[j][b-L if rev else b+L]
                            if (x in fwd and fwd[x]!=y) or (y in back and back[y]!=x):break
                            repeats+=x in fwd;fwd[x]=y;back[y]=x;L+=1
                        if L>=12 and repeats>=3:
                            fixed[i].update(range(a,a+L));fixed[j].update((b-t if rev else b+t) for t in range(L));found[rev]+=1
    for i,s in enumerate(S):fixed[i].add(len(s)-1)
    return fixed,found

def main():
    start=m.clock('Before additive S1 reverse-endpoint correction')
    m.put('S1_CORRECTION_START.json',dict(clock=start,original_start=m.get('S1_START.json')['clock'],same_idea=True,cap_seconds=1200,ledger_check=m.ledger('Euler|isomorph|change.point|nonstationar'),reason='Original anchor detector omitted reverse anchors in final11 positions. All published maps and marathon3 witness were already fixed. Expand only the conditioning mask;retain old result; no chosen cutoff or feature changes.'))
    S=m.seqs();fixed,found=fixed_positions(S);old=m.get('S1_RESULT.json')['details']['fixed_positions']
    assert all(set(old[n])<=v for n,v in zip(m.NAMES,fixed))
    plans=[]
    for i,s in enumerate(S):
        segments=[];k=0
        while k<len(s):
            if k in fixed[i]:k+=1;continue
            a=k
            while k<len(s) and k not in fixed[i]:k+=1
            segments.append((a-1,k,m.Euler(s[a-1:k+1])))
        plans.append(segments)
    controls=[];changed=[];r=random.Random(m.SEED)
    for b in range(m.B+m.TRAIN):
        T=[s.copy() for s in S]
        for i,segments in enumerate(plans):
            for a,z,e in segments:T[i][a:z+1]=e.draw(r)
            assert all(T[i][k]==S[i][k] for k in fixed[i]);assert co.Counter(T[i])==co.Counter(S[i]);assert co.Counter(zip(T[i],T[i][1:]))==co.Counter(zip(S[i],S[i][1:]));assert all(a!=b for a,b in zip(T[i][1:],T[i][2:]))
        for row in m.maps():
            for name,k in [(row['a'],row['i']),(row['b'],row['j'])]:assert T[m.NAMES.index(name)][k:k+row['length']]==S[m.NAMES.index(name)][k:k+row['length']]
        changed.append(sum(a!=b for s,t in zip(S,T) for a,b in zip(s,t)));controls.append(m.nonstation(T))
    q=m.maxstat(m.nonstation(S),controls);d=m.clock('Checkpoint corrected S1');elapsed=d['awake']-m.get('S1_START.json')['clock']['awake'];assert elapsed<1200
    result=dict(id='S1',result=m.verdict(q),numerical_line=f"33 lag/split cells;{sum(map(len,fixed))}/{sum(map(len,S))} anchored;mean changed{statistics.fmean(changed):.2f};exploratory tail={q['p']:.6g},adjusted={q['bonferroni12']:.6g}.",details=dict(test=q,qualifying_spans=found,added_positions={n:sorted(v-set(old[n])) for n,v in zip(m.NAMES,fixed)},fixed_positions={n:sorted(v) for n,v in zip(m.NAMES,fixed)},segments={n:[[a,z] for a,z,_ in ss] for n,ss in zip(m.NAMES,plans)},changed=dict(min=min(changed),mean=statistics.fmean(changed),max=max(changed)),limit='Target-selected anchor masks make this an exploratory reference-tail fraction, not a fully selection-conditioned exact p-value. Additional new isomorphs may occur in controls. The statistic includes shared post16 opening events, held fixed in every null;it does not exclude all openings.'),elapsed_awake=d['awake']-start['awake'],inclusive_original_idea_envelope_awake=elapsed,checkpoint=d,original_preserved='S1_RESULT.json',eye_unknown_key_fits=0,gate_credit=0)
    m.put('S1_CORRECTED_RESULT.json',result);print(result['numerical_line']);print('inclusive original envelope',elapsed)

if __name__=='__main__':main()
