"""Serialized step141 controller. All saved checks gate fresh generation."""
import os
for variable in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[variable] = '1'
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import time
sys.dont_write_bytecode = True
import model as M
import metrics as V

ROOT,OUT = M.ROOT,M.OUT
GEN = OUT/'generated'
HIST = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029')

def write(name, data):
    with (OUT/name).open('x') as f:
        json.dump(data,f,indent=2,allow_nan=False,ensure_ascii=False)
        f.write('\n')

def read(name):
    return json.loads((OUT/name).read_text())

def pin(path):
    p = Path(path)
    return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def seal(name):
    (OUT/(name+'.sha256')).write_text(pin(OUT/name)['sha256']+'\n')

def clock(stage):
    b = read('CLOCK_BASE.json')
    now = dt.datetime.now(dt.timezone.utc)
    start = dt.datetime.fromisoformat(b['start_utc'])
    anchor = dt.datetime.fromisoformat(b['anchor_utc'])
    charged = max((now-start).total_seconds(),time.monotonic()-b['anchor_monotonic']+(anchor-start).total_seconds())
    row = dict(stage=stage,utc=now.isoformat(),charged_seconds=charged,remaining_seconds=b['cap_seconds']-charged)
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert charged < b['cap_seconds'], 'owner hard cap'
    return row

def balanced(base,n):
    en,fi = [],[]
    while len(en)<n//2 or len(fi)<n//2:
        group = en if base%9<3 else fi
        if len(group)<n//2:
            group.append(base)
        base += 1
    return [x for pair in zip(en,fi) for x in pair]

def rows(path):
    with Path(path).open() as f:
        return [json.loads(line) for line in f]

def constants():
    card=json.loads((ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json').read_text())
    return {x['name']:x['stored_exact'] for x in card['items'] if x['type']=='scalar'}

def verify(require_gate=False):
    assert pin(OUT/'PROTOCOL.json')['sha256'] == (OUT/'PROTOCOL.json.sha256').read_text().strip()
    protocol = read('PROTOCOL.json')
    for x in protocol['pins']:
        assert pin(x['path']) == x,x['path']
    if require_gate:
        assert read('PRECHECK_PASS.json')['status']=='PASS'
        assert pin(OUT/'PRECHECK_PASS.json')['sha256'] == (OUT/'PRECHECK_PASS.json.sha256').read_text().strip()
        assert read('PRECHECK_PASS.json')['protocol_sha256']==pin(OUT/'PROTOCOL.json')['sha256']
    return protocol

def freeze():
    clock('stage1 before implementation freeze; no new synthetic draws')
    source_protocol=json.loads((ROOT/'results/tc_late_onset_20261029/protocol.json').read_text())
    books=[]
    for spec in source_protocol['source']['books']:
        choices=[ROOT/spec['path'],Path('/Users/vycdev/code/NoitaEyePuzzle')/spec['path'],Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/spec['path']]
        actual=next((p for p in choices if p.exists()),None)
        assert actual is not None, 'missing pinned book '+spec['path']
        q=pin(actual)
        assert q['bytes']==spec['bytes'] and q['sha256']==spec['sha256']
        books.append(dict(spec,resolved=str(actual)))
    saved=[]
    manifest=json.loads((HIST/'GENERATED_MANIFEST.json').read_text())
    for name in ['confirm_packets.jsonl','confirm_scores.jsonl']:
        actual=HIST/'generated'/name
        old=next(x for x in manifest['files'] if x['path'].endswith('/'+name))
        q=pin(actual)
        assert q['bytes']==old['bytes'] and q['sha256']==old['sha256']
        saved.append(q)
    docs=['notes/TC_LATE_ONSET_20261029.md','notes/TWO_CLASS_DECK_20261029.md','notes/RETURN_ONSET_20261029.md',
          'notes/TWO_CLASS_REDTEAM_20261029.md','notes/STATIC_BIAS_REDTEAM_20261029.md',
          'results/tc_late_onset_20261029/protocol.json','results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',
          'scripts/marathon8b_detector_20261029.cjs','scripts/marathon8b_card_20261029.py',
          'scripts/fingerprint_catalogue_20261029.cjs','scripts/mixing_dial_confirmation_20261029.cjs',
          'scripts/idea_marathon_5_20261028.cjs','scripts/anomaly_scan_20261025.cjs',
          'scripts/related_text_models_20261025.cjs','scripts/s2_robust_null_20261029.cjs']
    code=[OUT/x for x in ['run.py','model.py','metrics.py','detector.cjs']]
    pins=[pin(p) for p in code]+[pin(ROOT/p) for p in docs]+[pin(x['resolved']) for x in books]+saved+[pin(HIST/'GENERATED_MANIFEST.json')]
    protocol=dict(task='step141 independent TC + BE(3) onset-corner red-team',frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
       start_utc=read('CLOCK_BASE.json')['start_utc'],cap_seconds=12600,namespace=141000000,synthetic_only=True,
       shared=dict(books='Nine exact pinned public books; own normalization implementation',rng='Mulberry32 algorithm reimplemented in Python; historical seed salts for baseline and key, new trials',
                   detector='trimStarts/detect copied verbatim from frozen marathon8b_detector_20261029.cjs; self-contained local lcp, no historical dependency imports',
                   baseline='Frozen step76 natural-source/tree/12%-substitution/copied-motif algorithm ported into Python; original adapters consulted for exact stream and normalization details',
                   scores='No scorer imports. Card source consulted to clarify masks, elementary cycle scope8 and AT_LEAST semantics. All scalar/onset/structure counters rewritten.'),
       key=dict(N=83,m=16,c=M.C,F=41,G=42,read='uniform injective A readers, all in F',deck='uniform independent F/G label partition, within-region deck',
                shuffle='uniform within F/G plus disjoint random41cross-region matching pairs independently swapped at c',
                letter='16 independent ordered transpositions, x uniform83, cross probability c; y uniform eligible same or opposite region; pull U=S[T]',
                rejection='whole transcript until every U[r]!=read[a] for all readers; fixed action reused, no state-dependent repair',
                stream='SHA256 compact JSON [109000000,key,16,3,trial], first32LE into Mulberry32',
                independence='New sampler uses its own exchangeable draw order, does not claim historical seed-to-key identity; saved key transcripts are validated directly',
                bernoulli='below(1e9)<c*1e9; discrete threshold matches c exactly to 1e-9'),
       BE='At forks2,5,9,20,24 choose uniform child; same-book fragment of L letters begins immediately AFTER fork. Later descendant blocks override; do not reinsert motifs. Whole plans reject only opening-tree failure or ciphertext double. No score rejection.',
       framing=dict(lengths=M.LENGTHS,open=M.OPEN,prefix=M.PREFIX,forks=M.FORKS),books=books,
       replay=dict(n=16,selection='first8 TB3 and first8 TB6 in manifest order; balanced4EN4FI each',
                   checks='authenticate full files; encode saved plaintext with saved keys; inverse/scatter decode; validate all key transcripts; regenerate baseline and BE including accepted plans/reject counts using historical121 namespace; frozen detector full H; all saved scalar/onset/structure/status/hit fields tolerance1e-9; saved per-pair S2 fields',saved=saved),
       controls='ALL pre-draw: deterministic RNG vectors versus Node; saved16 ciphertext/source/edit/key/score replays; fixed tiny onset/mask/structure cases and physical inverse/pull controls from saved data. No new random plant until PRECHECK_PASS + hash exists.',
       pilot=dict(n_per_arm=32,base=141020000,arms=['T0','TB3'],paired=True,language='16EN/16FI, all9books',
                  gate='one-sided asymptotic tie/continuity-corrected Mann-Whitney TB3 E8<T0 p<.01, each structure item>=4/32 in both arms; median TB3 b>=95 as inherited step121 safeguard. Otherwise STOP; no replacement/tuning.',
                  paired_sign_test='descriptive exact sign test on nonzero paired E8 differences, no effect on gate'),
       confirm=dict(n=256,base=141200000,arm='TB3',language='128EN/128FI all9books',
                    thresholds=dict(onset_corner=10,corner=160,triple=120),
                    REPLICATED='onset>=10 AND corner>=160 AND triple>=120 AND pooled JOINT AND each structure>=26',
                    WEAKER='original step121 lead: onset>=5/256 AND pooled JOINT AND each structure>=26, but stricter replication counts fail',
                    DISCREPANCY='any unexplained replay/mechanics error, pilot gate failure, or confirmation no longer meets original lead rule; name component',
                    JOINT='Six exact card-v2 constants and S2=66 within inclusive inverse-ECDF ranks7/250; zero doubles; every structure item>=26. E8 not scalar containment requirement.',
                    per_language='S2 intervals ranks4/125 and containment of66 descriptive only',
                    lag='pooled counts/opportunities bins1-4,5-8,9-16,17-32,33-64 vs published4/144,11/144,17/288,34/576,17/1152; descriptive only'),
       statistics=dict(corner='b>=110.904 AND S2<=66',triple='corner AND C6>=32.5091324',onset_corner='triple AND E8<=.227',
                       S2='sum same-clock equality returns at lags1..32 strictly after first mismatch, pairs with nonempty common prefix',
                       E8='lag1..8 equality count / lag1..32 count; exact15/66 is not substituted',undefined='any missing primary E8/scalar aborts; no dropping',closure='bounded simple message cycles scope8; cap10s, AT_LEAST69 or EXACT, UNKNOWN never hit'),
       resources='one active computation at a time; inert Python controller awaits Node single-threaded/V8pool1; all numerical/UV pools1; task-local tmp/cache; own priority nice10 if permitted',
       delivery='Only task-owned paths and step141 pending handoff. No shared ledgers/maps. No Eye data access/hash/fit or recovery credit.',pins=pins)
    write('PROTOCOL.json',protocol);seal('PROTOCOL.json')
    clock('stage1 implementation frozen checkpoint')

def detect(label, packets):
    src,dst=GEN/(label+'_detector_input.jsonl'),GEN/(label+'_detector_output.jsonl')
    with src.open('x') as f:
        for p in packets:
            f.write(json.dumps({k:p[k] for k in ['id','trial','S']},separators=(',',':'))+'\n')
    e=os.environ.copy()
    e.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),UV_THREADPOOL_SIZE='1')
    remain=clock(label+' before single-thread detector')['remaining_seconds']-300
    assert remain>0
    with (GEN/(label+'_detector.log')).open('x') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'detector.cjs'),str(src),str(dst)],env=e,stdout=log,stderr=log,check=True,timeout=remain)
    out=rows(dst)
    assert len(out)==len(packets)
    for p,d in zip(packets,out):
        assert (p['id'],p['trial'])==(d['id'],d['trial'])
        p['H']=d['H'];p['cuts']=d['cuts']

def compare(a,b,path='',errors=None):
    if errors is None:
        errors=[]
    if isinstance(a,dict):
        assert set(a)==set(b),(path,set(a)^set(b))
        for k in a:
            compare(a[k],b[k],path+'/'+str(k),errors)
    elif isinstance(a,list):
        assert len(a)==len(b),(path,len(a),len(b))
        for i,(x,y) in enumerate(zip(a,b)):
            compare(x,y,path+'/'+str(i),errors)
    elif isinstance(a,(int,float)) and not isinstance(a,bool):
        assert b is not None and abs(a-b)<=1e-9,(path,a,b)
        errors.append(abs(a-b))
    else:
        assert a==b,(path,a,b)
    return errors

def replay():
    protocol=verify()
    clock('stage2 before complete saved replay and controls; no fresh draw')
    books=M.load_books(protocol['books'])
    old=rows(HIST/'generated/confirm_packets.jsonl')
    scores={(x['id'],x['trial']):x for x in rows(HIST/'generated/confirm_scores.jsonl')}
    selected=[p for arm in ['TB3','TB6'] for p in [x for x in old if x['id']==arm][:8]]
    assert len(selected)==16
    # Port verification against a distinct Node arithmetic implementation on
    # fixed integer vectors. This is not a source/key draw.
    spec=[dict(seed=s,bounds=[1,2,83,100,1000000,1000000000,17,1000000]) for s in [0,1,0xffffffff,202610292314,141000000]]
    js="const s=JSON.parse(process.argv[1]);console.log(JSON.stringify(s.map(q=>{let x=q.seed>>>0;return q.bounds.map(n=>{x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n);});})));"
    reference=json.loads(subprocess.check_output(['node','--single-threaded','--v8-pool-size=1','-e',js,json.dumps(spec)],text=True))
    port=[]
    for s in spec:
        r=M.RNG(s['seed']);port.append([r.below(n) for n in s['bounds']])
    assert port==reference
    checks=[]
    for p in selected:
        M.check_packet(p['key'],p['pt'],p['S'])
        base=M.baseline(p['trial'],books)
        assert M.digest(base['pt'])==p['baseline_source_hash'],('baseline',p['trial'])
        assert base['events']==p['baseline_events']
        edited=M.edit_source(base,p['trial'],books,3 if p['id']=='TB3' else 6,121000000)
        for field in ['pt','edits','structural_attempts','rejections']:
            assert edited[field]==p[field],('edit plan',p['id'],p['trial'],field)
        checks.append(dict(id=p['id'],trial=p['trial'],language=p['language'],cipher_replay=True,inverse_scatter=True,
                           key_law_transcripts=True,baseline_and_BE_seed_replay=True))
    replayed=[{k:p[k] for k in ['id','trial','S']} for p in selected]
    detect('precheck',replayed)
    errors=[]
    for p,d,receipt in zip(selected,replayed,checks):
        assert p['H']==d['H'],('detector',p['trial'])
        s=V.score(p)
        historical=scores[p['id'],p['trial']]
        assert set(s)==set(historical),(set(s)^set(historical))
        own_errors=compare(s,historical)
        errors+=own_errors
        v=V.onset(p['S'])
        for k in p['values']:
            if k in ['C6','b']:
                compare(V.scalar_values(p['S'],p['H'])[k],p['values'][k],k,errors)
            else:
                assert v[k]==p['values'][k],(k,p['id'],p['trial'])
        receipt.update(all_saved_fields=True,detector_exact=True,max_scalar_error=max(own_errors,default=0))
    # Fixed elementary controls: first mismatch is not a return, only subsequent
    # aligned lags count; short bodies truncate opportunities; no-prefix excluded.
    tiny=[[0,1,2,3,4,5],[0,7,2,8,4,5]]
    v=V.onset(tiny)
    assert v['S2']==3 and v['bins']==[3,0,0,0,0] and v['E8']==1 and v['rows'][0]['distances']==[1,3,4]
    assert V.onset([[0,1],[2,1]])['S2']==0
    assert V.pearson([0,0,1],3)==2
    empty=V.structure([[] for _ in range(9)],[])
    assert empty['closures']==0 and empty['closure_status']=='EXACT' and all(x is False for x in empty['hits'].values())
    result=dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol_sha256=pin(OUT/'PROTOCOL.json')['sha256'],
                saved_packets=16,per_arm=dict(TB3=8,TB6=8),decoded_characters=16*1027,all_saved_score_fields_compared=True,
                max_error=max(errors,default=0),numeric_comparisons=len(errors),RNG_vectors=40,
                fixed_onset_mask_empty_structure_controls=True,saved_bulk=protocol['replay']['saved'],
                implementation_pins=[pin(OUT/f) for f in ['model.py','metrics.py','run.py','detector.cjs']],checks=checks)
    write('PRECHECK_PASS.json',result);seal('PRECHECK_PASS.json')
    clock('stage2 complete pre-draw replay and all controls PASS checkpoint; receipt hashed')

def generate(stage,base,n,arms):
    protocol=verify(True)
    if stage=='confirm':
        assert read('PILOT.json')['pass_gate']
        assert pin(OUT/'PILOT.json')['sha256']==(OUT/'PILOT.json.sha256').read_text().strip()
    books=M.load_books(protocol['books'])
    clock('stage '+stage+' before first fresh draw; precheck hash verified')
    packets=[]
    for index,trial in enumerate(balanced(base,n)):
        base_source=M.baseline(trial,books)
        key=M.make_key(len(base_source['alphabet']),trial)
        M.validate_key(key)
        for arm in arms:
            if arm=='T0':
                edit=dict(pt=base_source['pt'],edits=[],structural_attempts=1,rejections=dict(opening_tree=0,doubles=0))
            else:
                edit=M.edit_source(base_source,trial,books,accept=lambda pt:all(all(x!=y for x,y in zip(s,s[1:])) for s in [M.encode(key,p) for p in pt]))
            S=[M.encode(key,p) for p in edit['pt']]
            M.check_packet(key,edit['pt'],S)
            packets.append(dict(id=arm,trial=trial,stage=stage,key=key,S=S,book=base_source['book'],language=base_source['book']['language'],
                                baseline_source_hash=M.digest(base_source['pt']),source_hash=M.digest(edit['pt']),key_hash=M.digest(key),
                                baseline_events=base_source['events'],roundtrip_characters=1027,**edit))
        if (index+1)%16==0:
            clock(stage+' generated checkpoint '+str(index+1))
    detect(stage,packets)
    packet_file=GEN/(stage+'_packets.jsonl')
    with packet_file.open('x') as f:
        for p in packets:
            f.write(json.dumps(p,separators=(',',':'),ensure_ascii=False)+'\n')
    scored=[]
    with (GEN/(stage+'_scores.jsonl')).open('x') as f:
        for index,p in enumerate(packets):
            s=V.score(p)
            assert all(s[k] is not None for k in [*constants(),'S2','E8','C6'])
            scored.append(s)
            f.write(json.dumps(s,separators=(',',':'))+'\n')
            if (index+1)%32==0:
                clock(stage+' scored checkpoint '+str(index+1))
    write(stage.upper()+'_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),precheck=pin(OUT/'PRECHECK_PASS.json'),
          packets=pin(packet_file),scores=pin(GEN/(stage+'_scores.jsonl')),n=len(packets),mechanical_checks=len(packets),
          roundtrip_characters=len(packets)*1027,guard_firings=0,doubles=0))
    return scored

def pilot():
    verify(True)
    clock('stage3 binding pilot before')
    data=generate('pilot',141020000,32,['T0','TB3'])
    from scipy.stats import mannwhitneyu,binomtest
    a=[x for x in data if x['id']=='TB3'];b=[x for x in data if x['id']=='T0']
    mw=mannwhitneyu([x['E8'] for x in a],[x['E8'] for x in b],alternative='less',method='asymptotic',use_continuity=True)
    diffs=[x['E8']-y['E8'] for x,y in zip(a,b)]
    nonzero=[d for d in diffs if d!=0]
    sign=binomtest(sum(d<0 for d in nonzero),len(nonzero),alternative='greater')
    summaries={arm:V.summarize([x for x in data if x['id']==arm],constants()) for arm in ['T0','TB3']}
    structure=all(s['pass_'] for arm in summaries.values() for s in arm['structure'].values())
    passed=mw.pvalue<.01 and structure and statistics.median(x['b'] for x in a)>=95
    write('PILOT.json',dict(pass_gate=bool(passed),n_per_arm=32,MW=dict(U=float(mw.statistic),p=float(mw.pvalue),alternative='TB3<T0',method='asymptotic tie/continuity corrected'),
          paired_sign=dict(negative=sum(d<0 for d in nonzero),positive=sum(d>0 for d in nonzero),ties=len(diffs)-len(nonzero),p=float(sign.pvalue),descriptive_only=True),
          summaries=summaries,structure_pass=structure,precheck=pin(OUT/'PRECHECK_PASS.json'),seal=pin(OUT/'PILOT_SEAL.json')))
    seal('PILOT.json')
    clock('stage3 binding pilot '+('PASS' if passed else 'STOP')+' checkpoint')

def confirm():
    verify(True)
    assert read('PILOT.json')['pass_gate']
    clock('stage4 fresh confirmation before')
    data=generate('confirm',141200000,256,['TB3'])
    overall=V.summarize(data,constants())
    languages={lang:V.summarize([x for x in data if x['language']==lang],constants()) for lang in ['en','fi']}
    strict=overall['onset_corner']>=10 and overall['corner']>=160 and overall['triple']>=120 and overall['JOINT']
    lead=overall['onset_corner']>=5 and overall['JOINT']
    verdict='REPLICATED' if strict else 'WEAKER' if lead else 'DISCREPANCY'
    failed=[]
    if not strict:
        for k,cut in [('onset_corner',10),('corner',160),('triple',120)]:
            if overall[k]<cut:failed.append(k)
        if not overall['JOINT']:failed.append('pooled JOINT')
    write('CONFIRM.json',dict(reading=verdict,components_below_replication=failed,overall=overall,per_language=languages,
          books=dict(CounterBook(data)),accepted=256,opening_tree_rejects=sum(x['rejections']['opening_tree'] for x in data),
          double_rejects=sum(x['rejections']['doubles'] for x in data),lag_eye_counts=[4,11,17,34,17],lag_eye_opportunities=[144,144,288,576,1152],
          lag_eye_rates=[4/144,11/144,17/288,34/576,17/1152],seal=pin(OUT/'CONFIRM_SEAL.json')))
    clock('stage4 confirmation '+verdict+' checkpoint')

def CounterBook(data):
    from collections import Counter
    return sorted(Counter(str(x['book']['id']) for x in data).items())

def finish():
    protocol=verify(True)
    clock('closeout verification before')
    files=sorted(p for p in GEN.iterdir() if p.is_file())
    write('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in files],regeneration='See REPRODUCE.md; ignored generated data, no Eye data.'))
    write('VALIDATION.json',dict(status='PASS',precheck=pin(OUT/'PRECHECK_PASS.json'),
                               fresh_packets=read('PILOT_SEAL.json')['n']+(read('CONFIRM_SEAL.json')['n'] if (OUT/'CONFIRM_SEAL.json').exists() else 0),
                               frozen_pins_unchanged=True,all_new_packets_key_law_openings_inverse_scatter_roundtrip=True,
                               no_new_post_draw_controls=True,no_Eye_access=True,no_fitted_recovery=True,
                               notes='No fresh random validation/control cohorts: all controls precede first pilot draw; mechanical assertions applied to every new packet.'))
    clock('closeout verification complete checkpoint')

if __name__=='__main__':
    priority=dict(requested_nice=10)
    try:
        priority['actual_nice']=os.nice(10)
    except OSError as e:
        priority['unavailable']=str(e)
    with (OUT/'PRIORITY.jsonl').open('a') as f:
        f.write(json.dumps(dict(stage=sys.argv[1],**priority))+'\n')
    try:
        dict(freeze=freeze,replay=replay,pilot=pilot,confirm=confirm,finish=finish)[sys.argv[1]]()
    except Exception as e:
        q=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),stage=sys.argv[1],exception=repr(e),fresh_draws_present=(GEN/'pilot_packets.jsonl').exists())
        with (OUT/'FAILURES.jsonl').open('a') as f:
            f.write(json.dumps(q)+'\n')
        raise
