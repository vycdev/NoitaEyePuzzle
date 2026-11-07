"""Frozen one-import Eye legality. No fitted recovery is claimed without gate."""
from af1161_decode import *
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'

def call(script,spec,cap,tag):
    assert time.monotonic()-STAGE_START<2700,'Stage4limit'
    inp=G/f'inputs/{tag}.json';out=G/f'outputs/{tag}.json';write(inp,spec);run=child(script,[inp,out],cap,tag)
    if run['returncode']==0 and out.exists():
        o=read(out)
        if o.get('status')=='SAT' and script.endswith('decode.py'):
            physical_check(spec,o)
            import af1161_readability as lm
            lm.prepare();o['A27_v3']=lm.score(o['plaintext']);write(out,o)
            if o['A27_v3'].get('accepted_v3'):
                write(R/'READABLE_ALERT1161.json',dict(output=pin(out),text=[''.join(ABC[a] for a in row) for row in o['plaintext']],commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),route='UNGATEDphysical legality, no recovery power claim'))
        return dict(result={k:v for k,v in o.items() if k not in ('plaintext','key','naming','coordinates','actions','ciphertext')},output=pin(out),child=run)
    return dict(result=dict(status='CAPPED',reason='Required ps RSS monitor denied before solver startup' if run['returncode']==125 else 'Time/memory/child error; no settled verdict'),child=run)

def summarize(rows):
    return {s:sum(r['result']['status']==s for r in rows) for s in ('SAT','UNSAT','CAPPED','UNRUN')}

def main():
    global STAGE_START
    clock('stage4_start');STAGE_START=time.monotonic()
    freeze=dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',route='UNGATED_EXACT_PHYSICAL_LEGALITY_ONLY',models=['AFFINE17-FN','PROJECTIVE13-FN','AFFCOORD'],gate='UNRUN: no poweredrung',input='data/derived/messages.json',raw_sha256=RAW_SHA,packet_sha256=PACKET_SHA,body_order=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],drop_c0=True,lengths=L,horizon=1027,source='Arbitrary A27physical text; no book/window/copied-source/opening-plaintext constraints on Eye or random strings',naming='One unknown83label bijection after the unchanged chart; no fixed coordinate or affine gauge normalization for phase models',AFFCOORD='One injective83label map toF83; each detected passage pair has its own nonzero affine multiplier and offset. No plaintext decoder or phase parameter.',caps=dict(full_design=600,coordinate=600,Eye_parent_null_build=60,Eye_parent_null_decode=60,random=30,stage4=2700),memory=6*1024**3,monitor='Required ps -o rss= -p PID, fail closed; one preflight retry. Sandbox denials already observed. No alternative API or unmonitored solver fallback.',workers=2,threads=1,random=dict(iid=8,opening_conditioned=8,seeds=list(range(1161250000,1161250008)),paired_designs=True,law='Unchanged1158sequential allowed-label opening/mask/adjacency colouring; not uniform over all conditioned strings'),Eye_parent_nulls=dict(count=4,seeds=list(range(1161300000,1161300004)),law='Unchanged1084strict4cell block shuffle with every original detected passage and border locked, body histograms/openings/mask/no doubles preserved'),first_death='Only after full exact UNSAT; binary-search exact prefixes under the same600sbudget; CAPPEDprefix leaves firstdeath uncertified.',scorer='Unchanged A27v3 report-only on complete physical SATreturns',readable_rule='Immediate alert with exact text, key, rule and commit; exact every-message reencryption. UngatedSATis legality only.',prior_knowledge='All-nine public structure and frame,83labels,no doubles,openingtree/mask and detector18passage fact. No heldoutmessage9claim.',unexamined_prediction='Exact free-naming physical legality for both designs and the exact period-free detected18coordinate condition; no outcome inspected before freeze',code=[pin(p) for p in sorted((ROOT/'scripts').glob('af1161_*')) if p.suffix in ('.py','.cpp')],Eye_imports=0)
    write(R/'FREEZE1161.json',freeze);checkpoint('stage4 FREEZE1161 before one Eye import')
    assert subprocess.check_output(['git','show','origin/main:results/affname_1161_20261107/FREEZE1161.json'])==(R/'FREEZE1161.json').read_bytes()
    latch=R/'EYE_IMPORT_STARTED1161.json';assert not latch.exists(),'No second Eye import'
    write(latch,dict(Eye_imports=1,utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_pushed=True))
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA
    data=json.loads(raw)['messages'];ct=[data[n]['values'][1:] for n in freeze['body_order']]
    assert list(map(len,ct))==L
    # Match the exact1158packet serialization, without any alternative frame.
    packet=(json.dumps(dict(ciphertext=ct),indent=2,sort_keys=True)+'\n').encode();assert hashlib.sha256(packet).hexdigest()==PACKET_SHA
    original=G/'inputs/eye_parent.json';original.write_bytes(packet);write(R/'EYE_INPUT_SEAL1161.json',dict(original=pin(original),packet_sha256=PACKET_SHA,Eye_imports=1))
    nulls=[]
    for case in range(4):
        row=call('scripts/af1161_nulls.py',dict(parent=ct,seed=1161300000+case),60,f'eye_nullbuild_{case}');nulls.append(row)
    write(R/'EYE_NULL_BUILD1161.json',dict(rows=nulls,summary=summarize(nulls)))
    rows=[]
    for name in DESIGNS:
        full=call('scripts/af1161_decode.py',dict(name=name,ciphertext=ct,encoding='CP',seconds=600,first_death=True),600,f'eye_full_{name}')
        parent=[]
        for case,nu in enumerate(nulls):
            if nu['result']['status']=='PASS':
                childct=read(ROOT/nu['output']['path'])['ciphertext'];parent.append(call('scripts/af1161_decode.py',dict(name=name,ciphertext=childct,encoding='CP',seconds=60),60,f'eye_null_{name}_{case}'))
            else:parent.append(dict(result=dict(status='UNRUN',reason='Strict Eye-parent null constructor CAPPED; no substitute null')))
        rr=[]
        for kind in ('iid','opening_conditioned'):
            for case in range(8):
                cc=random_packet(1161250000+case,kind!='iid');o=call('scripts/af1161_decode.py',dict(name=name,ciphertext=cc,encoding='CP',seconds=30),30,f'eye_random_{name}_{kind}_{case}');o.update(kind=kind,case=case);rr.append(o)
        rows.append(dict(design=name+'-FN',full=full,parent_nulls=parent,parent_null_summary=summarize(parent),random=rr,random_summaries={k:summarize([r for r in rr if r['kind']==k]) for k in ('iid','opening_conditioned')}))
        write(R/'EYE_VERDICTS1161.json',dict(rows=rows,Eye_imports=1))
    coord=call('scripts/af1161_coord.py',dict(ciphertext=ct,seconds=600),600,'eye_AFFCOORD')
    cn=[]
    for case,nu in enumerate(nulls):
        if nu['result']['status']=='PASS':
            childct=read(ROOT/nu['output']['path'])['ciphertext'];cn.append(call('scripts/af1161_coord.py',dict(ciphertext=childct,seconds=60),60,f'eye_null_AFFCOORD_{case}'))
        else:cn.append(dict(result=dict(status='UNRUN',reason='Parent null not generated')))
    write(R/'AFFCOORD_EYE1161.json',dict(parent=coord,nulls=cn,null_summary=summarize(cn),requested_detected_passages=18,actual_detected_count=None if coord['result']['status']=='CAPPED' else 'See exact child output',old_conditional_exclusion_not_transferred=True))
    # All Eye-derived caches are pinned inside this sole import stage.
    write(R/'EYE_STAGE_ARTIFACTS1161.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name.startswith('eye_')],Eye_imports=1))
    write(R/'STAGE4_TIMING1161.json',dict(seconds=time.monotonic()-STAGE_START,cap=2700))
    clock('stage4_complete',Eye_imports=1,full_designs=[r['full']['result']['status'] for r in rows],AFFCOORD=coord['result']['status']);checkpoint('stage4 single Eye import explicit capped and unrun outcomes')
if __name__=='__main__':main()
