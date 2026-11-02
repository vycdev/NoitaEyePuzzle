"""Single frozen finite C grid; no held-out score or cipher fitting."""
from finnish_v4_929_model import *
import itertools
Q=[0.,.005,.01];M=[0.,.05,.10,.20,.40,.80,1.60]
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finnish_gate_a30_20261102/generated/calibration.jsonl')
def run():
    checkpoint('stage1_calibration_before');t=time.monotonic()
    assert sha(R/'DESIGN_V4.md')==read(R/'DESIGN_V4_FREEZE.json')['sha256']
    # Inventory and implementation pinned before first score.
    write(R/'FEATURE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scores=0,
        inventory_sha256=hashlib.sha256('\n'.join(sorted(FUNCTION_WORDS)).encode()).hexdigest(),
        files={str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'scripts').glob('finnish_v4_929_*.py')},
        T_pins={n:sha(O/n) for n in ['text13662.txt','text13691.txt','lm30.npy','lex30.json']}))
    rows=[]
    with (G/'calibration_v4.jsonl').open('w') as out:
        for line in SRC.open():
            r=json.loads(line);f=features(r['plaintext'],r['features'])
            z={k:v for k,v in r.items() if k!='features'};z['features']=f
            out.write(canon(z)+'\n');rows.append(z)
            if len(rows)%512==0:print('C scored',len(rows),'seconds',round(time.monotonic()-t,2),flush=True)
            assert time.monotonic()-t<1600,'stage1 numerical budget'
    # Vectorized decisions; one numerical thread. Every threshold sort only once.
    nat={b:[i for i,r in enumerate(rows) if r.get('book')==b] for b in POOL}
    null={k:[i for i,r in enumerate(rows) if r['kind']==k] for k in KINDS[1:6]}
    fs=[r['features'] for r in rows]
    char=np.array([f['character'] for f in fs]);wc=np.array([f['word_cost'] for f in fs])
    fixed=np.array([f['repeat']>.07290076335877863 or f['ascending']>.7201550387596899 or f['numeric']>.30 for f in fs])
    grid=[]
    for mode,a,b,beta in itertools.product(MODES,AS,BS,BETAS):
        template=dict(mode=mode,a=a,b=b,beta=beta)
        ov=np.array([order(f,template) for f in fs])
        for q in Q:
            ix=int(q*255);hi=int((1-q)*255)
            quant={bid:(float(np.sort(char[ns])[ix]),float(np.sort(wc[ns])[hi]),float(np.sort(ov[ns])[ix])) for bid,ns in nat.items()}
            for margin in M:
                def thresholds(ids):return dict(character_floor=min(quant[v][0] for v in ids)-margin,word_ceiling=max(quant[v][1] for v in ids)+100*margin,order_floor=min(quant[v][2] for v in ids)-margin)
                rule={**template,**thresholds(POOL), 'q':q,'margin':margin}
                def mask(rule):return ~fixed&(char>=rule['character_floor'])&(wc<=rule['word_ceiling'])&(ov>=rule['order_floor'])
                ok=mask(rule)
                lobo={str(bid):int(np.sum(~mask(thresholds([v for v in POOL if v!=bid]))[ns])) for bid,ns in nat.items()}
                ac={k:int(np.sum(ok[ns])) for k,ns in null.items()}
                passes=ac['NONE']==0 and max(ac[k] for k in KINDS[2:6])<=1
                grid.append(dict(rule=rule,lobo_rejected=lobo,lobo_eligible=max(lobo.values())<=2,C_accepted=ac,mandatory_nulls_pass=passes))
    def key(z):
        rr=z['rule'];return (max(z['C_accepted'].values()),sum(z['C_accepted'].values()),max(z['lobo_rejected'].values()),sum(z['lobo_rejected'].values()),rr['margin'],MODES.index(rr['mode']),AS.index(rr['a']),BS.index(rr['b']),BETAS.index(rr['beta']),Q.index(rr['q']))
    eligible=[z for z in grid if z['lobo_eligible']]
    reachable=[z for z in eligible if z['mandatory_nulls_pass']]
    closest=min(eligible,key=key) if eligible else min(grid,key=lambda z:(max(z['lobo_rejected'].values()),sum(z['lobo_rejected'].values()),key(z)))
    chosen=min(reachable,key=key) if reachable else closest
    write(G/'grid.json',grid)
    rule=chosen['rule'];overlap={};term={}
    for k,ns in {**{f'BOOK_{b}':v for b,v in nat.items()},**null}.items():
        term[k]=dict(total=len(ns),rejected=sum(not accepts(fs[i],rule) for i in ns),failures=dict(collections.Counter(x for i in ns for x in reasons(fs[i],rule))))
        overlap[k]={name:[float(min(vals)),float(max(vals))] for name,vals in dict(character=[char[i] for i in ns],word_cost=[wc[i] for i in ns],order=[order(fs[i],rule) for i in ns],incremental_trigram=[fs[i]['I'][f"{rule['mode']}:{rule['a']}:{rule['b']}"] for i in ns]).items()}
    label='CALIBRATION_PASS' if reachable else 'READABILITY_FAILS'
    write(R/'CALIBRATION.json',dict(label=label,grid_points=len(grid),lobo_eligible=len(eligible),reachable=len(reachable),selected=chosen if reachable else None,closest=closest,rows=5120,source_rows_sha256=sha(SRC),new_feature_rows_sha256=sha(G/'calibration_v4.jsonl'),grid_sha256=sha(G/'grid.json'),term_failures=term,overlap=overlap,seconds=time.monotonic()-t))
    (R/'READABILITY_V4_A30.md').write_text('# Finnish readability v4 A30 — step929\n\n'+('SELECTED, awaiting H and validation.\n' if reachable else 'READABILITY_FAILS: diagnostic closest rule ONLY; not eligible for H, validation, gate or job use.\n')+'\nDefinitions: DESIGN_V4.md. Fixed repeat/ascending/numeric caps unchanged918.\n\n```json\n'+json.dumps(rule,indent=2,sort_keys=True)+'\n```\n')
    write(R/'FREEZE.json',dict(ready=bool(reachable),rule=rule,rule_sha256=sha(R/'READABILITY_V4_A30.md'),design_sha256=sha(R/'DESIGN_V4.md'),feature_freeze_sha256=sha(R/'FEATURE_FREEZE.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),H_scored=False,validation_scored=False))
    charge('stage1_calibration',time.monotonic()-t);checkpoint('stage1_complete',label=label,eligible=len(eligible),reachable=len(reachable),closest=closest)
if __name__=='__main__':run()
