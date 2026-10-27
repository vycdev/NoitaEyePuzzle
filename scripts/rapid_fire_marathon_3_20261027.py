"""Marathon 3: bounded, exposed-data Tier 1 screens; no unknown-key recovery.

Run setup, prepare, then run ID (each <=600 seconds), then report.
All writes are confined to the dedicated worktree. Standard library only.
"""
from __future__ import annotations
import argparse, collections, ctypes, datetime as dt, hashlib, itertools, json
import math, os, random, re, statistics, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/rapid_fire_marathon_3_20261027'
GEN = OUT/'generated'
MAIN = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
START = '2026-10-27T19:28:43.225105+00:00'
SEED = 20261027192843
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS = [98,102,117,101,136,123,118,119,113]
CUT = [24,24,24,5,9,5,20,20,20]
B = 1023
TRAIN = 128
sys.dont_write_bytecode = True
for d in ['tmp','pip-cache']:(GEN/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1')

# Exactly five ideas from each requested persona. Priority is a subjective
# cheapness/plausibility ordering, not a posterior probability.
# ID, persona, hypothesis, test/control, overlap pattern, disposition.
CATALOG = [
 ('C1','classical cryptanalyst','The time-reversed bodies have an overlooked structural anomaly.','Unchanged 248-feature battery on reversed c1 streams; identically transformed Euler controls.','time.revers|reversed.bod|anomaly scan','RUN'),
 ('C2','classical cryptanalyst','Paired E/W sheets form one continuous stream.','248 features on EW and WE concatenations plus E5; identical dependent construction in every null.','concatenat|no reset|anomaly scan','RUN'),
 ('C3','classical cryptanalyst','The lag83 excess is localized to particular message pairs.','Pair-count concentration conditional on total carrier count; Euler matched null.','lag83|carrier|cycle view','RUN'),
 ('C4','classical cryptanalyst','The common cipher clock is anchored at the ends.','Right-aligned cross-sheet repeat spectrum at offsets0..83; max standardized statistic versus Euler.','terminal.*align|end.*align|lag83','RUN'),
 ('C5','classical cryptanalyst','Reciprocal field coordinates reveal small steps.','Already completed marathon2 C02 literal reciprocal derivative.','reciprocal|C02','DUPLICATE'),
 ('D1','puzzle-hunt designer','The nine lengths or their differences spell an instruction.','Literal A1Z26 lengths, lengths minus83, signed/absolute adjacent differences; retain invalids; length-order null.','length|H08|A1Z26','RUN'),
 ('D2','puzzle-hunt designer','Header values encode the message length.','Maximum absolute rank correlation of length with c0, header sum, and header sum mod83; permute lengths.','length|header|dimension','RUN'),
 ('D3','puzzle-hunt designer','Joining native partners completes a repeated phrase across the seam.','Longest seam-crossing literal motif4..12 also occurring away from that seam; Euler null.','seam|concatenat|isomorph','RUN'),
 ('D4','puzzle-hunt designer','Four E/W equality bits are bytes.','Marathon2 H03 already tested and diagnosed opening dependence.','equality.byte|H03','DUPLICATE'),
 ('D5','puzzle-hunt designer','Two trailing glyphs supply a checksum.','October23 wrapper and marathon1 Fletcher tests already cover this proposal.','checksum|Fletcher|trailer','DUPLICATE'),
 ('M1','Finnish developer/card magician','The header sets a ring-clock offset.','Use literal +/-c0 clock offsets and compare same-clock label collision rate to zero offset; common-label null.','header.*offset|c0.*cut|ring','RUN'),
 ('M2','Finnish developer/card magician','The first body glyph sets the ring-clock offset.','Use literal +/-c16 clock offsets outside shared openings; common-label null.','first.*offset|first.body|ring','RUN'),
 ('M3','Finnish developer/card magician','Lag83 carriers are tied to physical packet seams.','Carrier endpoints within one event of a26-trigram seam; independent uniform seam-phase nulls.','seam|lag83|packet','RUN'),
 ('M4','Finnish developer/card magician','Josephus dealing supplies the letter action.','Known6380 complete count-out keys already fail.','Josephus|6380','DUPLICATE'),
 ('M5','Finnish developer/card magician','A Mnemonica83 stack is the starting pack.','October23 finite memorized-stack menu already complete.','Mnemonica|memorized','DUPLICATE'),
 ('A1','mathematician','Four consecutive labels preserve a small projective invariant.','F83 cross-ratio collision concentration, zero denominators retained as a separate value; common-label null.','cross.ratio|projective|Moebius','RUN'),
 ('A2','mathematician','Labels occupy hidden small clock classes.','Label/time mutual information at periods2..13 after shared openings; whole-menu Euler null.','clock.*mutual|time.*residue|periodic','RUN'),
 ('A3','mathematician','Lag83 carriers have a consistent east-to-west direction.','Maximum absolute signed orientation imbalance across native E/W pairs; Euler null.','lag83|carrier|east.*west','RUN'),
 ('A4','mathematician','Paired sheets balance each others card inventories.','Centered83-bin histogram covariance in four native pairs; random role matching null.','histogram.*pair|complement|frequency','RUN'),
 ('A5','mathematician','All letter actions commute.','October24 supplied passage commutators already refute this conditional proposal.','commut|abelian','DUPLICATE'),
 ('S1','transcription skeptic','East and west bodies use opposite time directions.','Reverse east c1 streams only; unchanged248 features and transformed Euler controls.','revers|mirror|A82','RUN'),
 ('S2','transcription skeptic','A one-event registration slip hides cross-sheet agreement.','Best +/-1 aligned repeat improvement over zero for each pair outside openings; Euler null.','off.by.one|shift|adjacent','RUN'),
 ('S3','transcription skeptic','Rare glyph errors accumulate in the incomplete final row pair.','Singleton-label enrichment in last physical26-event chunk versus equal preceding chunk; Euler null.','singleton.*row|transcrip|row.end','RUN'),
 ('S4','transcription skeptic','Mirroring position and gaze reveals an overlay.','A82 physical reflection/gaze menu already tested.','A82|overlay reflection','DUPLICATE'),
 ('S5','transcription skeptic','Alternating physical rows should be read backwards.','A70 readout menu already tested.','A70|alternating rows','DUPLICATE'),
 ('P1','Lua/C++ programmer','A shuffled83 table and one game-style RNG draw per letter produce all main fingerprints.','128 natural EN/FI packets; nonzero random rank-plus-letter ring steps; compare248-feature distance and no-doubles to ordinary no-hold controls.','RNG|seeded.deck|finite.memory','RUN'),
 ('P2','Lua/C++ programmer','Swap the emitted card to top and RNG-shuffle the tail after each letter.','128 natural EN/FI packets; supplied seed and read ranks; exact decode/reencode;248-feature calibration versus ordinary no-hold controls.','clock.shuffle|full.XGAK|RNG','RUN'),
 ('P3','Lua/C++ programmer','The header is a literal RNG seed for a progressive83 table.','PM descending Fisher-Yates, seed c0 or header sum, EN27/FI30 ordinal/codepoint books, c1/body16 frames, two clock timings; exact supplied-text controls.','header.*seed|RNG|progressive','RUN'),
 ('P4','Lua/C++ programmer','The labels are consecutive game RNG outputs.','A73 and A81 complete direct/rejection sampler history tests already done.','A73|A81|consecutive','DUPLICATE'),
 ('P5','Lua/C++ programmer','Byte overflow before modulo83 explains the state update.','Marathon2 P05 exact wrap128/256 update already complete.','P05|byte.*overflow|wrap256','DUPLICATE'),
]

def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():
    v=ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v)):raise OSError('awake clock')
    return v.value/1e7
def write(name,v):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,separators=(',',':'));f.write('\n')
def read(name):return json.loads((OUT/name).read_bytes())
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    p=OUT/'CLOCK.jsonl';now=awake();epoch=time.time()
    if p.exists():
        first=json.loads(p.read_text().splitlines()[0]);active=first['active_seconds']+now-first['awake'];gap=epoch-first['epoch']-(now-first['awake'])
    else:active=epoch-dt.datetime.fromisoformat(START).timestamp();gap=0
    row=dict(stage=stage,utc=stamp(),awake=now,epoch=epoch,active_seconds=active,wall_minus_awake_seconds=max(0,gap),remaining_seconds=12600-active)
    with p.open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
    if active>=12600:raise TimeoutError('3.5 hour measured awake cap')
    return row
def ledger(ident,pattern):
    paths=['notes/IDEAS.md','notes/RAPID_FIRE_MARATHON_20261025.md','notes/RAPID_FIRE_MARATHON_2_20261025.md','notes/AGENT_ONLY_DIRECTIONS_20261024.md']
    hits=[]
    for p in paths:
        for n,line in enumerate((ROOT/p).read_text(encoding='utf8').splitlines(),1):
            if re.search(pattern,line,re.I):hits.append(dict(path=p,line=n,text=line[:420]))
    return dict(checked_utc=stamp(),query=pattern,total_hits=len(hits),hits=hits[:30],ledger_sha256=pin(ROOT/'notes/IDEAS.md')['sha256'],note='Semantic scope review in CATALOG; a match is not automatically an exact duplicate.')

def setup():
    start=clock('Scope start; conservative UTC start includes prior reading')
    rows=[]
    for ident,persona,hyp,test,pat,disp in CATALOG:
        rows.append(dict(id=ident,persona=persona,hypothesis=hyp,test=test,disposition=disp,overlap=ledger(ident,pat),priority=len(rows)+1))
    assert len(rows)==30 and sum(r['disposition']=='RUN' for r in rows)==20
    write('CATALOG.json',rows)
    paths=['AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json','research-map.html',
           'notes/RAPID_FIRE_MARATHON_20261025.md','notes/RAPID_FIRE_MARATHON_2_20261025.md','notes/AGENT_ONLY_DIRECTIONS_20261024.md',
           'scripts/anomaly_scan_20261025.cjs','scripts/near_class_cycle_screen_20261026.cpp','scripts/tier1_engine_rng.py',
           'scripts/rapid_fire_marathon_3_20261027.py','scripts/rapid_fire_marathon_3_20261027.cjs']
    write('SCOPE.json',dict(start_utc=START,clock=start,cap_awake_seconds=12600,cap_per_idea_seconds=600,workers=1,subagents=0,
        baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        preserved_and_source_pins=[pin(ROOT/p) for p in paths],
        target_input='data/derived/messages.json; public previously exposed nine-message packet; no holdout claim',
        public_corpora=[str(MAIN/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json') for lang in ['en','fi']],
        owned=['scripts/rapid_fire_marathon_3_20261027.py','scripts/rapid_fire_marathon_3_20261027.cjs','notes/RAPID_FIRE_MARATHON_3_20261027.md','notes/pending/marathon3_IDEAS_ROWS.md','results/rapid_fire_marathon_3_20261027/'],
        restrictions='Worktree-only writes/temp/cache; exact-path main reads; no private fixture/historical answer/game/saves/login/download/install/contact/external posting/process intervention/settings/power or event logs. Requested branch push only.',
        gate='No fitted unknown-key Eye campaigns or recovery-gate credit; no gate protocol or actual-input search is prepared.'))
    write('PROTOCOL.json',dict(frozen_utc=stamp(),seed=SEED,nulls=B,reference_nulls=TRAIN,
        framing='S=c1 onward, including15 shared header events. body16=S[15:]. CRIB cuts exclude shared openings. Header=c0..c15. Physical26-event chunks indexed with c0 at index0.',
        euler='Independent Wilson directed last-exit arborescence plus shuffled remaining exits, exact suffix directed-bigram multisets and endpoints at CUT-1. Keep S[:CUT-1], so all opening characters and their outgoing boundary edge are fixed; each entire S preserves counts, no doubles and exact known opening lengths. Uniform conditional Euler trails, with parallel-edge weighting.',
        feature_battery='Import unchanged scripts/anomaly_scan_20261025.cjs features:248 names; no threshold/feature tuning. First128 independent nulls set means/SD; max absolute standardized deviation across variable columns. Compare to1023 other nulls. Zero-variance columns are listed separately; differing target yields infinite score.',
        tails='Inclusive add-one upper tail; max across all settings/columns within idea using independent128 reference scales when vector valued. Bonferroni20 across selected ideas, including exact/literal screens conservatively. Numerical leads stay UNCLEAR pending independent structural/predictive evidence; no statistical p alone earns SIGNAL.',
        controls='Euler invariants checked on every draw; finite tiny Euler distribution audit; synthetic arithmetic/rank/registration/cross-ratio controls before target statistics. Labels/nulls shared across ideas only for efficiency; dependence acknowledged.',
        limitations='All nine targets and familiar structure already exposed. P1/P2 are finite prior calibration, not mechanism exclusion; same natural-source law and ordinary no-hold nulls. P3 is literal fixed given settings only. No output is projected into language.'))
    print(json.dumps(clock('Catalog and protocol frozen before target read')))

class Euler:
    def __init__(self,s):
        self.s=s;self.root=s[-1];self.adj=collections.defaultdict(list)
        for a,b in zip(s,s[1:]):self.adj[a].append(b)
        self.verts=sorted(set(s))
    def draw(self,r):
        done={self.root};last={}
        for u in self.verts:
            if u in done:continue
            path=[];where={};v=u;steps=0
            while v not in done:
                steps+=1
                if steps>2000000:raise TimeoutError('Wilson cap')
                if v in where:
                    k=where[v]
                    for w in path[k:]:del where[w]
                    path=path[:k]
                where[v]=len(path);path.append(v);last[v]=r.choice(self.adj[v]);v=last[v]
            done.update(path)
        order={}
        for v in self.verts:
            z=self.adj[v].copy()
            if v!=self.root:z.remove(last[v])
            r.shuffle(z)
            if v!=self.root:z.insert(0,last[v])
            order[v]=z
        out=[self.s[0]];v=out[0]
        while order[v]:v=order[v].pop();out.append(v)
        assert len(out)==len(self.s) and out[-1]==self.root
        assert collections.Counter(zip(out,out[1:]))==collections.Counter(zip(self.s,self.s[1:]))
        return out

def prepare():
    clock('Before shared null preparation')
    assert (OUT/'PROTOCOL.json').exists()
    # Synthetic controls are deliberately readable, supplied fixtures, not answers.
    r=random.Random(SEED);tiny=[0,1,0,2,0,1,2,0];sam=Euler(tiny)
    hist=collections.Counter(tuple(sam.draw(r)) for _ in range(12000))
    possible=set(itertools.permutations(tiny[1:-1]))
    possible={tuple([tiny[0],*x,tiny[-1]]) for x in possible if collections.Counter(zip([tiny[0],*x],[*x,tiny[-1]]))==collections.Counter(zip(tiny,tiny[1:]))}
    assert set(hist)==possible
    chi=sum((v-12000/len(hist))**2/(12000/len(hist)) for v in hist.values())
    assert chi<4*len(hist)
    assert crossratio([0,1,2,3])==crossratio([7,12,17,22])
    assert rankcorr([1,2,3],[9,8,7])==-1
    assert rankcorr([1,1,1],[2,3,4])==0
    d=json.loads((ROOT/'data/derived/messages.json').read_bytes())
    assert pin(ROOT/'data/derived/messages.json')['sha256']=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    S=[d['messages'][n]['values'][1:] for n in NAMES];headers=[d['messages'][n]['values'][:16] for n in NAMES]
    assert list(map(len,S))==LENGTHS
    ss=[Euler(x[k-1:]) for x,k in zip(S,CUT)]
    packets=[]
    for b in range(B+TRAIN):
        if b%64==0:clock(f'Null preparation {b}/{B+TRAIN}')
        packets.append([x[:k-1]+sam.draw(r) for x,k,sam in zip(S,CUT,ss)])
    write('generated/PACKETS.json',dict(S=S,headers=headers,nulls=packets))
    write('CONTROLS.json',dict(status='PASS',tiny_euler_draws=12000,tiny_space=len(hist),tiny_chi2=chi,
        exact_bigram_audits=9*len(packets)+12000,unique_packets=len({json.dumps(x) for x in packets}),
        input_pin=pin(ROOT/'data/derived/messages.json'),clock=clock('Shared null checkpoint')))
    print(json.dumps(read('CONTROLS.json')))

def mean(a):return statistics.fmean(a) if a else 0
def collision(a):
    h=collections.Counter(a);n=len(a)
    return sum(v*(v-1) for v in h.values())/(n*(n-1)) if n>1 else 0
def rankcorr(x,y):
    def ranks(a):
        s=sorted(a);return [mean([i for i,v in enumerate(s) if v==q]) for q in a]
    x,y=ranks(x),ranks(y);mx,my=mean(x),mean(y)
    den=math.sqrt(sum((v-mx)**2 for v in x)*sum((v-my)**2 for v in y))
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/den if den else 0
def crossratio(x):
    a,b,c,d=x;den=((a-d)*(b-c))%83
    return ((a-c)*(b-d)*pow(den,-1,83))%83 if den else 83
def carriers(S):
    by=collections.defaultdict(list)
    for i,x in enumerate(S):
        for t in range(CUT[i],len(x)):by[x[t]].append((i,t))
    return [(i,t,j,u) for ev in by.values() for (i,t),(j,u) in itertools.combinations(ev,2) if abs(t-u)==83]
def countoff(S,offsets,mod=False):
    hits=opp=0
    for i,j in itertools.combinations(range(9),2):
        d=offsets[i]-offsets[j]
        for t in range(CUT[i],len(S[i])):
            u=(t+d)%83 if mod else t+d
            if CUT[j]<=u<len(S[j]):opp+=1;hits+=S[i][t]==S[j][u]
    return hits/opp if opp else 0,hits,opp
def offset_gain(S,offsets):
    base=countoff(S,[0]*9)[0]
    rows=[countoff(S,[sgn*x for x in offsets]) for sgn in [1,-1]]
    return [x[0]-base for x in rows],dict(baseline=base,signed_rates=rows,offsets=offsets)
def metrics(ident,S,headers,aux=None):
    if ident=='C3':
        h=collections.Counter((i,j) for i,t,j,u in carriers(S));n=sum(h.values());v=sum(q*(q-1) for q in h.values())/(n*(n-1)) if n>1 else 0
        return [v],dict(total=n,pair_counts={f'{NAMES[i]}/{NAMES[j]}':q for (i,j),q in h.items()})
    if ident=='C4':
        out=[]
        for off in range(84):
            hits=opp=0
            for i,j in itertools.combinations(range(9),2):
                signs=[1] if off==0 else [1,-1]
                for sgn in signs:
                    d=len(S[j])-len(S[i])+sgn*off
                    for t in range(CUT[i],len(S[i])):
                        u=t+d
                        if CUT[j]<=u<len(S[j]):opp+=1;hits+=S[i][t]==S[j][u]
            out.append(hits/opp if opp else 0)
        return out,dict(zero_rate=out[0],columns=84)
    if ident=='D1':
        lens=aux or LENGTHS;body=[n-15 for n in lens];seqs=[]
        for v in [lens,body]:
            seqs.extend([v,[n-83 for n in v]])
        diff=[b-a for a,b in zip(lens,lens[1:])];seqs.extend([diff,[abs(x) for x in diff]])
        seqs=list({tuple(x) for s in seqs for x in [s,s[::-1]]})
        rows=[dict(numbers=list(x),text=''.join(chr(64+n) if 1<=n<=26 else '?' for n in x),valid=sum(1<=n<=26 for n in x),invalid=sum(not 1<=n<=26 for n in x)) for x in sorted(seqs)]
        return [max(x['valid']/len(x['numbers']) for x in rows)],dict(readings=rows,complete=sum(x['invalid']==0 for x in rows))
    if ident=='D2':
        lens=aux or LENGTHS;cov=[[h[0] for h in headers],[sum(h) for h in headers],[sum(h)%83 for h in headers]]
        vals=[abs(rankcorr(lens,x)) for x in cov]
        return [max(vals)],dict(correlations=vals,header_covariates=cov)
    if ident=='D3':
        best=0;witness=None
        for i in range(0,8,2):
            for a,b in [(i,i+1),(i+1,i)]:
                joined=S[a]+S[b];seam=len(S[a])
                for size in range(4,13):
                    for begin in range(seam-size+1,seam):
                        w=joined[begin:begin+size]
                        for k,x in enumerate(S):
                            for at in range(CUT[k],len(x)-size+1):
                                if x[at:at+size]==w and size>best:best=size;witness=[a,b,begin,k,at]
        return [best],dict(max_length=best,witness=witness)
    if ident in ['M1','M2']:
        offsets=([h[0] for h in headers] if ident=='M1' else [s[15] for s in S])
        return offset_gain(S,offsets)
    if ident=='M3':
        ev=[(i,t) for i,t,j,u in carriers(S) for i,t in [(i,t),(j,u)]]
        phase=aux or [0]*9
        hit=sum((t+1+phase[i])%26 in [0,1,25] for i,t in ev)
        return [hit/max(1,len(ev))],dict(endpoints=len(ev),near_seam=hit)
    if ident=='A1':
        vals=[crossratio(x[t:t+4]) for i,x in enumerate(S) for t in range(CUT[i],len(x)-3)]
        return [collision(vals)],dict(quadruples=len(vals),denominator_zero=vals.count(83),distinct=len(set(vals)))
    if ident=='A2':
        vals=[]
        for period in range(2,14):
            h=collections.Counter((x[t],t%period) for i,x in enumerate(S) for t in range(CUT[i],len(x)));a=collections.Counter();b=collections.Counter();n=sum(h.values())
            for (v,t),q in h.items():a[v]+=q;b[t]+=q
            vals.append(sum(q/n*math.log(q*n/(a[v]*b[t])) for (v,t),q in h.items()))
        return vals,dict(periods=list(range(2,14)),mutual_information=vals)
    if ident=='A3':
        ev=carriers(S);counts=[]
        for i in range(0,8,2):
            plus=sum(a==i and b==i+1 and u>t for a,t,b,u in ev);minus=sum(a==i and b==i+1 and t>u for a,t,b,u in ev)
            counts.append([plus,minus])
        return [max(abs(a-b) for a,b in counts)],dict(native_pair_signed_counts=counts)
    if ident=='A4':
        pairs=aux or [(0,1),(2,3),(4,5),(6,7)]
        h=[collections.Counter(x[15:]) for x in S];vals=[]
        for i,j in pairs:
            n,m=sum(h[i].values()),sum(h[j].values())
            vals.append(sum((h[i][v]/n-1/83)*(h[j][v]/m-1/83) for v in range(83)))
        return [-mean(vals)],dict(mean_centered_covariance=mean(vals),pair_values=vals,pairs=pairs)
    if ident=='S2':
        gain=0;rows=[]
        for i,j in itertools.combinations(range(9),2):
            vals=[]
            for off in [-1,0,1]:
                pairs=[(S[i][t],S[j][t+off]) for t in range(CUT[i],len(S[i])) if CUT[j]<=t+off<len(S[j])]
                vals.append(sum(a==b for a,b in pairs)/len(pairs))
            g=max(vals)-vals[1];gain+=g;rows.append(g)
        return [gain],dict(sum_rate_improvement=gain,pair_gains=rows)
    if ident=='S3':
        hits=opp=bh=bo=0
        for x in S:
            c=collections.Counter(x);last_start=((len(x))//26)*26-1
            # x[t] is canonical c[t+1]; last partial physical row-pair.
            if last_start>=len(x):last_start-=26
            tail=x[max(15,last_start):];n=len(tail);previous=x[max(15,last_start-n):last_start]
            hits+=sum(c[v]==1 for v in tail);opp+=len(tail);bh+=sum(c[v]==1 for v in previous);bo+=len(previous)
        return [hits/max(opp,1)-bh/max(bo,1)],dict(tail_singletons=hits,tail_events=opp,previous_singletons=bh,previous_events=bo)
    raise ValueError(ident)

def standardize(target,reference,samples):
    mu=[mean(v) for v in zip(*reference)];sd=[statistics.pstdev(v) for v in zip(*reference)]
    def zrow(row):return [abs((v-m)/s) if s>1e-12 else (0 if abs(v-m)<1e-12 else 1e12) for v,m,s in zip(row,mu,sd)]
    z=zrow(target);scores=[max(zrow(x)) for x in samples];value=max(z);ge=sum(x>=value-1e-10 for x in scores)
    return dict(score=value,p=(ge+1)/(len(samples)+1),ge=ge,draws=len(samples),winning_column=z.index(value),
        reference_mean=mu,reference_sd=sd,target=target,null_score_mean=mean(scores),null_score_max=max(scores),zero_variance_columns=[j for j,s in enumerate(sd) if s<=1e-12])

def run(ident):
    row=next(x for x in CATALOG if x[0]==ident);assert row[-1]=='RUN'
    before=clock('Before idea '+ident)
    write(ident+'_START.json',dict(clock=before,ledger_check=ledger(ident,row[4]),scope=row[3]))
    p=read('generated/PACKETS.json');S,headers=p['S'],p['headers'];r=random.Random(SEED+sum(map(ord,ident)))
    if ident in ['C1','C2','S1','P1','P2','P3']:
        result=subprocess.run(['node',str(ROOT/'scripts/rapid_fire_marathon_3_20261027.cjs'),ident],cwd=ROOT,capture_output=True,text=True,timeout=570)
        assert result.returncode==0,result.stderr
        value=read('generated/'+ident+'_RESULT.json')
    else:
        target,detail=metrics(ident,S,headers);vals=[]
        for b,null in enumerate(p['nulls']):
            if b%128==0:
                assert awake()-before['awake']<570,'per-idea cap'
                clock(f'{ident} null {b}')
            aux=None;ss=null;hh=headers
            if ident in ['D1','D2']:
                aux=LENGTHS.copy();r.shuffle(aux);ss=S
            elif ident in ['M1','M2','A1']:
                perm=list(range(83));r.shuffle(perm);ss=[[perm[v] for v in x] for x in S];hh=[[perm[v] for v in h] for h in headers]
            elif ident=='M3':aux=[r.randrange(26) for _ in S];ss=S
            elif ident=='A4':
                ids=list(range(9));r.shuffle(ids);aux=list(zip(ids[::2][:4],ids[1::2]));ss=S
            vals.append(metrics(ident,ss,hh,aux)[0])
        value=dict(detail=detail,statistic=standardize(target,vals[:TRAIN],vals[TRAIN:]),null='Euler' if ident not in ['D1','D2','M1','M2','M3','A1','A4'] else {'D1':'length permutation','D2':'length permutation','M1':'common label permutation','M2':'common label permutation','M3':'independent seam phases','A1':'common label permutation','A4':'random role matching'}[ident])
    end=clock('Checkpoint after idea '+ident);elapsed=end['awake']-before['awake'];assert elapsed<=600
    pval=value.get('statistic',{}).get('p')
    verdict='UNCLEAR' if pval is not None and pval*20<=.05 else 'NOTHING'
    if ident in ['P1','P2']:verdict='UNCLEAR' if value.get('plausible') else 'NOTHING'
    if ident=='P3':verdict='UNCLEAR' if value.get('complete_messages',0) else 'NOTHING'
    write(ident+'_RESULT.json',dict(id=ident,result=verdict,elapsed_awake_seconds=elapsed,clock=end,**value))
    print(json.dumps(dict(id=ident,result=verdict,seconds=elapsed,p=pval,detail=value.get('detail',value.get('summary')))))

def report():
    rows=read('CATALOG.json');results={r['id']:read(r['id']+'_RESULT.json') for r in rows if r['disposition']=='RUN'}
    def line(v):
        if 'summary' in v:return v['summary']
        st=v['statistic'];d=v['detail']
        brief={k:d[k] for k in d if k not in ['pair_gains','header_covariates','readings','mutual_information','signed_rates']}
        return f"p={st['p']:.6g}; Bonferroni20={min(1,20*st['p']):.6g}; {json.dumps(brief,separators=(',',':'))}"
    counts=collections.Counter(v['result'] for v in results.values())
    close=clock('Research and documentation checkpoint')
    summary=dict(candidates=30,duplicates=10,run=20,verdicts=dict(counts),readable_texts=0,signals=counts['SIGNAL'],gate_credit=0,clock=close)
    write('SUMMARY.json',summary)
    intro=["# Rapid-fire idea marathon 3 — October 27, 2026","",
        f"No readable plaintext or independently confirmed structural break was found. Thirty ideas from six personas produced twenty bounded tests: {counts['NOTHING']} NOTHING, {counts['UNCLEAR']} UNCLEAR, and zero SIGNAL; ten exact duplicates were discarded before execution.","",
        f"Owner/orchestrator Tier1, branch side/marathon3, dedicated worktree. Conservative UTC start {START}; 12,600-second measured awake cap includes preparation and closeout. Research checkpoint {close['active_seconds']:.3f} awake seconds. Every idea has a before-clock/ledger receipt and an after-clock checkpoint; longest computation {max(v['elapsed_awake_seconds'] for v in results.values()):.3f}s, below600s. One worker, no subagents. All nine targets and prior findings were exposed; this is a secondary screen, with no blind/held-out claim or fitted unknown key.","",
        "The ranking favors cheap structural discriminants over another key menu. Five candidates per persona were frozen in CATALOG.json before target measurement, together with the matched-null laws, feature schema, 600s cap, seeds and multiplicity rule in PROTOCOL.json. Candidate ordering is subjective; ten discarded ideas match exact old scopes. The unchanged 248-feature battery is reused as code, not redefined after the results.","",
        "| ID | Persona | Hypothesis | Test and control | Result and one numerical line |","| --- | --- | --- | --- | --- |"]
    for r in rows:
        v=results.get(r['id']);out=(v['result']+' — '+line(v)) if v else 'DUPLICATE — 0 new tests; prior scope recorded in catalog.'
        intro.append('| '+' | '.join(str(x).replace('|','/').replace('\n',' ') for x in [r['id'],r['persona'],r['hypothesis'],r['test'],out])+' |')
    intro.extend(['','The numerical screens use1023 matched draws plus128 independent reference draws for column scales. Max absolute standardized deviation controls the entire setting/feature menu within each idea; a conservative factor20 covers the selected ideas. P-values are conditional on the stated null, not probabilities that a cipher family is true. Common-label controls preserve all equalities, Euler controls preserve whole-message frequency/bigram inventories, opening relationships and endpoints, and role/length/phase controls preserve their specifically named quantities. These nulls answer different questions and their p-values are not interchangeable.','',
        'C2 uses nine derived streams: EW and WE for each of the four native pairs, followed by E5 alone. Reusing both orders deliberately creates dependence, reproduced in every control. It tests the joint derived construction, not a recovered message order. C1 and S1 reverse c1 event streams, keeping c0 as metadata; body16 is separately identified for offsets and literal P3 trials. C4 is a right-anchored collision spectrum, not a new key fit.','',
        'P1 and P2 are supplied-key simulations using independently sampled public EN/FI natural windows with the already known opening tree; their mixtures and ordinary no-hold controls are finite source/key priors. The PM16807 integer bucket implementation follows the earlier pinned current public RNG model; no claim of exact October engine identity or authored encoder is made. P3 enumerates literal header-derived seeds and complete fixed tables only; no unknown initial book, bank, coordinate permutation or keyword is fitted. Failed prefixes are not readable plaintext.','',
        'All writes, generated packets, temporary files and caches are confined to this worktree. Main-checkout corpus reads use two exact paths. No private fixture, historical answer, save, game process, login, download/install, contact, external research post, unrelated-process intervention, settings change, or power/event-log access occurred. AGENTS.md, README.md, IDEAS and research map are preserved. Pending ledger rows are supplied separately for the orchestrator. The exact-plaintext gate remains unchanged and earns zero credit.','',
        'Receipts: [catalog](../results/rapid_fire_marathon_3_20261027/CATALOG.json), [protocol](../results/rapid_fire_marathon_3_20261027/PROTOCOL.json), [controls](../results/rapid_fire_marathon_3_20261027/CONTROLS.json), [summary](../results/rapid_fire_marathon_3_20261027/SUMMARY.json). Per-idea START/RESULT files record scope, numerical details and clocks. Ignored generated files have size/hash manifests and exact reproduction commands.','',
        'NEXT: Independently test the most promising new structural prediction on fresh synthetic controls before any additional Eye key search.'])
    (ROOT/'notes/RAPID_FIRE_MARATHON_3_20261027.md').write_text('\n'.join(intro)+'\n',encoding='utf8')
    pending=['Thirty ideas from six viewpoints led to twenty short tests, with no readable message or confirmed structural break. The results narrow only the stated small recipes and statistical screens; the plaintext recovery gate remains unchanged.','','| Tier1 hypothesis | Expected observation / test | Verdict / numerical line |','| --- | --- | --- |']
    for r in rows:
        if r['id'] in results:
            v=results[r['id']];pending.append('| '+' | '.join(str(x).replace('|','/') for x in [r['hypothesis'],r['test'],v['result']+': '+line(v)])+' |')
    p=ROOT/'notes/pending/marathon3_IDEAS_ROWS.md';p.parent.mkdir(parents=True,exist_ok=True);p.write_text('\n'.join(pending)+'\n',encoding='utf8')
    files=[p for p in GEN.rglob('*') if p.is_file()]
    write('MANIFEST.json',dict(files=[pin(p) for p in files],regeneration='python scripts/rapid_fire_marathon_3_20261027.py setup; prepare; run ID for the20 RUN catalog entries; report. A new authorized time window/output location is required; receipts use exclusive creation.',dependencies='Python3 standard library and Node.js; no installation',seed=SEED))
    (OUT/'REPRODUCE.md').write_text('Run `python scripts/rapid_fire_marathon_3_20261027.py setup`, then `prepare`, then `run ID` for each RUN entry, then `report`. Scripts use exclusive receipt creation; choose a new owned output folder and authorized clock start for a reproduction. Node worker is invoked by the Python controller. Exact public corpus inputs and pins are in SCOPE / generated simulation receipts; all ignored outputs are in MANIFEST.\n',encoding='utf8')
    print(json.dumps(summary))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['setup','prepare','run','report']);ap.add_argument('identifier',nargs='?');args=ap.parse_args()
    {'setup':setup,'prepare':prepare,'run':lambda:run(args.identifier),'report':report}[args.stage]()
