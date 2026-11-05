from rd1039_model import *
def parse_many(path):
    tok=iter(Path(path).read_text().split());out=[]
    while True:
        try:n=int(next(tok))
        except StopIteration:return out
        a,b=int(next(tok)),int(next(tok));cap=float(next(tok));limit,en,arm,seed,profile=[int(next(tok)) for _ in range(5)]
        ds=[[int(next(tok)) for _ in range(int(next(tok)))] for _ in range(4)]
        q=[int(next(tok)) for _ in range(n)];ct=[];cr=[]
        for _ in range(b):
            ln,kn=int(next(tok)),int(next(tok));ct.append([int(next(tok)) for _ in range(ln)]);cr.append([int(next(tok)) for _ in range(kn)])
        out.append(dict(n=n,a=a,cap=cap,limit=limit,en=en,arm=arm,seed=seed,domains=ds,q=q,ct=ct,cr=cr))
def expand(roots,a,n):
    return [((root*a+u)*(n-a)+v) for root in roots for u in range(a) for v in range(n-a)]
def main():
    clock('stage1_controls_before')
    write(R/'CONTROL_PROTOCOL1039.json',dict(status='FROZEN_BEFORE_CONTROLS',
          model=pin(R/'DOMAIN1039.json'),reduced_sets=12,N=7,A=3,reduced_seed='1039100000+i',
          oracle='All9x,k times12offsets times5040cardnamings: full physical brute force, with full plaintexts as cribs.',
          fixed_key_fault_seed='1039110000+i;first sensitive case among12, based on complete physical brute force',
          faults=['drop_bank','wrong_group','short_range'],fault_scope='With supplied naming the offset effects are observable; with free naming drop/wrong-group are gauge changes and cannot be caught as different legality sets.',
          full_truths=4,full_seed='1039120000+i',baseline='Reexecute pinned1033/P1 root implementation on the52pinned1036fulltruth packets under the same A4 table; compare all729root answer sets.',
          implementations=[pin(ROOT/'scripts'/s) for s in ['rd1039_model.py','rd1039_roots.cpp','rd1039_physical.cpp','rd1039_controls.py']],eye_payload_read=False))
    for src,name in [('rd1039_roots.cpp','roots'),('cr1033_roots.cpp','pinned_roots'),('rd1039_physical.cpp','physical')]:
        subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
    tab=table();table(7,3)
    old=LANE3/'results/language_naming_1013_20261104/generated/A27_N83.actions'
    assert sha(tab)==sha(old)=='9df03d0cdd31a1a15722ddf5a24e7bd8c081f99ab08e05b29d424e6cf3ed7824'
    write(R/'BUILD1039.json',dict(status='PASS',binaries=[pin(G/s) for s in ['roots','pinned_roots','physical']],
          tables=[pin(tab),pin(G/'tables/A4_N7_A3.actions')],pinned_A4_rows=27**3,all_rows_identical_to1019=True))
    ps=[];facts=[]
    for i in range(12):
        rng=random.Random(1039100000+i);w=[rng.randrange(3),rng.randrange(3),rng.randrange(3),rng.randrange(4)]
        q=list(range(7));rng.shuffle(q);text=[[rng.randrange(3) for _ in range(6+j)] for j in range(3)]
        ct=physical(7,3,w,q,text=text)[1]
        if i%4==3:ct[-1][-1]=(ct[-1][-1]+1)%7
        ps.append(packet(ct,text,3,7,wide=True,cap=60));facts.append(dict(w=w,q=q,text=text,ct=ct))
    write(G/'answers/reduced.json',facts)
    out,rc=batch('tiny_wide',ps);br,bc=batch('tiny_physical_brute',ps,engine='physical',brute=True)
    ph,pc=batch('tiny_physical_roots',ps,engine='physical')
    assert all(o['status']==b['status']==p['status']=='ROOT_CENSUS' and o['words']==9 and o['represented_roots']==b['words']==p['words']==108
               and expand(o['survivor_ids'],3,7)==b['survivor_ids']==p['survivor_ids'] for o,b,p in zip(out,br,ph))
    # Offset omission is invisible under a free naming. Detect it at a supplied
    # naming instead, with complete physical brute force as the independent oracle.
    fps=[]
    for i in range(12):
        rng=random.Random(1039110000+i);q=list(range(7));rng.shuffle(q)
        w=[rng.randrange(3),rng.randrange(3),2,1+rng.randrange(3)]
        text=[[rng.randrange(3) for _ in range(8+j)] for j in range(3)]
        fps.append(packet(physical(7,3,w,q,text=text)[1],text,3,7,wide=True,q=q,cap=60))
    fb,fbc=batch('fault_truth_brute',fps,engine='physical',brute=True)
    fg,fgc=batch('fault_truth_normal',fps)
    assert all(o['survivor_ids']==b['survivor_ids'] and o['words']==b['words']==108 for o,b in zip(fg,fb))
    faults=[]
    for mut in ['drop_bank','wrong_group','short_range']:
        bad,mc=batch('fault_'+mut,fps,mutant=mut)
        selected=next(i for i,(b,o) in enumerate(zip(fb,bad)) if b['survivor_ids']!=o['survivor_ids'])
        faults.append(dict(fault=mut,caught=True,case=selected,oracle_roots=fb[selected]['survivor_ids'],
                           mutant_roots=bad[selected]['survivor_ids'],call=mc))
    hist=read(ROOT/'results/rule_sweep_1036_20261105/CONTROLS1036.json');baseline=[]
    for row in hist['truths']:
        src=row['census']['input'];assert sha(src['path'])==src['sha256']
        baseline.extend(parse_many(src['path']))
    for p in baseline:p['domains']=[list(range(27)),list(range(27)),[0],[0]]
    oldout,oldcall=batch('baseline1036_pinned',baseline,engine='pinned_roots')
    own,owncall=batch('baseline1036_narrow',baseline)
    wide=[]
    for p in baseline:
        z=dict(p);z['domains']=[list(range(27)),list(range(27)),list(range(27)),list(range(56))];wide.append(z)
    wid,wcall=batch('baseline1036_wide',wide)
    assert all(o['survivor_ids']==p['survivor_ids']==w['survivor_ids'] and o['words']==p['words']==w['words']==729
               and w['represented_roots']==1102248 for o,p,w in zip(own,oldout,wid))
    # Four supplied-key nonzero truths, no recovery or owner-gate claim.
    src=LANE1/'results/rule_sweep_1036_20261105/generated/answers/truth_BANK_PLUS1_0.json'
    source=read(src)['text'];full=[];fp=[]
    for i in range(4):
        rng=random.Random(1039120000+i);q=list(range(83));rng.shuffle(q)
        w=[rng.randrange(27),rng.randrange(27),rng.randrange(1,27),rng.randrange(1,56)]
        ct=physical(83,27,w,q,text=source)[1];q0=canonical_q(83,27,w,q)
        assert physical(83,27,w,q,ct=ct)[0]==source
        assert physical(83,27,w[:2]+[0,0],q0,text=source)[1]==ct
        ans=dict(w=w,q=q,q0=q0,text=source,ct=ct);write(G/f'answers/truth{i}.json',ans)
        full.append(dict(case=i,root=27*w[0]+w[1],offsets=w[2:],answer=pin(G/f'answers/truth{i}.json')))
        fp.append(packet(ct,[b[:s] for b,s in zip(source,SHAPE)],wide=True))
    fo,fc=batch('full_nonzero_truths',fp)
    assert all(r['root'] in o['survivor_ids'] for r,o in zip(full,fo))
    # Exhaust every offset pair on four fixed nonzero roots in the independent
    # physical checker. This does not enumerate83!namings or claim a recovery.
    checks=[]
    for p,r in zip(fp,full):
        pp=dict(p);x,k=divmod(r['root'],27);pp['domains']=[[x],[k],list(range(27)),list(range(56))];checks.append(pp)
    po,ppc=batch('full_physical_all_offsets',checks,engine='physical')
    assert all(len(o['survivor_ids'])==1512 and o['words']==1512 for o in po)
    write(R/'CONTROLS1039.json',dict(status='PASS',reduced_complete_sets=12,reduced_raw_roots=12*108,
          reduced_brute=bc,reduced_census=rc,reduced_independent_roots=pc,
          reduced_roots=[dict(case=i,canonical=o['survivor_ids'],raw_count=len(b['survivor_ids']),complete_keys=b['complete_key_count']) for i,(o,b) in enumerate(zip(out,br))],
          faults=faults,fault_oracle=fbc,fault_normal=fgc,
          pinned1036_packets=len(baseline),pinned_baseline=oldcall,narrow_baseline=owncall,wide_baseline=wcall,
          baseline_root_counts=[len(o['survivor_ids']) for o in oldout],
          full_nonzero_truths=full,full_call=fc,full_independent_offset_call=ppc,
          supplied_key_reencrypted_characters=4*1027,gate_credit=0,eye_payload_read=False))
    clock('stage1_controls_complete',tiny_sets=12,faults=3,baseline_packets=len(baseline),truths=4)
if __name__=='__main__':main()
