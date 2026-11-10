"""Exact untouched-card algebra and rotation audit; synthetic messages only."""
from sy1273_common import *

def physical_with_readers(pt,T,q,rs):
    n=len(q); result=[]
    for text in pt:
        deck=[q.index(i) for i in range(n)]; row=[]
        for a in text:
            row.append(deck[rs[a]])
            rot=deck[1:]+deck[:1]; deck=[rot[v] for v in T[a]]
        result.append(row)
    return result

def main():
    clock('stage0_start',True); m=rules(); n=83; rs=m.banks(n,27)
    pins=[]
    files={
        '9d3e46547':['scripts/nh1266_layered.py','scripts/nh1266_solver.py','scripts/nh1266_convert.py'],
        '045fb6259':['scripts/nm1260_soft.py','scripts/nm1260_solver.py'],
        '9845ec761':['scripts/rd1256_solver.py','scripts/rd1256_soft.py'],
        '3eadf6ec0':['scripts/tc1245_model.py','scripts/tc2_1165_models.py','scripts/kc1152_models.py'],
        '2652ff004':['scripts/tw1249_campaign.py','results/tcwall_1249_20261110/PROTOCOL1249.json']}
    for rev,paths in files.items():
        for path in paths:
            b=subprocess.check_output(['git','show',rev+':'+path]); assert b==(ROOT/path).read_bytes()
            pins.append(dict(pin(ROOT/path),commit=rev))
    dump('PINS1273',dict(pins=pins,utc=utc()))
    rows=[]
    for i in range(10):
        rng=random.Random(1273000000+i); key=m.uniform_key(1273010000+i)
        pt=[[rng.randrange(27) for _ in range(l)] for l in L]
        q,T=key['q'],key['T']; ct=m.physical(pt,T,q)
        untouched=0; disturbed=0; accidental=0; support_max=0
        for text,cipher in zip(pt,ct):
            deck=list(range(n)); touched=set()
            for t,(a,y) in enumerate(zip(text,cipher)):
                card=deck[rs[a]]; agrees=q[y]==(rs[a]+t)%n
                if card not in touched:
                    assert agrees, (i,t,a,y); untouched+=1
                else: disturbed+=1; accidental+=agrees
                rot=deck[1:]+deck[:1]
                support=[rot[v] for u,v in enumerate(T[a]) if u!=v]
                support_max=max(support_max,len(support)); touched.update(support)
                deck=[rot[v] for v in T[a]]
                assert len(touched)<=4*(t+1)
        shifted_pass=[]; fixed_pass=[]; fixed_legal=[]
        for j in range(n):
            qj=[(v-j)%n for v in q]
            Tj=[[(row[(u+j)%n]-j)%n for u in range(n)] for row in T]
            rj=[(r-j)%n for r in rs]
            assert all(m.defect(row) in (0,2) for row in Tj)
            assert all((row[r]+1)%n!=rj[a] for a,row in enumerate(Tj) for r in rj)
            assert physical_with_readers(pt,Tj,qj,rj)==ct
            shifted_pass.append(j)
            if m.legal(Tj):fixed_legal.append(j)
            if physical_with_readers(pt,Tj,qj,rs)==ct:fixed_pass.append(j)
        assert shifted_pass==list(range(83)) and fixed_pass==[0]
        rows.append(dict(seed=1273000000+i,characters=sum(L),untouched=untouched,
                         disturbed=disturbed,accidental_agreements=accidental,
                         max_move_support=support_max,shifted_reader_replays=len(shifted_pass),
                         fixed_reader_replays=fixed_pass,fixed_bank_legal_rotations=fixed_legal))
    dump('ALGEBRA1273',dict(status='PASS',rows=rows,
        equation='q[y] = reader[a]+depth mod83 whenever the physical reset card has never been moved',
        correction='Two disjoint swaps touch four cards: universal support bound is 4t, not 3t.',
        rotation='All83 rotations replay with shifted readers. Only j=0 replays with pinned fixed readers; nonzero shifts are not keys of that pinned law.',
        consensus_offsets='Free offsets are a relaxation; pinned offsets actually equal reader[a] up to the coordinate gauge. Retain all83 gauge alignments for any hand-off.',
        novelty='1260 bootstrap uses exp(-4*m/83) zero-move path votes, fixed-prefix anchors, Sinkhorn and Hungarian; joint EM uses projected move/name tables. No exact modular consensus objective.'))
    ledger=(ROOT/'notes/IDEAS.md').read_text(); fold=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        b=p.read_bytes();ledger+='\n\n<!-- FOLDED1273 '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(')
        p.unlink();fold.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)))
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    dump('LEDGER_FOLD1273',dict(at_start=fold))
    clock('stage0_algebra_complete')
    print(json.dumps(dict(cases=10,untouched=sum(r['untouched'] for r in rows),rotations=830,fixed_reader_replays=10)))
if __name__=='__main__':main()
