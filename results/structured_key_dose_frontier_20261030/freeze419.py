from common419 import *
from report419 import render

def main():
    clock('Stage1 before final mathematical and sampler seal')
    # Independent tiny check of the unconditioned scaffold sum, exhaustive Q.
    checks=0
    for n,A in [(5,2),(6,2),(6,3)]:
        perms=list(itertools.permutations(range(n)));Ts=[]
        for p in perms:
            seen=set();cy=0
            for i in range(n):
                if i not in seen:
                    cy+=1;j=i
                    while j not in seen:seen.add(j);j=p[j]
            if (n-cy)%2==0 and n-cy<=4:Ts.append(p)
        N=len(Ts);F=sum(t[0]==0 for t in Ts);step=(N-F)//(n-1);Lo=N-A*step;Li=(n-A)*step
        direct=0
        for Q in perms:
            h=sum(Q.index(a)<A for a in range(A));legal=[]
            for a in range(A):legal.append(sum(all(Q[t[r]]!=a for r in range(A)) for t in Ts))
            assert legal.count(Li)>=h
            direct+=math.prod(legal)
        symbolic=math.factorial(A)*math.factorial(n-A)*sum(math.comb(A,h)*math.comb(n-A,A-h)*Li**h*Lo**(A-h) for h in range(A+1))
        assert direct==symbolic;checks+=1
    save('CARDINALITY_CONTROL.json',dict(status='PASS',single_action_tiny_checks=read('DESIGN.json')['tiny_exhaustive_checks'],full_scaffold_exhaustive_checks=checks,notes='Counts factorized mathematical keys, independent ideal choices; does not assert seed coverage or uniform sampler probability.'))
    files=['keys419.cjs','DESIGN.json','design419.py','experiment419.py','freeze419.py','ANATOMY.json','ANATOMY.md','anatomy419.py','PROTOCOL.json','CARDINALITY_CONTROL.json']
    save('SAMPLER_SEAL.json',dict(before_new_draw=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=[pin(OUT/p) for p in files]))
    b=dict(design=read('DESIGN.json'),anatomy_text=(OUT/'ANATOMY.md').read_text(),rehearsal=read('REHEARSAL.json'),verdict=dict(verdict='STAGE1_COMPLETE',reason='Saved-packet anatomy and exact dose/cardinality design frozen before fresh scientific draws.',next='Run the frozen8-group-per-level power pilot.'))
    (ROOT/'notes/STRUCTURED_KEY_DOSE_FRONTIER_20261030.md').write_text(render(b))
    (ROOT/'notes/pending/step419_IDEAS_ROWS.md').write_text('Step419 found that nearly all excess returns under the small apertures come from equal planted source tokens meeting still-matching read origins. Two seven-level synthetic dose paths and their predictions are frozen, with no unknown text sought or decoded.\n\n|Tier1 hypothesis|Test|Status / numbers|\n|---|---|---|\n|OR10/AP10 action contamination may lowerS2 while retaining lateE8.|Two frozen seven-level paths, unchanged406 source/encoder/counters/nulls.|Saved406 OR/AP excessS2=3308/3154; equal-token excess3360/3187. Fresh pilot pending.|\n')
    with (OUT/'REPRODUCE.md').open('a') as f:f.write('\nStage1: `python anatomy419.py`, `python design419.py`, `python freeze419.py` (saved406 packets and finite permutations only; no fresh scientific group). DESIGN.json includes all exact integer counts, predictions, endpoint definitions and trial lists. SAMPLER_SEAL.json pins the full design and execution logic before Stage2.\n\nStage2: `python experiment419.py pilot`. Stage3: `python experiment419.py main`, permitted only if the sealed pilot power and selection both pass.\n')
    clock('Stage1 complete')
if __name__=='__main__':main()
