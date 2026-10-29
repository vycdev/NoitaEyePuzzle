"""Step103 staged controller. All inputs are exact paths; other clones are read-only."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import sys
sys.dont_write_bytecode=True
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import random
import re
import statistics
import subprocess
import time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T12:09:11+00:00')
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
OFF=list(range(-6,7))
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
L2=ROOT.parent/'NoitaEyePuzzle-lane2'
L3=ROOT.parent/'NoitaEyePuzzle-lane3'
def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def blob(path):
    p=Path(path);p=p if p.is_absolute() else ROOT/p
    assert '/scratch/' not in str(p)
    b=p.read_bytes();row=dict(path=str(p.resolve()),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    lp=GEN/'read_log.json';log=json.loads(lp.read_text()) if lp.exists() else []
    if row not in log:log.append(row);lp.write_text(json.dumps(log,indent=2)+'\n')
    return b,row
def read(path):return json.loads(blob(path)[0])
def clock(stage):
    base=json.loads((OUT/'CLOCK.jsonl').read_text().splitlines()[0])
    elapsed=max((dt.datetime.now(dt.timezone.utc)-START).total_seconds(),time.monotonic()-base['monotonic'])
    row=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=elapsed,remaining_seconds=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if elapsed>=10800:raise RuntimeError('three-hour measured awake cap')
    return elapsed
def pins():
    todo=[OUT/'worker.cjs',OUT/'run.py',ROOT/'scripts/post_divergence_returns_20261029.py'];seen=set();out=[]
    while todo:
        p=todo.pop().resolve()
        if p in seen:continue
        seen.add(p);b,row=blob(p);out.append(row);text=b.decode()
        for x in re.findall(r"require\(['\"](\.[^'\"]+\.cjs)['\"]\)",text):todo.append(p.parent/x)
        for x in re.findall(r"require\(ROOT\+['\"](/[^'\"]+\.cjs)['\"]\)",text):todo.append(ROOT/x[1:])
    for p in ['AGENTS.md','results/c6_cause_20261029/PROTOCOL.json','results/mixing_dial_confirmation_20261029/SAMPLER.diff','results/fingerprint_catalogue_20261029/PROTOCOL.json','results/map_continuity_20261029/PROTOCOL.json']:
        out.append(blob(p)[1])
    books=read('results/map_continuity_20261029/PROTOCOL.json')['source']['books']
    for b in books:
        row=blob(b['path'])[1];assert row['sha256']==b['sha256'] and row['bytes']==b['bytes'];out.append(row)
    return out,books
def specs():
    return [
      ('92',L2/'results/finite_m_card_s2_20261029','main_packets.jsonl',['m8','m16']),
      ('94',L2/'results/finite_m_refine_20261029','main_packets.jsonl',['m12','m16','m20']),
      *[('98',L2/'results/finite_m_redteam_20261029',f'main_m{m}.jsonl',[f'm{m}']) for m in [8,12,16,20]],
      *[('97',L2/'results/b_s2_source_sweep_20261029',f'main_m{m}_B_packets.jsonl',[f'm{m}']) for m in [8,16]],
      ('96',ROOT/'results/c6_cause_20261029','main_m8_packets.jsonl',['A0','A2']),
      ('100',L3/'results/c3_shape_replication_20261029','main_packets.jsonl',['C3-16'])]
def authenticate(base,name):
    p=base/'generated'/name
    if not p.exists():return None,dict(path=str(p),status='SKIP missing')
    man=read(base/'GENERATED_MANIFEST.json')
    match=[v for v in man['files'] if Path(v['path']).name==name]
    if len(match)!=1:return None,dict(path=str(p),status='SKIP absent/ambiguous manifest entry')
    b,row=blob(p);want=match[0]
    ok=all(row[k]==want[k] for k in ['sha256','bytes'])
    return (b if ok else None),dict(**row,status='PASS' if ok else 'SKIP hash mismatch',expected=want)
def freeze():
    clock('Stage0 before freeze');assert not (OUT/'PROTOCOL.json').exists()
    pp,books=pins();inputs=[]
    for stage,base,name,laws in specs():
        _,row=authenticate(base,name);inputs.append(dict(stage=stage,selectors=laws,**row))
    protocol=dict(task='step103 lane1 shifted returns',start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=10800,
      resources='One Python controller plus one awaited single-thread Node child at most; all numerical/UV/V8 pools one; no agents. All writes in this repository; other clones read-only.',
      framing='c0 excluded metadata; nine c1 bodies in frozen step90 name order, lengths98,102,117,101,136,123,118,119,113. No per-message cuts.',
      statistic='Import unchanged step90 Q.score(S,[S2]).rows: i<j, first mismatch s, require0<s<min lengths. R[k-1,d+6] counts S[i][s+k]==S[j][s+k+d], requiring BOTH positions in [0,min lengths). k1..64,d-6..6. Zero offset k1..32 must equal imported S2. Negative offsets can cross the opening; preserve them, report opportunities rather than pretending all comparisons independent.',
      bins=BINS,primary='N6=sum R(k,d),k1..32,1<=abs(d)<=6',secondary=['N3: same,1<=abs(d)<=3','max off-diagonal primary column; retain tied offsets','d0 bin counts divided by S2; first4 shares sum1,33..64 share is secondary relative to primary S2'],
      opportunities='Report per k,d and bin,d. Uniform independent-label comparator C/83 is illustrative only; shared openings/decks create dependence.',
      identity='Before new plants: Eye S2=66,drop_E1W1=48; match imported S2 and saved values on at least8 authenticated packets. Any mismatch stops.',
      saved_inputs=inputs,source_books=books,pins=pp,
      indel_wrapper='Start exact unedited step96 Base.packet(A0), which uses step76 W.totalEye(trial,.6),SAMPLER.diff and step90/92 m-deck factory. Enumerate every opening-tree fork in increasing t,parents and children by minimum body index. Uniformly select ONE child group; all its descendants receive that edit. Independent insertion/deletion half each,length uniform1..6,at=t+1+uniform{0..8}. Insertion is a uniform contiguous fragment of the same normalized book; deletion removes those A0 tokens. Coordinates refer to unedited A0 bodies: apply edits decreasing at,reverse fork order on ties. Preserve the A0 substitution/copy realization as tokens carried through edits; indels may move/delete its tokens. Extend A0 observation tails by64 same-book characters at baseline start+body length,then crop each to original length. No key or baseline-source resampling. Reject entire edit plan ONLY for exact plaintext/ciphertext opening-tree failure or adjacent doubles. Record each reason and total proposals. Cap10000 plans => STOP,never replace trial.',
      seeds=dict(base=103000000,pilot=103000000,main_m8=103100000,main_m12=103200000,indel_rng='103000000+trial*193',validation=103900000),
      allocation='Independently choose first n/2 trial%9<3 EN and n/2 trial%9>=3 FI,increasing from namespace,interleave; all9books. Pilot64,32EN32FI,m8. Main192each m8/m12,96EN96FI,only if both gates pass. No parameter changes or outcome-selected reseeding.',
      interval='Median arithmetic middle pair. Inclusive inverse empirical CDF endpoints ceil(.025*n),ceil(.975*n):256=7/250,192=5/188,64=2/63. Missing shares retained/reported; not zero-imputed; ranked only if defined.',
      rank='Two-sided inclusive add-one:min(1,2*(1+min(count<=Eye,count>=Eye))/(n+1)). Report endpoint containment separately; all secondary/descriptive.',
      pilot_gate='N6(indel64) greater than fixed saved step96 MAIN m8 A0 n192: one-sided asymptotic Mann-Whitney,continuity+tie correction,p<.01. Otherwise STOP too weak,mainNOT_RUN.',
      Eye_gate='All available authenticated arm-A m8/m12/m16/m20 cohorts from92/94/98,including both saved m16 draws. Open iff EyeN6>=each upper97.5 point,OR one common offset abs(d)1..3 exceeds every plant in every such cohort. Missing any requested m/source cohort => gate UNKNOWN/closed,no substitution or regeneration.',
      reading={'SHIFTED':'Both gates open AND some fresh main indel cell triple corner>=5/192 AND Eye inside its S2,C6,N6 central95.','NO SHIFT':'Eye N6,N3 inside every requested arm-A central95 AND no abs(d)1..3 column above all arm-A plants.','PARTIAL':'Anything else. Pilot failure does not erase measured descriptive NO SHIFT/PARTIAL; report too weak separately.'},
      constants=dict(b=110.9041095890411,C6=32.50913242009136,S2=66,drop_E1W1=48),corner='Requested rounded b>=110.904 AND S2<=66; triple additionally C6>=32.509.',
      descriptive_early='Eye d0 share(k1..8) compared with each arm-A m cohort median; report whether lower/higher than EVERY median and each central95/rank. No inferential kick claim.',
      main='Report b,C6,S2,drop_E1W1,N6,N3 median/central95/inside,corner/triple,LOBO b tails using unchanged per-book identity and strict b>published exact Eye b. No structure or closure computation.',
      validation='Independent Python loops recount all64x13 R and opportunity cells on at least16 seeded-random saved packets plus sole-read Eye. Exact physical encryption/decode of every new plant; lengths,range,tree,zero doubles,key/source hashes.16 byte-for-byte same-seed replays. No extra Eye computation except this frozen profile identity/recount.',
      preserved='No fitted key,Eye plaintext/recovery run,private fixture,historical answer,scratch traversal,game,login,external research post,contact,other-process intervention,system/power setting or event-log access. No writes to other lanes or steps101/102 research paths. No AGENTS growth.')
    save('PROTOCOL.json',protocol);h=hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest();(OUT/'PROTOCOL.sha256').write_text(h+'\n')
    clock('Stage0 frozen checkpoint');print('PROTOCOL',h)
def verify():
    p=read(OUT/'PROTOCOL.json');assert hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()==(OUT/'PROTOCOL.sha256').read_text().strip()
    for row in p['pins']:assert blob(row['path'])[1]==row,row['path']
    return p
def node(mode,src,dst):
    elapsed=clock(mode+' before child');timeout=min(2400,10800-elapsed-600);assert timeout>0
    for x in ['tmp','cache','logs']:(GEN/x).mkdir(exist_ok=True)
    env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
    with (GEN/'logs'/(dst.stem+'.log')).open('w') as f:
        subprocess.run(NODE+[str(OUT/'worker.cjs'),mode,str(src),str(dst),str(time.time()+timeout)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout,check=True)
    io=read(str(dst)+'.IO.json')
    for row in io['files']:assert blob(row['path'])[1]==row
def packets(path):return [json.loads(x) for x in blob(path)[0].splitlines() if x]
def qtile(v,q):return sorted(v)[max(0,math.ceil(len(v)*q)-1)]
def dist(v,eye=None):
    missing=v.count(None);v=[x for x in v if x is not None]
    if not v:return dict(n=missing,missing=missing,median=None,central95=None,rank=None)
    lo,hi=qtile(v,.025),qtile(v,.975);out=dict(n=len(v)+missing,missing=missing,median=statistics.median(v),central95=[lo,hi])
    if eye is not None:
        le=sum(x<=eye for x in v);ge=sum(x>=eye for x in v)
        out.update(eye=eye,le=le,ge=ge,rank=min(1,2*(1+min(le,ge))/(len(v)+1)),inside=lo<=eye<=hi)
    return out
def summary(rows,eye):
    from scipy.stats import spearmanr
    cells={k:dist([r['profile'][k] for r in rows],eye[k]) for k in ['N6','N3','max_off_diagonal','early_share']}
    cells['lag_shares']=[dist([r['profile']['lag_shares'][i] for r in rows],eye['lag_shares'][i]) for i in range(5)]
    for k in ['C6','S2']:
        cells['Spearman_N6_'+k]=float(spearmanr([r['profile']['N6'] for r in rows],[r['values'][k] for r in rows]).statistic)
    cells['primary_column_max']=[max(r['profile']['primary_columns'][i] for r in rows) for i in range(13)]
    cells['primary_column_medians']=[statistics.median(r['profile']['primary_columns'][i] for r in rows) for i in range(13)]
    cells['R_medians']=[[statistics.median(r['profile']['R'][k][d] for r in rows) for d in range(13)] for k in range(64)]
    cells['comparisons_min']= [list(map(min,zip(*(r['profile']['bin_comparisons'][k] for r in rows)))) for k in range(5)]
    cells['comparisons_max']= [list(map(max,zip(*(r['profile']['bin_comparisons'][k] for r in rows)))) for k in range(5)]
    return cells
def references():
    p=verify();clock('Stage1 before Eye and saved references');jobs=[];auth=[];raw={}
    for stage,base,name,laws in specs():
        b,a=authenticate(base,name);auth.append(a)
        if b is None:continue
        for line in b.splitlines():
            r=json.loads(line);law=r.get('law') if stage not in ['96','100'] else r['arm']
            if law not in laws:continue
            cell=f'{stage}_'+('A_' if stage in ['92','94','98'] else 'B_' if stage=='97' else '')+law
            v=r.get('values',r.get('scores',{}));s2=v.get('S2')
            q=dict(id=cell,trial=r['trial'],book=r.get('book'),language=r.get('language'),S=r['S'])
            if s2 is not None:q['expected_S2']=s2
            jobs.append(q);raw[(cell,r['trial'])]=r
    assert len(jobs)>=8
    src=GEN/'saved_jobs.json';src.write_text(json.dumps(jobs));dst=GEN/'saved_profiles.jsonl';node('measure',src,dst)
    rows=packets(dst)
    # Eye is read once only after freeze and successful saved identities.
    eye_dst=GEN/'Eye_profile.json';node('eye',GEN/'unused',eye_dst);e=read(eye_dst)
    assert e['profile']['S2']==66 and e['profile']['drop_E1W1']==48
    save('EYE_PROFILE.json',dict(profile=e['profile'],Eye_reads=1,input_sha256=next(v for v in read(str(eye_dst)+'.IO.json')['files'] if v['path'].endswith('/data/derived/messages.json'))))
    groups={};eye=e['profile']
    for r in rows:groups.setdefault(r['id'],[]).append(r)
    cells={k:summary(v,eye) for k,v in groups.items()}
    A=[k for k in cells if '_A_' in k];complete=len(A)==9
    gateN=complete and all(eye['N6']>=cells[k]['N6']['central95'][1] for k in A)
    gateD=[d for d in [-3,-2,-1,1,2,3] if complete and all(eye['primary_columns'][d+6]>cells[k]['primary_column_max'][d+6] for k in A)]
    no_shift=complete and all(cells[k][s]['inside'] for k in A for s in ['N6','N3']) and not gateD
    early='LESS than every arm-A m cohort median' if all(eye['early_share']<cells[k]['early_share']['median'] for k in A) else 'MORE than every arm-A m cohort median' if all(eye['early_share']>cells[k]['early_share']['median'] for k in A) else 'NEITHER more nor less than every arm-A m cohort median'
    save('SAVED_REFERENCE.json',dict(authentication=auth,n=len(rows),cells=cells,arm_A=A,complete_arm_A=complete,Eye_gate=dict(N6_all_upper975=gateN,common_d_above_all=gateD,open=gateN or bool(gateD)),no_shift_condition=no_shift,early_description=early,identity_packets=len(rows)))
    clock('Stage1 completed checkpoint');print(json.dumps(dict(Eye={k:eye[k] for k in ['N6','N3','max_off_diagonal','max_offsets','lag_shares','early_share']},gate=gateN or bool(gateD),no_shift=no_shift,early=early)))
def balanced(base,n):
    a=[];b=[];t=base
    while len(a)<n//2 or len(b)<n//2:
        g=a if t%9<3 else b
        if len(g)<n//2:g.append(t)
        t+=1
    return [x for ab in zip(a,b) for x in ab]
def generate(stage,m,n,base):
    jobs=[dict(stage=stage,m=m,trial=t) for t in balanced(base,n)]
    src=GEN/f'{stage}_m{m}_jobs.json';src.write_text(json.dumps(jobs));dst=GEN/f'{stage}_m{m}_packets.jsonl'
    node('batch',src,dst);return packets(dst)
def newsummary(rows):
    eye=read(OUT/'EYE_PROFILE.json')['profile'];constants=read(OUT/'PROTOCOL.json')['constants']
    cells={k:dist([r['profile'][k] for r in rows],eye[k]) for k in ['N6','N3']}
    cells.update({k:dist([r['values'][k] for r in rows],constants[k]) for k in ['b','C6','S2','drop_E1W1']})
    corner=[r for r in rows if r['values']['b']>=110.904 and r['values']['S2']<=66]
    triple=[r for r in corner if r['values']['C6']>=32.509]
    cells.update(corner=len(corner),triple_corner=len(triple),n=len(rows),languages={l:sum(r['language']==l for r in rows) for l in ['en','fi']},books={str((r['book'].get('id',r['book'].get('book')))):sum(t['book']==r['book'] for t in []) for r in []})
    from collections import Counter
    cells['books']=dict(Counter(str(r['book'].get('id',r['book'].get('book'))) for r in rows))
    cells['rejections']={k:sum(r['rejections'][k] for r in rows) for k in ['opening_tree','doubles']}
    cells['total_proposals']=sum(r['structural_attempts'] for r in rows)
    cells['max_proposals']=max(r['structural_attempts'] for r in rows)
    return cells
def pilot():
    verify();clock('Stage2 power pilot before');ref=read(OUT/'SAVED_REFERENCE.json')
    if '96_A0' not in ref['cells']:
        save('PILOT.json',dict(status='BLOCKED: fixed saved m8 A0 missing; not regenerated',pass_gate=False));return
    rows=generate('pilot',8,64,103000000)
    baseline=[r['profile']['N6'] for r in packets(GEN/'saved_profiles.jsonl') if r['id']=='96_A0'];assert len(baseline)==192
    from scipy.stats import mannwhitneyu
    test=mannwhitneyu([r['profile']['N6'] for r in rows],baseline,alternative='greater',method='asymptotic',use_continuity=True)
    passed=float(test.pvalue)<.01
    save('PILOT.json',dict(status='PASS' if passed else 'too weak',pass_gate=passed,positive_control=dict(U=float(test.statistic),p=float(test.pvalue),baseline_n=len(baseline),baseline_N6=dist(baseline)),cell=newsummary(rows)))
    clock('Stage2 completed checkpoint');print('PILOT',float(test.pvalue),passed)
def mainstage():
    verify();clock('Stage3 gate before');ref=read(OUT/'SAVED_REFERENCE.json');pi=read(OUT/'PILOT.json')
    if not (ref['Eye_gate']['open'] and pi['pass_gate']):
        save('GATE.json',dict(main='NOT_RUN',reason='Eye gate closed' if not ref['Eye_gate']['open'] else 'pilot too weak',Eye_gate=ref['Eye_gate'],pilot_pass=pi['pass_gate'],reading='NO SHIFT' if ref['no_shift_condition'] else 'PARTIAL'))
        clock('Stage3 skipped checkpoint');return
    cells={}
    for m,base in [(8,103100000),(12,103200000)]:
        rows=generate('main',m,192,base);cells[f'm{m}']=newsummary(rows);c=cells[f'm{m}'];beye=read(OUT/'PROTOCOL.json')['constants']['b']
        c['LOBO_b_tails']={book:dict(n=sum(str(r['book'].get('id',r['book'].get('book')))!=book for r in rows),above=sum(r['values']['b']>beye for r in rows if str(r['book'].get('id',r['book'].get('book')))!=book)) for book in c['books']}
        clock(f'Stage3 m{m} checkpoint')
    shifted=any(c['triple_corner']>=5 and all(c[k]['inside'] for k in ['S2','C6','N6']) for c in cells.values())
    save('MAIN.json',dict(cells=cells));save('GATE.json',dict(main='RUN',reading='SHIFTED' if shifted else 'PARTIAL',Eye_gate=ref['Eye_gate'],pilot_pass=True));clock('Stage3 completed checkpoint')
def independent(S):
    rr=[[0]*13 for _ in range(64)];cc=[[0]*13 for _ in range(64)];s2=drop=0
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            n=min(len(S[i]),len(S[j]));diff=[t for t in range(n) if S[i][t]!=S[j][t]]
            if not diff or diff[0]==0:continue
            s=diff[0]
            for ki in range(64):
                x=s+ki+1
                for di,d in enumerate(OFF):
                    y=x+d
                    if 0<=x<n and 0<=y<n:
                        cc[ki][di]+=1;rr[ki][di]+=int(S[i][x]==S[j][y])
            v=sum(S[i][t]==S[j][t] for t in range(s+1,min(s+33,n)));s2+=v
            if (i,j)!=(0,1):drop+=v
    return rr,cc,s2,drop
def validate():
    verify();clock('Stage4 validation before');src=read(GEN/'saved_jobs.json');dst=packets(GEN/'saved_profiles.jsonl');lookup={(r['id'],r['trial']):r for r in src}
    checks=[]
    for r in random.Random(103900000).sample(dst,20):
        a,b,c,d=independent(lookup[(r['id'],r['trial'])]['S']);p=r['profile'];assert a==p['R'] and b==p['comparisons'] and c==p['S2'] and d==p['drop_E1W1'];checks.append(dict(id=r['id'],trial=r['trial']))
    e=read(GEN/'Eye_profile.json');a,b,c,d=independent(e['S']);assert a==e['profile']['R'] and b==e['profile']['comparisons'] and c==66 and d==48
    allnew=[]
    for f in sorted(GEN.glob('*_packets.jsonl')):
        if f.name.startswith(('pilot_','main_')):allnew+=packets(f)
    def physical(key,seq,decode=False):
        deck=key['deck'][:];out=[]
        for v in seq:
            if decode:
                letters=[a for a,site in enumerate(key['read']) if deck[site]==v];assert len(letters)==1;a=letters[0]
            else:a=v
            out.append(a if decode else deck[key['read'][a]])
            deck=[deck[j] for j in key['actions'][a]]
        return out
    for r in allnew:
        assert r['roundtrip_characters']==1027 and r['doubles']==0
        for pt,ct in zip(r['pt'],r['S']):
            assert physical(r['key'],pt)==ct and physical(r['key'],ct,True)==pt
            assert all(0<=v<83 for v in ct) and all(x!=y for x,y in zip(ct,ct[1:]))
        for k,obj in [('key_hash',r['key']),('source_hash',r['pt'])]:assert hashlib.sha256(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==r[k]
        a,b,c,d=independent(r['S']);assert a==r['profile']['R'] and b==r['profile']['comparisons'] and c==r['profile']['S2'] and d==r['profile']['drop_E1W1']
    chosen=random.Random(103900001).sample(allnew,min(16,len(allnew)))
    replay=None
    if chosen:
        src=GEN/'replay_jobs.json';src.write_text(json.dumps([{k:r[k] for k in ['stage','m','trial']} for r in chosen]));dest=GEN/'replay_packets.jsonl';node('batch',src,dest)
        replayrows=packets(dest);assert replayrows==chosen
        replay=dict(n=len(chosen),sha256=blob(dest)[1]['sha256'],exact=True)
    save('VALIDATION.json',dict(status='PASS',independent_saved_profiles=checks,independent_Eye=dict(S2=c if not allnew else 66,drop=48,R_cells=64*13,comparison_cells=64*13),identity_saved_packets=len(dst),fresh_packets=len(allnew),fresh_characters=len(allnew)*1027,physical_roundtrip_all=True,zero_doubles=True,independent_fresh_profiles=len(allnew),same_seed_replay=replay))
    clock('Stage4 completed checkpoint')
def provenance():
    log=read(GEN/'read_log.json');unique={ (v['path'],v['sha256']):v for v in log}
    save('PROVENANCE.json',dict(files=list(unique.values()),scope='Exact paths only; other clones read-only; no scratch/private fixture. Eye read once,only frozen return profile; independent recount of saved sole-read arrays.',source_preservation='All frozen pins rechecked at every stage. No changed historical modules.',resources='One controller plus one awaited single-thread Node child; thread pools1; no helpers remain.'))
    files=[]
    for f in sorted(GEN.rglob('*')):
        if f.is_file():b=f.read_bytes();files.append(dict(path=str(f.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    save('GENERATED_MANIFEST.json',dict(files=files))
if __name__=='__main__':
    {'freeze':freeze,'references':references,'pilot':pilot,'main':mainstage,'validate':validate,'provenance':provenance}[sys.argv[1]]()
